"""
Product Intelligence LangGraph React Agent
Integrates with Product Intelligence MCP Server using langchain-mcp-adapters.
"""

import asyncio
import json
import os
from typing import Any, Dict, List, Optional, TypedDict, Annotated
from datetime import datetime

import structlog
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

# Import MCP and langchain-mcp-adapters for proper MCP integration
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_mcp_adapters.client import MultiServerMCPClient

logger = structlog.get_logger(__name__)


class ProductIntelligenceState(TypedDict):
    """State for the Product Intelligence agent."""
    messages: Annotated[List[BaseMessage], add_messages]
    current_analysis: Optional[Dict[str, Any]]
    tools_used: List[str]
    analysis_context: Dict[str, Any]


async def get_mcp_tools() -> List[BaseTool]:
    """Get MCP tools using langchain-mcp-adapters MultiServerMCPClient."""
    try:
        # Initialize MCP client with Product Intelligence server
        server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
        mcp_url = f"{server_url}/mcp" if not server_url.endswith('/mcp') else server_url
        
        # Use MultiServerMCPClient for proper integration
        client = MultiServerMCPClient({
            "product_intelligence": {
                "transport": "streamable_http",
                "url": mcp_url
            }
        })
        
        # Get tools from the client
        tools = await client.get_tools()
        logger.info(f"Retrieved {len(tools)} tools from MCP server: {mcp_url}")
        return tools
    
    except Exception as e:
        logger.error(f"Failed to get MCP tools: {e}")
        return []


# Global MCP session and tools - will be populated when needed
mcp_session = None
tools = []


class ProductIntelligenceAgent:
    """Advanced Product Intelligence Agent with LangGraph React pattern."""
    
    def __init__(self, model_name: str = "gpt-4o-mini", temperature: float = 0.1):
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        # Initialize with empty tools first - will be populated when MCP tools are loaded
        self.llm_with_tools = self.llm.bind_tools([])
        # No custom checkpointer needed - LangGraph dev server handles persistence
        self.graph = None
    
    async def _create_graph(self) -> StateGraph:
        """Create the LangGraph state graph with MCP tools."""
        global tools
        
        # Initialize MCP tools if not already done
        if not tools:
            tools = await get_mcp_tools()
            # Update LLM with tools once we have them
            if tools:
                self.llm_with_tools = self.llm.bind_tools(tools)
        
        workflow = StateGraph(ProductIntelligenceState)
        
        # Add nodes
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("tools", self._tools_node)
        
        # Add edges
        workflow.add_edge(START, "agent")
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {"continue": "tools", "end": END}
        )
        workflow.add_edge("tools", "agent")
        
        # Compile without checkpointer - LangGraph dev server handles persistence
        return workflow.compile()
    
    async def _tools_node(self, state: ProductIntelligenceState) -> ProductIntelligenceState:
        """Tools execution node that handles dynamic tool loading."""
        global tools
        
        # Load tools if not already loaded
        if not tools:
            try:
                tools = await get_mcp_tools()
                if tools:
                    self.llm_with_tools = self.llm.bind_tools(tools)
                    logger.info(f"Loaded {len(tools)} MCP tools in tools node")
            except Exception as e:
                logger.error(f"Failed to load MCP tools in tools node: {e}")
                return {"messages": [AIMessage(content="I'm sorry, I couldn't load the necessary tools to complete your request.")]}
        
        if not tools:
            return {"messages": [AIMessage(content="I'm sorry, no tools are available to complete your request.")]}
        
        # Create ToolNode with loaded tools
        tool_node = ToolNode(tools)
        
        # Execute tools
        try:
            result = await tool_node.ainvoke(state)
            return result
        except Exception as e:
            logger.error(f"Error executing tools: {e}")
            return {"messages": [AIMessage(content=f"I encountered an error while executing tools: {str(e)}")]}
    
    async def _agent_node(self, state: ProductIntelligenceState) -> ProductIntelligenceState:
        """Main agent reasoning node."""
        # Load MCP tools dynamically when agent node is called
        global tools
        if not tools:
            try:
                tools = await get_mcp_tools()
                if tools:
                    # Update LLM with tools once we have them
                    self.llm_with_tools = self.llm.bind_tools(tools)
                    logger.info(f"Loaded {len(tools)} MCP tools in agent node")
                else:
                    logger.warning("No MCP tools loaded - agent will work without tools")
            except Exception as e:
                logger.warning(f"Failed to load MCP tools in agent node: {e}")
        
        system_prompt = """You are an expert Product Intelligence AI assistant with access to comprehensive product analysis tools.

Your capabilities include:
1. **Product Analysis**: Get detailed product information with market insights
2. **Performance Analytics**: Analyze product performance metrics and trends
3. **Opportunity Discovery**: Find high-potential product opportunities using AI
4. **Product Comparison**: Compare multiple products with detailed analysis
5. **Success Prediction**: Predict product success using ML models
6. **Database Queries**: Execute direct database queries for technical analysis
7. **System Monitoring**: Monitor system health and get performance recommendations

**Instructions:**
- Always use the appropriate tools to gather data before providing analysis
- Provide comprehensive, actionable insights based on the data
- When asked about products, always include market context and competitive analysis
- For performance questions, include trends, metrics, and optimization recommendations
- For comparison requests, provide detailed side-by-side analysis with clear recommendations
- Be specific with product IDs and use exact values when calling tools
- If you need to query the database directly, construct proper SQL queries
- Always explain your reasoning and the insights derived from the tool results

**Response Format:**
- Start with a brief summary of what you're analyzing
- Use tools to gather relevant data
- Provide detailed analysis based on the results
- End with actionable recommendations

Remember: You are a business intelligence expert helping with data-driven product decisions."""

        messages = [SystemMessage(content=system_prompt)] + state["messages"]
        
        try:
            # Use the LLM with tools if available, otherwise use basic LLM
            if tools and self.llm_with_tools:
                response = await self.llm_with_tools.ainvoke(messages)
            else:
                response = await self.llm.ainvoke(messages)
            return {"messages": [response]}
        except Exception as e:
            error_message = AIMessage(content=f"I apologize, but I encountered an error: {str(e)}")
            return {"messages": [error_message]}
    
    def _should_continue(self, state: ProductIntelligenceState) -> str:
        """Decide whether to continue with tool calls or end."""
        last_message = state["messages"][-1]
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "continue"
        return "end"
    
    async def chat(self, message: str, thread_id: str = "default") -> str:
        """Chat with the Product Intelligence agent."""
        try:
            # Initialize graph if not already done
            if self.graph is None:
                self.graph = await self._create_graph()
            
            # For LangGraph dev server compatibility, we use simple state without persistence
            initial_state = {
                "messages": [HumanMessage(content=message)],
                "current_analysis": None,
                "tools_used": [],
                "analysis_context": {}
            }
            
            # Run the graph
            result = await self.graph.ainvoke(initial_state)
            
            # Get the last message from the agent
            if result.get("messages"):
                last_message = result["messages"][-1]
                if hasattr(last_message, 'content') and last_message.content:
                    return last_message.content
            
            return "I apologize, but I couldn't generate a response. Please try again."
            
        except Exception as e:
            logger.error("Error in chat", error=str(e))
            return f"I encountered an error: {str(e)}"
    
    async def analyze_product(self, product_id: str, include_performance: bool = True) -> str:
        """Comprehensive product analysis."""
        performance_text = " and performance analysis" if include_performance else ""
        analysis_request = f"""Please provide a comprehensive analysis of product '{product_id}'. 
        Include:
        1. Complete product details and market context
        2. Performance analysis{performance_text}
        3. Competitive positioning
        4. Recommendations for optimization
        
        Make sure to use the appropriate tools to gather all necessary data."""
        
        return await self.chat(analysis_request)
    
    async def find_opportunities(self, category: Optional[str] = None, budget_range: Optional[tuple] = None) -> str:
        """Find product opportunities with specific criteria."""
        criteria = []
        if category:
            criteria.append(f"in the {category} category")
        if budget_range:
            min_price, max_price = budget_range
            criteria.append(f"with budget between ${min_price} and ${max_price}")
        
        criteria_text = " ".join(criteria) if criteria else ""
        
        request = f"""Please find product opportunities {criteria_text}. 
        Provide:
        1. High-potential product opportunities
        2. Market analysis and trends
        3. Investment recommendations
        4. Risk assessment
        
        Use the opportunity finding tools and provide actionable insights."""
        
        return await self.chat(request)


