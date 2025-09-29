"""
Elasticsearch LangGraph Agent Core

Main agent implementation for Elasticsearch search and analytics operations.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters import MultiServerMCPClient

from .tools import get_elasticsearch_tools

logger = logging.getLogger(__name__)


class ElasticsearchAgent:
    """Elasticsearch AI Agent with MCP tools integration."""
    
    def __init__(
        self,
        mcp_client: Optional[MultiServerMCPClient] = None,
        llm: Optional[ChatOpenAI] = None,
        tools: Optional[List[BaseTool]] = None
    ):
        """Initialize the Elasticsearch agent."""
        self.mcp_client = mcp_client or self._create_mcp_client()
        self.llm = llm or self._create_llm()
        self.tools = tools or get_elasticsearch_tools()
        
        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)
        
        logger.info("Elasticsearch agent initialized with %d tools", len(self.tools))
    
    def _create_mcp_client(self) -> MultiServerMCPClient:
        """Create MCP client for Elasticsearch server."""
        try:
            client = MultiServerMCPClient()
            client.add_server(
                name="elasticsearch",
                url="http://localhost:8000/mcp"
            )
            return client
        except Exception as e:
            logger.warning("Failed to create MCP client: %s", e)
            return None
    
    def _create_llm(self) -> ChatOpenAI:
        """Create LLM instance."""
        return ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.1,
            max_tokens=2000
        )
    
    async def ainvoke(self, messages: List[BaseMessage]) -> AIMessage:
        """Process messages and return AI response."""
        try:
            # Get LLM response with tool calls
            response = await self.llm_with_tools.ainvoke(messages)
            
            # Process tool calls if any
            if response.tool_calls:
                tool_messages = await self._process_tool_calls(response.tool_calls)
                messages.extend([response] + tool_messages)
                
                # Get final response after tool execution
                final_response = await self.llm_with_tools.ainvoke(messages)
                return final_response
            
            return response
            
        except Exception as e:
            logger.error("Error in agent processing: %s", e)
            return AIMessage(
                content=f"I encountered an error while processing your request: {str(e)}. Please try again or rephrase your question."
            )
    
    async def _process_tool_calls(self, tool_calls: List[Dict[str, Any]]) -> List[ToolMessage]:
        """Process tool calls and return tool messages."""
        tool_messages = []
        
        for tool_call in tool_calls:
            try:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                tool_id = tool_call["id"]
                
                # Execute tool via MCP client
                if self.mcp_client:
                    result = await self.mcp_client.call_tool(
                        server_name="elasticsearch",
                        tool_name=tool_name,
                        arguments=tool_args
                    )
                    
                    # Create tool message
                    tool_message = ToolMessage(
                        content=str(result.get("content", "Tool executed successfully")),
                        tool_call_id=tool_id
                    )
                    tool_messages.append(tool_message)
                else:
                    # Fallback response when MCP client is not available
                    tool_message = ToolMessage(
                        content=f"Tool {tool_name} is not available (MCP client not connected)",
                        tool_call_id=tool_id
                    )
                    tool_messages.append(tool_message)
                    
            except Exception as e:
                logger.error("Error executing tool %s: %s", tool_call.get("name"), e)
                tool_message = ToolMessage(
                    content=f"Error executing tool: {str(e)}",
                    tool_call_id=tool_call.get("id", "unknown")
                )
                tool_messages.append(tool_message)
        
        return tool_messages
    
    async def search_products(
        self,
        query: str,
        index_name: str = "products",
        filters: Optional[Dict[str, Any]] = None,
        size: int = 20
    ) -> str:
        """Search for products using Elasticsearch."""
        try:
            if self.mcp_client:
                result = await self.mcp_client.call_tool(
                    server_name="elasticsearch",
                    tool_name="search_products",
                    arguments={
                        "query": query,
                        "index_name": index_name,
                        "filters": filters or {},
                        "size": size
                    }
                )
                return str(result.get("content", "No results found"))
            else:
                return "Search service is not available"
        except Exception as e:
            logger.error("Error searching products: %s", e)
            return f"Error searching products: {str(e)}"
    
    async def analyze_sales_data(
        self,
        index_name: str = "orders",
        aggregation_type: str = "date_histogram",
        time_period: str = "30d",
        metrics: List[str] = None
    ) -> str:
        """Analyze sales data using Elasticsearch aggregations."""
        try:
            if self.mcp_client:
                result = await self.mcp_client.call_tool(
                    server_name="elasticsearch",
                    tool_name="analyze_sales_data",
                    arguments={
                        "index_name": index_name,
                        "aggregation_type": aggregation_type,
                        "time_period": time_period,
                        "metrics": metrics or ["sum", "avg", "count"]
                    }
                )
                return str(result.get("content", "No analytics data available"))
            else:
                return "Analytics service is not available"
        except Exception as e:
            logger.error("Error analyzing sales data: %s", e)
            return f"Error analyzing sales data: {str(e)}"
    
    async def monitor_system_health(
        self,
        cluster_name: str = "default",
        include_node_stats: bool = True,
        include_index_stats: bool = True
    ) -> str:
        """Monitor Elasticsearch system health."""
        try:
            if self.mcp_client:
                result = await self.mcp_client.call_tool(
                    server_name="elasticsearch",
                    tool_name="monitor_system_health",
                    arguments={
                        "cluster_name": cluster_name,
                        "include_node_stats": include_node_stats,
                        "include_index_stats": include_index_stats
                    }
                )
                return str(result.get("content", "Health monitoring not available"))
            else:
                return "Health monitoring service is not available"
        except Exception as e:
            logger.error("Error monitoring system health: %s", e)
            return f"Error monitoring system health: {str(e)}"
    
    async def get_system_status(self) -> str:
        """Get complete system status."""
        try:
            if self.mcp_client:
                result = await self.mcp_client.call_tool(
                    server_name="elasticsearch",
                    tool_name="get_elasticsearch_system_status",
                    arguments={}
                )
                return str(result.get("content", "System status not available"))
            else:
                return "System status service is not available"
        except Exception as e:
            logger.error("Error getting system status: %s", e)
            return f"Error getting system status: {str(e)}"


def create_elasticsearch_agent(
    mcp_client: Optional[MultiServerMCPClient] = None,
    llm: Optional[ChatOpenAI] = None
) -> ElasticsearchAgent:
    """Create and configure Elasticsearch agent."""
    return ElasticsearchAgent(mcp_client=mcp_client, llm=llm)
