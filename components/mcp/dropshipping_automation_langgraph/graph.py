#!/usr/bin/env python3
"""
Main LangGraph graph definition for Dropshipping Automation Agent
"""

import asyncio
import logging
from typing import Dict, Any, List
from pathlib import Path

from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_mcp_adapters import MultiServerMCPClient

# Configure logging
logger = logging.getLogger(__name__)

class DropshippingAutomationGraph:
    """LangGraph graph for Dropshipping Automation Agent"""
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000/mcp", api_key: str = "test-key"):
        self.mcp_server_url = mcp_server_url
        self.api_key = api_key
        self.mcp_client = None
        self.llm = None
        self.tools = []
        self.graph = None
        self._initialized = False
        
    async def initialize(self) -> bool:
        """Initialize the graph with MCP tools"""
        try:
            # Initialize MCP client
            self.mcp_client = MultiServerMCPClient()
            await self.mcp_client.connect(self.mcp_server_url)
            logger.info(f"Connected to MCP server at {self.mcp_server_url}")
            
            # Get available tools
            self.tools = await self.mcp_client.get_tools()
            logger.info(f"Loaded {len(self.tools)} MCP tools")
            
            # Initialize LLM
            self.llm = ChatOpenAI(
                model="gpt-4o-mini",
                api_key=self.api_key,
                temperature=0.1
            )
            
            # Create tool node
            tool_node = ToolNode(self.tools)
            
            # Define the graph
            def should_continue(state: Dict[str, Any]) -> str:
                messages = state["messages"]
                last_message = messages[-1]
                if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                    return "tools"
                return END
            
            def call_model(state: Dict[str, Any]) -> Dict[str, Any]:
                messages = state["messages"]
                response = self.llm.invoke(messages)
                return {"messages": [response]}
            
            # Build the graph
            workflow = StateGraph({"messages": list})
            workflow.add_node("agent", call_model)
            workflow.add_node("tools", tool_node)
            workflow.add_edge("tools", "agent")
            workflow.add_conditional_edges("agent", should_continue)
            workflow.set_entry_point("agent")
            
            self.graph = workflow.compile()
            self._initialized = True
            
            logger.info("Dropshipping Automation Graph initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize graph: {e}")
            return False
    
    async def run_query(self, query: str) -> Dict[str, Any]:
        """Run a query through the graph"""
        if not self._initialized:
            raise RuntimeError("Graph not initialized. Call initialize() first.")
        
        try:
            messages = [HumanMessage(content=query)]
            result = await self.graph.ainvoke({"messages": messages})
            return result
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise
    
    async def close(self):
        """Close the graph and clean up resources"""
        if self.mcp_client:
            await self.mcp_client.close()
        self._initialized = False

# Global graph instance
_graph_instance: DropshippingAutomationGraph = None

async def get_graph() -> DropshippingAutomationGraph:
    """Get or create the global graph instance"""
    global _graph_instance
    
    if _graph_instance is None:
        _graph_instance = DropshippingAutomationGraph()
        await _graph_instance.initialize()
    
    return _graph_instance

async def create_graph(mcp_server_url: str = "http://localhost:8000/mcp", api_key: str = "test-key") -> DropshippingAutomationGraph:
    """Create a new graph instance"""
    graph = DropshippingAutomationGraph(mcp_server_url, api_key)
    await graph.initialize()
    return graph

# Export the graph class
__all__ = [
    "DropshippingAutomationGraph",
    "get_graph",
    "create_graph"
]
