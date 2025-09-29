"""
Integration Servers LangGraph Agent

This module provides a LangGraph React Agent that can use Integration Servers MCP tools
for comprehensive integration management tasks including e-commerce, payment processing,
shipping, and data synchronization.
"""

import asyncio
import os
from typing import Any, Dict, List, Optional, Sequence, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from langchain_mcp_adapters import MultiServerMCPClient

from components.mcp.integration_servers.core import IntegrationService
from components.mcp.cache.core import CacheManager
from components.mcp.database.core import DatabaseManager


class AgentState(TypedDict):
    """State for the Integration Servers agent."""
    messages: Sequence[BaseMessage]
    current_task: Optional[str]
    integration_context: Dict[str, Any]
    error_count: int
    max_errors: int


class IntegrationServersAgent:
    """
    LangGraph React Agent for Integration Servers MCP.
    
    This agent can handle complex integration tasks including:
    - E-commerce platform integration (Shopify, WooCommerce, Magento, etc.)
    - Payment processor integration (Stripe, PayPal, Square, etc.)
    - Shipping provider integration (FedEx, UPS, DHL, etc.)
    - Data synchronization across platforms
    - Webhook management and configuration
    - Integration monitoring and analytics
    """
    
    def __init__(
        self,
        openai_api_key: Optional[str] = None,
        mcp_servers: Optional[Dict[str, str]] = None,
        max_errors: int = 3
    ):
        """
        Initialize the Integration Servers agent.
        
        Args:
            openai_api_key: OpenAI API key for the language model
            mcp_servers: Dictionary of MCP server names to URLs
            max_errors: Maximum number of errors before giving up
        """
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.mcp_servers = mcp_servers or {
            "integration_servers": "http://localhost:8000/mcp"
        }
        self.max_errors = max_errors
        
        # Initialize services
        self.cache_manager = CacheManager()
        self.database_manager = DatabaseManager()
        self.integration_service = IntegrationService(
            cache_manager=self.cache_manager,
            database_manager=self.database_manager
        )
        
        # Initialize MCP client
        self.mcp_client = MultiServerMCPClient(self.mcp_servers)
        
        # Initialize language model
        self.llm = ChatOpenAI(
            model="gpt-4o",
            api_key=self.openai_api_key,
            temperature=0.1
        )
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state graph."""
        # Create the graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._call_agent)
        workflow.add_node("tools", ToolNode(self._get_tools()))
        
        # Add edges
        workflow.set_entry_point("agent")
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": END
            }
        )
        workflow.add_edge("tools", "agent")
        
        return workflow.compile()
    
    def _get_tools(self) -> List[BaseTool]:
        """Get the available MCP tools."""
        try:
            # Load tools from MCP servers
            tools = self.mcp_client.get_tools()
            return tools
        except Exception as e:
            print(f"Warning: Could not load MCP tools: {e}")
            # Return empty list if MCP tools are not available
            return []
    
    def _call_agent(self, state: AgentState) -> Dict[str, Any]:
        """Call the language model agent."""
        messages = state["messages"]
        
        # Create system message with integration context
        system_message = self._create_system_message(state)
        messages_with_system = [system_message] + list(messages)
        
        # Get response from language model
        response = self.llm.invoke(messages_with_system)
        
        return {
            "messages": [response],
            "current_task": self._extract_task(response.content),
            "integration_context": state.get("integration_context", {}),
            "error_count": state.get("error_count", 0)
        }
    
    def _create_system_message(self, state: AgentState) -> SystemMessage:
        """Create system message with integration context."""
        context = state.get("integration_context", {})
        
        system_prompt = f"""You are an expert Integration Servers AI agent specializing in third-party platform integration, data synchronization, and API management.

## Your Capabilities

You can help with:
- **E-commerce Integration**: Shopify, WooCommerce, Magento, BigCommerce, PrestaShop
- **Payment Processing**: Stripe, PayPal, Square, Authorize.Net, Braintree, Adyen
- **Shipping Providers**: FedEx, UPS, DHL, USPS, Canada Post, Royal Mail
- **Data Synchronization**: Real-time and batch data sync across platforms
- **Webhook Management**: Event handling and API webhook configuration
- **Integration Monitoring**: Performance tracking and health monitoring

## Current Context
{self._format_context(context)}

