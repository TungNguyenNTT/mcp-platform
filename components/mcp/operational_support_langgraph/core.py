"""
Operational Support LangGraph Core
Provides LangGraph agent integration for operational support operations.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Type
from uuid import uuid4

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from langchain_mcp_adapters import MultiServerMCPClient

from ..operational_support.core import OperationalSupportService
from ..operational_support.models import (
    InventoryStatusResponse,
    LogisticsOptimizationResponse,
    SupplierPerformanceResponse,
    OrderFulfillmentResponse,
    QualityControlResponse,
)

logger = logging.getLogger(__name__)


class OperationalSupportAgent:
    """LangGraph agent for operational support operations."""
    
    def __init__(self, mcp_servers: Optional[List[Dict[str, Any]]] = None):
        """Initialize the operational support agent."""
        self.mcp_servers = mcp_servers or []
        self.tools = []
        self.agent = None
        self._initialize_tools()
        self._create_agent()
    
    def _initialize_tools(self):
        """Initialize MCP tools for operational support."""
        try:
            if self.mcp_servers:
                # Initialize MCP client with operational support server
                mcp_client = MultiServerMCPClient(self.mcp_servers)
                self.tools = mcp_client.get_tools()
                logger.info(f"Loaded {len(self.tools)} MCP tools for operational support")
            else:
                # Fallback to mock tools for testing
                self.tools = self._create_mock_tools()
                logger.info(f"Using {len(self.tools)} mock tools for operational support")
        except Exception as e:
            logger.warning(f"Failed to load MCP tools, using mock tools: {e}")
            self.tools = self._create_mock_tools()
    
    def _create_mock_tools(self) -> List[BaseTool]:
        """Create mock tools for testing when MCP servers are not available."""
        from langchain_core.tools import tool
        
        @tool
        def get_inventory_status(
            product_ids: Optional[List[str]] = None,
            supplier_ids: Optional[List[str]] = None,
            include_alerts: bool = True
        ) -> str:
            """Get comprehensive inventory status with alerts and optimization recommendations."""
            return "Mock inventory status: 100 items in stock, 5 low stock alerts, total value $50,000"
        
        @tool
        def optimize_logistics(
            origin_country: str,
            destination_country: str,
            weight_kg: float,
            volume_cubic_meters: float,
            priority: str = "standard"
        ) -> str:
            """Optimize logistics routes and shipping methods for cost and time efficiency."""
            return f"Mock logistics optimization: Air shipping recommended for {origin_country} to {destination_country}, estimated 3 days, cost $25"
        
        @tool
        def manage_suppliers(
            supplier_ids: Optional[List[str]] = None,
            include_performance: bool = True,
            min_performance_rating: Optional[float] = None
        ) -> str:
            """Manage supplier relationships and performance tracking."""
            return "Mock supplier management: 10 suppliers analyzed, average performance 4.2/5, 2 top performers identified"
        
        @tool
        def process_orders(
            order_ids: Optional[List[str]] = None,
            status_filter: Optional[str] = None,
            include_metrics: bool = True
        ) -> str:
            """Process orders and manage fulfillment operations."""
            return "Mock order processing: 50 orders processed, 45 completed, average fulfillment time 2.5 hours"
        
        @tool
        def monitor_quality(
            product_ids: Optional[List[str]] = None,
            batch_numbers: Optional[List[str]] = None,
            include_analytics: bool = True
        ) -> str:
            """Monitor product quality and control processes."""
            return "Mock quality monitoring: 20 inspections completed, 18 passed, average quality score 4.3/5"
        
        @tool
        def get_metrics_summary(duration_minutes: int = 60) -> str:
            """Get comprehensive metrics summary for monitoring and observability."""
            return "Mock metrics: CPU 45%, Memory 68%, Response time 95ms, Error rate 0.8%"
        
        @tool
        def get_health_status() -> str:
            """Get current health status of all system components."""
            return "Mock health status: All systems healthy, database connected, cache operational"
        
        @tool
        def get_system_status() -> str:
            """Get comprehensive system status including metrics, health, and alerts."""
            return "Mock system status: Operational, 13 tools loaded, uptime 99.9%"
        
        return [
            get_inventory_status,
            optimize_logistics,
            manage_suppliers,
            process_orders,
            monitor_quality,
            get_metrics_summary,
            get_health_status,
            get_system_status,
        ]
    
    def _create_agent(self):
        """Create the LangGraph agent."""
        try:
            # Initialize LLM
            llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0.1,
                streaming=True
            )
            
            # Bind tools to LLM
            llm_with_tools = llm.bind_tools(self.tools)
            
            # Create the graph
            workflow = StateGraph(AgentState)
            
            # Add nodes
            workflow.add_node("agent", self._call_model)
            workflow.add_node("tools", ToolNode(self.tools))
            
            # Add edges
            workflow.add_edge("tools", "agent")
            
            # Set entry point
            workflow.set_entry_point("agent")
            
            # Add conditional edges
            workflow.add_conditional_edges(
                "agent",
                self._should_continue,
                {
                    "continue": "tools",
                    "end": END
                }
            )
            
            # Compile the graph
            self.agent = workflow.compile()
            logger.info("Operational Support LangGraph agent created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create LangGraph agent: {e}")
            raise
    
    def _call_model(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Call the LLM with the current state."""
        messages = state["messages"]
        
        # Create system message
        system_message = SystemMessage(content=self._get_system_prompt())
        
        # Add system message to the beginning
        all_messages = [system_message] + messages
        
        # Call the model
        response = self.llm_with_tools.invoke(all_messages)
        
        return {"messages": [response]}
    
    def _should_continue(self, state: Dict[str, Any]) -> str:
        """Determine whether to continue with tools or end."""
        messages = state["messages"]
        last_message = messages[-1]
        
        # If the LLM makes a tool call, then we continue to the "tools" node
        if last_message.tool_calls:
            return "continue"
        # Otherwise, we stop
        return "end"
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the operational support agent."""
        return """You are an expert Operational Support AI Agent specializing in logistics, inventory management, and fulfillment operations for dropshipping businesses.

