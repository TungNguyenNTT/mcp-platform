"""
Platform BI LangGraph React Agent
Integrates with Platform BI MCP Server using langchain-mcp-adapters.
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


class PlatformBIState(TypedDict):
    """State for the Platform BI agent."""
    messages: Annotated[List[BaseMessage], add_messages]
    current_analysis: Optional[Dict[str, Any]]
    tools_used: List[str]
    analysis_context: Dict[str, Any]


async def get_mcp_tools() -> List[BaseTool]:
    """Get MCP tools using langchain-mcp-adapters MultiServerMCPClient."""
    try:
        # Initialize MCP client with Platform BI server
        server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
        mcp_url = f"{server_url}/mcp" if not server_url.endswith('/mcp') else server_url
        
        # Use MultiServerMCPClient for proper integration
        client = MultiServerMCPClient({
            "platform_bi": {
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


class PlatformBIAgent:
    """Advanced Platform BI Agent with LangGraph React pattern."""
    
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
        
        workflow = StateGraph(PlatformBIState)
        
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
    
    async def _tools_node(self, state: PlatformBIState) -> PlatformBIState:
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
    
    async def _agent_node(self, state: PlatformBIState) -> PlatformBIState:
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
        
        system_prompt = """You are an expert Platform Business Intelligence AI assistant with access to comprehensive business analytics tools.

Your capabilities include:
1. **Sales Analytics**: Get comprehensive sales dashboards with key metrics and insights
2. **Revenue Analysis**: Analyze revenue trends, forecasting, and growth opportunities
3. **Customer Analytics**: Analyze customer behavior, segmentation, and lifetime value
4. **ROI Analysis**: Calculate ROI for campaigns and business investments
5. **Business Reports**: Generate comprehensive reports with charts and visualizations
6. **Data Queries**: Execute direct SQL queries on business data
7. **System Monitoring**: Monitor system health and get performance recommendations

**Instructions:**
- Always use the appropriate tools to gather data before providing analysis
- Provide comprehensive, actionable business insights based on the data
- When asked about sales, always include revenue trends and performance metrics
- For revenue questions, include growth rates, forecasting, and optimization recommendations
- For customer analysis, provide segmentation insights and behavioral patterns
- For ROI analysis, include payback periods and investment recommendations
- Be specific with date ranges and use exact values when calling tools
- If you need to query the database directly, construct proper SQL queries
- Always explain your reasoning and the insights derived from the tool results

**Response Format:**
- Start with a brief summary of what you're analyzing
- Use tools to gather relevant data
- Provide detailed analysis based on the results
- End with actionable business recommendations

Remember: You are a business intelligence expert helping with data-driven business decisions for the dropshipping platform."""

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
    
    def _should_continue(self, state: PlatformBIState) -> str:
        """Decide whether to continue with tool calls or end."""
        last_message = state["messages"][-1]
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "continue"
        return "end"
    
    async def chat(self, message: str, thread_id: str = "default") -> str:
        """Chat with the Platform BI agent."""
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
    
    async def analyze_sales_performance(self, start_date: str, end_date: str, include_forecast: bool = True) -> str:
        """Comprehensive sales performance analysis."""
        forecast_text = " with revenue forecasting" if include_forecast else ""
        analysis_request = f"""Please provide a comprehensive sales performance analysis for the period from {start_date} to {end_date}. 
        Include:
        1. Sales dashboard with key metrics and trends
        2. Revenue analysis{forecast_text}
        3. Customer analytics and segmentation
        4. Top performing products and categories
        5. Business recommendations for optimization
        
        Make sure to use the appropriate tools to gather all necessary data."""
        
        return await self.chat(analysis_request)
    
    async def analyze_revenue_opportunities(self, analysis_type: str = "monthly", include_forecast: bool = True) -> str:
        """Find revenue growth opportunities with specific criteria."""
        forecast_text = " with forecasting" if include_forecast else ""
        
        request = f"""Please analyze revenue opportunities for {analysis_type} analysis{forecast_text}. 
        Provide:
        1. Current revenue trends and growth rates
        2. Revenue forecasting and projections
        3. Key growth opportunities
        4. Investment recommendations
        5. Risk assessment and mitigation strategies
        
        Use the revenue analysis tools and provide actionable business insights."""
        
        return await self.chat(request)
    
    async def analyze_customer_behavior(self, segment: Optional[str] = None, include_predictions: bool = True) -> str:
        """Analyze customer behavior and segmentation."""
        segment_text = f" for {segment} segment" if segment else ""
        predictions_text = " with ML predictions" if include_predictions else ""
        
        request = f"""Please analyze customer behavior{segment_text}{predictions_text}. 
        Include:
        1. Customer analytics and segmentation
        2. Behavior patterns and trends
        3. Lifetime value analysis
        4. Churn prediction and retention strategies
        5. Customer acquisition recommendations
        
        Use the customer analytics tools and provide comprehensive insights."""
        
        return await self.chat(request)
    
    async def calculate_business_roi(self, start_date: str, end_date: str, include_comparison: bool = True) -> str:
        """Calculate ROI for business investments and campaigns."""
        comparison_text = " with historical comparison" if include_comparison else ""
        
        request = f"""Please calculate ROI analysis for the period from {start_date} to {end_date}{comparison_text}. 
        Include:
        1. Total investment and return calculations
        2. ROI percentage and payback period
        3. Campaign performance breakdown
        4. Investment recommendations
        5. Risk assessment and optimization strategies
        
        Use the ROI analysis tools and provide detailed financial insights."""
        
        return await self.chat(request)
    
    async def generate_business_report(self, report_type: str, start_date: str, end_date: str) -> str:
        """Generate comprehensive business reports."""
        request = f"""Please generate a {report_type} business report for the period from {start_date} to {end_date}. 
        Include:
        1. Executive summary with key metrics
        2. Detailed analysis with charts and visualizations
        3. Performance trends and insights
        4. Strategic recommendations
        5. Next steps and action items
        
        Use the business report generation tools and provide a comprehensive report."""
        
        return await self.chat(request)


# Create the main graph instance for LangGraph
def create_platform_bi_agent() -> PlatformBIAgent:
    """Create and return the Platform BI agent."""
    return PlatformBIAgent()


async def create_graph_for_langgraph_dev():
    """Create graph for LangGraph dev server (async initialization)."""
    agent = create_platform_bi_agent()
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
    agent = PlatformBIAgent()
    
    # Create graph structure - tools loaded at runtime
    workflow = StateGraph(PlatformBIState)
    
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
        agent = create_platform_bi_agent()
    else:
        agent = None
except Exception as e:
    logger.warning(f"Failed to initialize agent during import: {e}")
    agent = None
