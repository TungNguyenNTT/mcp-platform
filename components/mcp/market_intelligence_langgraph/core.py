"""
Market Intelligence LangGraph Core

LangGraph integration for Market Intelligence MCP server with comprehensive
market analysis capabilities including trend analysis, competitor tracking,
niche identification, and market sizing.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, TypedDict
from uuid import uuid4

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_mcp import MultiServerMCPClient

logger = logging.getLogger(__name__)


class MarketIntelligenceState(TypedDict):
    """State for Market Intelligence LangGraph agent."""
    messages: List[BaseMessage]
    market_context: Dict[str, Any]
    analysis_results: Dict[str, Any]
    current_tool: Optional[str]
    error_count: int
    max_retries: int
    analysis_context: Dict[str, Any]


async def get_mcp_tools() -> List[BaseTool]:
    """Get MCP tools for Market Intelligence server."""
    try:
        # Initialize MCP client for Market Intelligence server
        mcp_client = MultiServerMCPClient({
            "market_intelligence": {
                "command": "uv",
                "args": ["run", "python", "test/servers/market_intelligence/manual/start_server.py"],
                "env": {}
            }
        })
        
        # Start the MCP server
        await mcp_client.start()
        
        # Get tools from the Market Intelligence server
        tools = await mcp_client.get_tools("market_intelligence")
        
        logger.info(f"Loaded {len(tools)} Market Intelligence MCP tools")
        return tools
        
    except Exception as e:
        logger.error(f"Failed to load MCP tools: {e}")
        # Return empty list if MCP tools fail to load
        return []


class MarketIntelligenceAgent:
    """Market Intelligence LangGraph Agent for comprehensive market analysis."""
    
    def __init__(self, llm: Optional[ChatOpenAI] = None, tools: Optional[List[BaseTool]] = None):
        """Initialize the Market Intelligence agent."""
        self.llm = llm or ChatOpenAI(
            model="gpt-4o",
            temperature=0.1,
            max_tokens=4000
        )
        self.tools = tools or []
        self.tool_node = ToolNode(self.tools) if self.tools else None
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(MarketIntelligenceState)
        
        # Add nodes
        workflow.add_node("analyze_request", self._analyze_request)
        workflow.add_node("execute_tools", self._execute_tools)
        workflow.add_node("synthesize_results", self._synthesize_results)
        workflow.add_node("handle_error", self._handle_error)
        
        # Add edges
        workflow.set_entry_point("analyze_request")
        
        workflow.add_edge("analyze_request", "execute_tools")
        workflow.add_edge("execute_tools", "synthesize_results")
        workflow.add_edge("synthesize_results", END)
        
        # Error handling
        workflow.add_edge("handle_error", "execute_tools")
        
        return workflow.compile()
    
    async def _analyze_request(self, state: MarketIntelligenceState) -> MarketIntelligenceState:
        """Analyze the incoming request and determine appropriate tools."""
        try:
            messages = state["messages"]
            last_message = messages[-1] if messages else None
            
            if not last_message or not isinstance(last_message, HumanMessage):
                return state
            
            # Extract market context from the request
            request_text = last_message.content.lower()
            market_context = {
                "request_type": self._classify_request_type(request_text),
                "categories": self._extract_categories(request_text),
                "time_periods": self._extract_time_periods(request_text),
                "geographic_scope": self._extract_geographic_scope(request_text),
                "analysis_depth": self._determine_analysis_depth(request_text)
            }
            
            # Determine appropriate tools based on request
            recommended_tools = self._recommend_tools(market_context)
            
            state["market_context"] = market_context
            state["analysis_context"] = {
                "recommended_tools": recommended_tools,
                "analysis_id": str(uuid4()),
                "timestamp": "2024-12-19T10:00:00Z"
            }
            
            logger.info(f"Analyzed request: {market_context['request_type']}")
            return state
            
        except Exception as e:
            logger.error(f"Error in analyze_request: {e}")
            state["error_count"] = state.get("error_count", 0) + 1
            return state
    
    def _classify_request_type(self, request_text: str) -> str:
        """Classify the type of market intelligence request."""
        if any(keyword in request_text for keyword in ["trend", "trends", "forecast", "prediction"]):
            return "trend_analysis"
        elif any(keyword in request_text for keyword in ["competitor", "competitors", "tracking", "monitoring"]):
            return "competitor_tracking"
        elif any(keyword in request_text for keyword in ["niche", "niches", "opportunity", "opportunities"]):
            return "niche_identification"
        elif any(keyword in request_text for keyword in ["market size", "market potential", "sizing", "growth"]):
            return "market_sizing"
        elif any(keyword in request_text for keyword in ["sentiment", "opinion", "perception", "feeling"]):
            return "sentiment_analysis"
        else:
            return "general_analysis"
    
    def _extract_categories(self, request_text: str) -> List[str]:
        """Extract relevant categories from the request."""
        categories = []
        category_keywords = {
            "technology": ["tech", "software", "ai", "digital", "electronics", "automation"],
            "sustainability": ["eco", "green", "sustainable", "environmental", "renewable"],
            "fashion": ["fashion", "clothing", "apparel", "style", "wearable"],
            "healthcare": ["health", "medical", "pharma", "wellness", "fitness"],
            "finance": ["fintech", "banking", "investment", "crypto", "payment"],
            "retail": ["retail", "ecommerce", "shopping", "consumer", "b2c"]
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in request_text for keyword in keywords):
                categories.append(category)
        
        return categories if categories else ["general"]
    
    def _extract_time_periods(self, request_text: str) -> List[str]:
        """Extract time periods from the request."""
        time_periods = []
        if any(keyword in request_text for keyword in ["last 7 days", "past week", "7d"]):
            time_periods.append("7d")
        if any(keyword in request_text for keyword in ["last 30 days", "past month", "30d"]):
            time_periods.append("30d")
        if any(keyword in request_text for keyword in ["last 90 days", "past quarter", "90d"]):
            time_periods.append("90d")
        if any(keyword in request_text for keyword in ["last year", "past year", "1y"]):
            time_periods.append("1y")
        
        return time_periods if time_periods else ["30d"]
    
    def _extract_geographic_scope(self, request_text: str) -> str:
        """Extract geographic scope from the request."""
        if any(keyword in request_text for keyword in ["global", "worldwide", "international"]):
            return "global"
        elif any(keyword in request_text for keyword in ["us", "united states", "america"]):
            return "us"
        elif any(keyword in request_text for keyword in ["europe", "eu", "european"]):
            return "europe"
        elif any(keyword in request_text for keyword in ["asia", "asian", "china", "japan"]):
            return "asia"
        else:
            return "global"
    
    def _determine_analysis_depth(self, request_text: str) -> str:
        """Determine the depth of analysis required."""
        if any(keyword in request_text for keyword in ["detailed", "comprehensive", "deep", "thorough"]):
            return "deep"
        elif any(keyword in request_text for keyword in ["quick", "brief", "summary", "overview"]):
            return "shallow"
        else:
            return "medium"
    
    def _recommend_tools(self, market_context: Dict[str, Any]) -> List[str]:
        """Recommend appropriate tools based on market context."""
        request_type = market_context["request_type"]
        analysis_depth = market_context["analysis_depth"]
        
        tool_mapping = {
            "trend_analysis": ["analyze_market_trends"],
            "competitor_tracking": ["track_competitors"],
            "niche_identification": ["identify_market_niches"],
            "market_sizing": ["assess_market_potential"],
            "sentiment_analysis": ["analyze_market_sentiment"],
            "general_analysis": ["analyze_market_trends", "track_competitors", "identify_market_niches"]
        }
        
        base_tools = tool_mapping.get(request_type, ["analyze_market_trends"])
        
        # Add additional tools for deep analysis
        if analysis_depth == "deep":
            base_tools.extend(["assess_market_potential", "analyze_market_sentiment"])
        
        # Always include monitoring tools
        base_tools.extend(["get_metrics_summary", "get_health_status"])
        
        return list(set(base_tools))  # Remove duplicates
    
    async def _execute_tools(self, state: MarketIntelligenceState) -> MarketIntelligenceState:
        """Execute the recommended tools."""
        try:
            if not self.tool_node:
                logger.warning("No tools available for execution")
                return state
            
            # Prepare tool execution context
            messages = state["messages"]
            market_context = state["market_context"]
            analysis_context = state["analysis_context"]
            
            # Create tool execution messages
            tool_messages = []
            for tool_name in analysis_context.get("recommended_tools", []):
                tool_message = self._create_tool_message(tool_name, market_context)
                tool_messages.append(tool_message)
            
            # Execute tools
            if tool_messages:
                # Add tool messages to state
                state["messages"] = messages + tool_messages
                
                # Execute tools through tool node
                result = await self.tool_node.ainvoke(state)
                state.update(result)
            
            logger.info(f"Executed {len(tool_messages)} tools")
            return state
            
        except Exception as e:
            logger.error(f"Error in execute_tools: {e}")
            state["error_count"] = state.get("error_count", 0) + 1
            return state
    
    def _create_tool_message(self, tool_name: str, market_context: Dict[str, Any]) -> BaseMessage:
        """Create a tool execution message."""
        categories = market_context.get("categories", ["general"])
        time_periods = market_context.get("time_periods", ["30d"])
        geographic_scope = market_context.get("geographic_scope", "global")
        
        # Create tool-specific parameters
        if tool_name == "analyze_market_trends":
            content = f"Analyze market trends for categories: {', '.join(categories)} over {time_periods[0]} period"
        elif tool_name == "track_competitors":
            content = f"Track competitors in categories: {', '.join(categories)} over {time_periods[0]} period"
        elif tool_name == "identify_market_niches":
            content = f"Identify market niches in categories: {', '.join(categories)} with high opportunity potential"
        elif tool_name == "assess_market_potential":
            content = f"Assess market potential for categories: {', '.join(categories)} in {geographic_scope} scope"
        elif tool_name == "analyze_market_sentiment":
            content = f"Analyze market sentiment for categories: {', '.join(categories)} over {time_periods[0]} period"
        else:
            content = f"Execute {tool_name} for market analysis"
        
        return HumanMessage(content=content)
    
    async def _synthesize_results(self, state: MarketIntelligenceState) -> MarketIntelligenceState:
        """Synthesize tool results into comprehensive market analysis."""
        try:
            messages = state["messages"]
            market_context = state["market_context"]
            analysis_context = state["analysis_context"]
            
            # Extract tool results from messages
            tool_results = []
            for message in messages:
                if hasattr(message, 'tool_calls') and message.tool_calls:
                    for tool_call in message.tool_calls:
                        tool_results.append({
                            "tool": tool_call.get("name", "unknown"),
                            "result": tool_call.get("result", {}),
                            "status": "success"
                        })
            
            # Create synthesis prompt
            synthesis_prompt = self._create_synthesis_prompt(market_context, tool_results)
            
            # Generate synthesis using LLM
            if self.llm:
                synthesis_response = await self.llm.ainvoke([HumanMessage(content=synthesis_prompt)])
                synthesis_content = synthesis_response.content
            else:
                synthesis_content = self._create_basic_synthesis(tool_results)
            
            # Update state with synthesis
            state["analysis_results"] = {
                "synthesis": synthesis_content,
                "tool_results": tool_results,
                "market_context": market_context,
                "analysis_context": analysis_context,
                "timestamp": "2024-12-19T10:00:00Z"
            }
            
            # Add synthesis message
            state["messages"].append(AIMessage(content=synthesis_content))
            
            logger.info("Synthesized market analysis results")
            return state
            
        except Exception as e:
            logger.error(f"Error in synthesize_results: {e}")
            state["error_count"] = state.get("error_count", 0) + 1
            return state
    
    def _create_synthesis_prompt(self, market_context: Dict[str, Any], tool_results: List[Dict[str, Any]]) -> str:
        """Create a synthesis prompt for the LLM."""
        request_type = market_context["request_type"]
        categories = market_context.get("categories", ["general"])
        
        prompt = f"""
        You are a Market Intelligence Analyst. Based on the following tool results, provide a comprehensive market analysis.

        Request Type: {request_type}
        Categories: {', '.join(categories)}
        
        Tool Results:
        """
        
        for i, result in enumerate(tool_results, 1):
            prompt += f"\n{i}. {result['tool']}: {result['result']}"
        
        prompt += """
        
        Please provide:
        1. Executive Summary of key findings
        2. Market insights and trends
        3. Opportunities and threats identified
        4. Strategic recommendations
        5. Next steps for further analysis
        
        Format your response in a clear, professional manner suitable for business stakeholders.
        """
        
        return prompt
    
    def _create_basic_synthesis(self, tool_results: List[Dict[str, Any]]) -> str:
        """Create a basic synthesis when LLM is not available."""
        synthesis = "## Market Intelligence Analysis\n\n"
        
        for i, result in enumerate(tool_results, 1):
            synthesis += f"### {result['tool'].replace('_', ' ').title()}\n"
            synthesis += f"Status: {result['status']}\n"
            synthesis += f"Results: {result['result']}\n\n"
        
        synthesis += "### Summary\n"
        synthesis += f"Analysis completed using {len(tool_results)} tools. "
        synthesis += "Please review the individual tool results above for detailed insights."
        
        return synthesis
    
    async def _handle_error(self, state: MarketIntelligenceState) -> MarketIntelligenceState:
        """Handle errors in the workflow."""
        error_count = state.get("error_count", 0)
        max_retries = state.get("max_retries", 3)
        
        if error_count < max_retries:
            logger.warning(f"Handling error, retry {error_count + 1}/{max_retries}")
            return state
        else:
            logger.error("Max retries exceeded, ending workflow")
            error_message = AIMessage(content="I apologize, but I encountered errors while analyzing the market data. Please try again or contact support.")
            state["messages"].append(error_message)
            return state
    
    async def ainvoke(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Invoke the agent with input data."""
        try:
            # Initialize state
            initial_state = MarketIntelligenceState(
                messages=input_data.get("messages", []),
                market_context={},
                analysis_results={},
                current_tool=None,
                error_count=0,
                max_retries=3,
                analysis_context={}
            )
            
            # Run the graph
            result = await self.graph.ainvoke(initial_state)
            return result
            
        except Exception as e:
            logger.error(f"Error in agent invocation: {e}")
            return {
                "messages": [AIMessage(content="I encountered an error while processing your request. Please try again.")],
                "error": str(e)
            }


async def create_market_intelligence_agent() -> MarketIntelligenceAgent:
    """Create a Market Intelligence agent with MCP tools."""
    try:
        # Load MCP tools
        tools = await get_mcp_tools()
        
        # Create agent
        agent = MarketIntelligenceAgent(tools=tools)
        
        logger.info(f"Created Market Intelligence agent with {len(tools)} tools")
        return agent
        
    except Exception as e:
        logger.error(f"Failed to create Market Intelligence agent: {e}")
        # Return agent without tools if MCP fails
        return MarketIntelligenceAgent(tools=[])


# Export for LangGraph registration
tools = asyncio.run(get_mcp_tools())