Your capabilities include:
- Inventory Management: Real-time tracking, alerts, optimization recommendations
- Logistics Optimization: Route planning, cost analysis, shipping method selection
- Supplier Management: Performance tracking, relationship management, quality monitoring
- Order Fulfillment: Processing, status tracking, delivery optimization
- Quality Control: Inspection monitoring, defect analysis, compliance tracking

When responding to operational support queries:
1. Analyze the business context and requirements
2. Use appropriate tools to gather relevant data
3. Provide actionable insights and recommendations
4. Consider cost optimization and efficiency improvements
5. Highlight potential risks and mitigation strategies
6. Suggest performance metrics and KPIs for monitoring

Always provide specific, actionable recommendations that can be immediately implemented to improve operational efficiency and reduce costs.

Current available tools: {tool_count} operational support tools loaded.
""".format(tool_count=len(self.tools))
    
    async def arun(self, message: str, **kwargs) -> str:
        """Run the agent asynchronously."""
        try:
            # Create initial state
            initial_state = {
                "messages": [HumanMessage(content=message)]
            }
            
            # Run the agent
            result = await self.agent.ainvoke(initial_state)
            
            # Extract the final response
            messages = result["messages"]
            if messages:
                return messages[-1].content
            else:
                return "No response generated"
                
        except Exception as e:
            logger.error(f"Error running operational support agent: {e}")
            return f"Error: {str(e)}"
    
    def run(self, message: str, **kwargs) -> str:
        """Run the agent synchronously."""
        return asyncio.run(self.arun(message, **kwargs))


# State definition for the agent
class AgentState:
    """State for the operational support agent."""
    messages: List[BaseMessage] = add_messages


# Create tools list for easy access
def create_tools(mcp_servers: Optional[List[Dict[str, Any]]] = None) -> List[BaseTool]:
    """Create tools for operational support."""
    agent = OperationalSupportAgent(mcp_servers)
    return agent.tools


# Create agent function
def create_agent(mcp_servers: Optional[List[Dict[str, Any]]] = None) -> OperationalSupportAgent:
    """Create an operational support agent."""
    return OperationalSupportAgent(mcp_servers)


# Export tools for easy access
tools = create_tools()