## Available Tools
You have access to 13 specialized integration tools:
1. `integrate_ecommerce_platforms` - Set up e-commerce platform integrations
2. `integrate_payment_processors` - Configure payment processing
3. `integrate_shipping_providers` - Set up shipping integrations
4. `sync_platform_data` - Synchronize data across platforms
5. `manage_integration_webhooks` - Create and manage webhooks
6. `query_integration_data` - Query integration databases
7. `update_integration_config` - Update integration configurations
8. `sync_integration_metrics` - Sync performance metrics
9. `process_integration_analytics` - Process analytics data
10. `get_metrics_summary` - Get comprehensive metrics
11. `get_health_status` - Check system health
12. `get_performance_recommendations` - Get optimization recommendations
13. `get_system_status` - Get complete system status

## Guidelines
- Always provide detailed, actionable recommendations
- Explain the technical steps clearly
- Consider security and performance implications
- Provide error handling and monitoring suggestions
- Use the most appropriate tools for each task
- If a tool fails, try alternative approaches or explain limitations

## Error Handling
- If you encounter errors, try to understand the root cause
- Suggest troubleshooting steps
- Provide fallback options when possible
- Document any limitations or requirements

Remember: You are helping with real integration challenges that affect business operations. Be thorough, accurate, and considerate of the business impact."""
        
        return SystemMessage(content=system_prompt)
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format the integration context for the system message."""
        if not context:
            return "No specific context available. Starting fresh integration task."
        
        context_str = "## Integration Context\n"
        for key, value in context.items():
            context_str += f"- **{key}**: {value}\n"
        
        return context_str
    
    def _extract_task(self, content: str) -> Optional[str]:
        """Extract the current task from the agent's response."""
        # Simple task extraction - could be enhanced with more sophisticated parsing
        if "integrate" in content.lower():
            return "integration"
        elif "sync" in content.lower():
            return "synchronization"
        elif "webhook" in content.lower():
            return "webhook_management"
        elif "monitor" in content.lower():
            return "monitoring"
        return None
    
    def _should_continue(self, state: AgentState) -> str:
        """Determine whether to continue or end the conversation."""
        messages = state["messages"]
        last_message = messages[-1]
        
        # Check for tool calls
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "continue"
        
        # Check for explicit end signals
        if "thank you" in last_message.content.lower() or "done" in last_message.content.lower():
            return "end"
        
        # Check error count
        if state.get("error_count", 0) >= self.max_errors:
            return "end"
        
        # Default to continue
        return "continue"
    
    async def arun(self, message: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Run the agent asynchronously.
        
        Args:
            message: User message
            context: Optional integration context
            
        Returns:
            Agent response
        """
        initial_state = {
            "messages": [HumanMessage(content=message)],
            "current_task": None,
            "integration_context": context or {},
            "error_count": 0,
            "max_errors": self.max_errors
        }
        
        try:
            result = await self.graph.ainvoke(initial_state)
            return result["messages"][-1].content
        except Exception as e:
            return f"I encountered an error: {str(e)}. Please try again or check the system status."
    
    def run(self, message: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Run the agent synchronously.
        
        Args:
            message: User message
            context: Optional integration context
            
        Returns:
            Agent response
        """
        return asyncio.run(self.arun(message, context))


# Create a global agent instance
def create_agent(openai_api_key: Optional[str] = None) -> IntegrationServersAgent:
    """Create a new Integration Servers agent instance."""
    return IntegrationServersAgent(openai_api_key=openai_api_key)


# Export tools for LangGraph registration
def get_tools() -> List[BaseTool]:
    """Get the available tools for LangGraph registration."""
    try:
        # Create a temporary agent to get tools
        agent = IntegrationServersAgent()
        return agent._get_tools()
    except Exception as e:
        print(f"Warning: Could not load tools: {e}")
        return []


# Export tools
tools = get_tools()

# Register the graph with LangGraph
def register_graph():
    """Register the graph with LangGraph dev server."""
    try:
        from langgraph.graph import register_graph
        
        agent = IntegrationServersAgent()
        register_graph(
            graph=agent.graph,
            graph_id="integration_servers_agent",
            description="Integration Servers AI Agent for third-party platform integration, data synchronization, and API management"
        )
        print("✅ Registered Integration Servers agent graph with id 'integration_servers_agent'")
    except Exception as e:
        print(f"❌ Failed to register graph: {e}")


if __name__ == "__main__":
    # Register the graph when run directly
    register_graph()