# Create the main graph instance for LangGraph
def create_product_intelligence_agent() -> ProductIntelligenceAgent:
    """Create and return the Product Intelligence agent."""
    return ProductIntelligenceAgent()


async def create_graph_for_langgraph_dev():
    """Create graph for LangGraph dev server (async initialization)."""
    agent = create_product_intelligence_agent()
    return await agent._create_graph()


# Initialize tools at module level to avoid async issues
def _initialize_tools_sync():
    """Initialize tools synchronously for module-level graph creation."""
    global tools
    if tools:
        return tools
    
    # For LangGraph dev server, we need to initialize tools synchronously
    # This is a simplified approach that works for development
    try:
        import requests
        import json
        
        # Try to get tools from MCP server synchronously
        server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
        mcp_url = f"{server_url}/mcp" if not server_url.endswith('/mcp') else server_url
        
        # Make a simple HTTP request to check if server is available
        response = requests.get(server_url, timeout=1)
        if response.status_code == 200:
            logger.info("MCP server is available, tools will be loaded at runtime")
        
        # Return empty list for now - tools will be loaded when agent runs
        return []
    except Exception as e:
        logger.warning(f"MCP server not available during initialization: {e}")
        return []


# Main graph instance for LangGraph (sync graph factory function)
def graph():
    """Graph factory function for LangGraph dev server."""
    # Create agent - tools will be loaded dynamically
    agent = ProductIntelligenceAgent()
    
    # Create graph structure - tools loaded at runtime
    workflow = StateGraph(ProductIntelligenceState)
    
    # Add nodes
    workflow.add_node("agent", agent._agent_node)
    workflow.add_node("tools", agent._tools_node)  # Use custom tools node
    
    # Add edges
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges(
        "agent",
        agent._should_continue,
        {"continue": "tools", "end": END}
    )
    workflow.add_edge("tools", "agent")
    
    # Compile and return the graph
    return workflow.compile()


# Legacy agent instance (kept for backward compatibility)
try:
    if os.getenv("OPENAI_API_KEY"):
        agent = create_product_intelligence_agent()
    else:
        agent = None
except Exception as e:
    logger.warning(f"Failed to initialize agent during import: {e}")
    agent = None