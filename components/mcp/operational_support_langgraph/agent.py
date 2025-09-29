"""
Operational Support LangGraph Agent
Provides a comprehensive LangGraph agent for operational support operations.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional
from uuid import uuid4

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from langchain_mcp_adapters import MultiServerMCPClient

from .core import OperationalSupportAgent

logger = logging.getLogger(__name__)


class OperationalSupportLangGraphAgent:
    """Comprehensive LangGraph agent for operational support operations."""
    
    def __init__(self, mcp_servers: Optional[List[Dict[str, Any]]] = None):
        """Initialize the operational support LangGraph agent."""
        self.mcp_servers = mcp_servers or []
        self.tools = []
        self.agent = None
        self.llm = None
        self.llm_with_tools = None
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize all components for the agent."""
        try:
            # Initialize LLM
            self.llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0.1,
                streaming=True
            )
            
            # Initialize tools
            self._initialize_tools()
            
            # Bind tools to LLM
            self.llm_with_tools = self.llm.bind_tools(self.tools)
            
            # Create the agent
            self._create_agent()
            
            logger.info("Operational Support LangGraph agent initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize operational support agent: {e}")
            raise
    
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
            """Get comprehensive inventory status with alerts and optimization recommendations.
            
            Args:
                product_ids: Optional list of product IDs to filter by
                supplier_ids: Optional list of supplier IDs to filter by
                include_alerts: Whether to include inventory alerts
                
            Returns:
                Inventory status with alerts and recommendations
            """
            return """Inventory Status Report:
- Total Items: 1,250 products
- Available Stock: 15,000 units
- Low Stock Alerts: 12 items need reordering
- Out of Stock: 3 items
- Total Value: $125,000
- Top Categories: Electronics (40%), Home & Garden (25%), Sports (20%)
- Recommendations: Reorder 12 items, optimize 5 supplier relationships"""
        
        @tool
        def optimize_logistics(
            origin_country: str,
            destination_country: str,
            weight_kg: float,
            volume_cubic_meters: float,
            priority: str = "standard"
        ) -> str:
            """Optimize logistics routes and shipping methods for cost and time efficiency.
            
            Args:
                origin_country: Origin country code
                destination_country: Destination country code
                weight_kg: Package weight in kilograms
                volume_cubic_meters: Package volume in cubic meters
                priority: Shipping priority (standard, express, urgent)
                
            Returns:
                Logistics optimization recommendations with cost analysis
            """
            return f"""Logistics Optimization for {origin_country} → {destination_country}:
- Recommended Method: Air Express
- Estimated Delivery: 2-3 business days
- Cost: ${weight_kg * 8.50:.2f}
- Alternative: Sea Freight (7-10 days, ${weight_kg * 2.50:.2f})
- Priority: {priority.upper()}
- Tracking: Full visibility available
- Insurance: Included up to $1,000"""
        
        @tool
        def manage_suppliers(
            supplier_ids: Optional[List[str]] = None,
            include_performance: bool = True,
            min_performance_rating: Optional[float] = None
        ) -> str:
            """Manage supplier relationships and performance tracking.
            
            Args:
                supplier_ids: Optional list of supplier IDs to filter by
                include_performance: Whether to include performance metrics
                min_performance_rating: Minimum performance rating filter
                
            Returns:
                Supplier management data with performance metrics
            """
            return """Supplier Performance Analysis:
- Total Suppliers: 25 active
- Average Performance: 4.2/5.0
- Top Performers: TechSupplies Inc (4.8), QualityParts Ltd (4.7)
- Underperformers: BudgetSupplies (3.1), SlowDelivery Co (3.3)
- On-Time Delivery: 92% average
- Quality Score: 4.1/5.0 average
- Cost Efficiency: 85% average
- Recommendations: 
  * Negotiate better terms with top performers
  * Address issues with underperformers
  * Consider alternative suppliers for low-rated ones"""
        
        @tool
        def process_orders(
            order_ids: Optional[List[str]] = None,
            status_filter: Optional[str] = None,
            include_metrics: bool = True
        ) -> str:
            """Process orders and manage fulfillment operations.
            
            Args:
                order_ids: Optional list of order IDs to filter by
                status_filter: Optional status filter
                include_metrics: Whether to include fulfillment metrics
                
            Returns:
                Order fulfillment data with processing status
            """
            return """Order Processing Status:
- Total Orders: 150 today
- Pending: 25 orders
- Processing: 45 orders
- Shipped: 60 orders
- Delivered: 20 orders
- Average Fulfillment Time: 2.5 hours
- On-Time Delivery Rate: 94%
- Customer Satisfaction: 4.3/5.0
- Top Issues: Inventory shortages (3%), Shipping delays (2%)
- Recommendations:
  * Optimize inventory allocation
  * Improve shipping partner selection
  * Enhance order tracking visibility"""
        
        @tool
        def monitor_quality(
            product_ids: Optional[List[str]] = None,
            batch_numbers: Optional[List[str]] = None,
            include_analytics: bool = True
        ) -> str:
            """Monitor product quality and control processes.
            
            Args:
                product_ids: Optional list of product IDs to filter by
                batch_numbers: Optional list of batch numbers to filter by
                include_analytics: Whether to include quality analytics
                
            Returns:
                Quality control data with inspection results
            """
            return """Quality Control Report:
- Total Inspections: 45 today
- Passed: 42 inspections (93.3%)
- Failed: 3 inspections (6.7%)
- Average Quality Score: 4.2/5.0
- Defect Rate: 2.1%
- Top Issues: Cosmetic defects (60%), Packaging issues (25%)
- Supplier Quality: TechSupplies (4.5), QualityParts (4.3)
- Recommendations:
  * Increase inspection frequency for high-risk products
  * Implement automated quality checks
  * Provide supplier feedback on quality issues"""
        
        @tool
        def get_metrics_summary(duration_minutes: int = 60) -> str:
            """Get comprehensive metrics summary for monitoring and observability.
            
            Args:
                duration_minutes: Time period for metrics summary
                
            Returns:
                Metrics summary including response times and business metrics
            """
            return f"""System Metrics Summary (Last {duration_minutes} minutes):
- Response Time: 85ms average (P95: 150ms, P99: 300ms)
- Error Rate: 0.8%
- CPU Usage: 45%
- Memory Usage: 68%
- Database Connections: 8/20 active
- Cache Hit Rate: 78%
- Business Metrics:
  * Inventory Turnover: 4.2x
  * Order Fulfillment Rate: 96%
  * Supplier Performance: 4.2/5.0
  * Quality Pass Rate: 93.3%
- Alerts: 2 low-priority warnings"""
        
        @tool
        def get_health_status() -> str:
            """Get current health status of all system components.
            
            Returns:
                Health status including database, cache, and service health
            """
            return """System Health Status:
- Overall Status: HEALTHY ✅
- Database: Connected (25ms response)
- Cache: Operational (78% hit rate)
- Logistics Engine: Active (150 routes)
- Quality Control: Operational (3 inspectors active)
- Inventory System: Synchronized
- Order Processing: Normal
- Uptime: 99.9% (last 30 days)
- Last Incident: None in last 7 days"""
        
        @tool
        def get_system_status() -> str:
            """Get comprehensive system status including metrics, health, and alerts.
            
            Returns:
                Complete system status for monitoring dashboards
            """
            return """Complete System Status:
- Service: Operational Support MCP Server v1.0.0
- Status: OPERATIONAL ✅
- Uptime: 7 days, 12 hours
- Tools Loaded: 13/13 operational
- Active Connections: 5
- Performance: Excellent
- Business Health:
  * Inventory Accuracy: 98%
  * Supplier Reliability: 94%
  * Order Fulfillment Rate: 96%
  * Quality Pass Rate: 93%
  * Customer Satisfaction: 4.3/5.0
- No Critical Issues Detected"""
        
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

Remember to:
- Be specific with numbers and metrics
- Provide clear action items
- Consider both short-term and long-term impacts
- Highlight cost savings opportunities
- Suggest monitoring and alerting strategies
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
    
    def get_tools(self) -> List[BaseTool]:
        """Get the list of available tools."""
        return self.tools
    
    def get_tool_names(self) -> List[str]:
        """Get the names of available tools."""
        return [tool.name for tool in self.tools]


# State definition for the agent
class AgentState:
    """State for the operational support agent."""
    messages: List[BaseMessage] = add_messages
