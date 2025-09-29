#!/usr/bin/env python3
"""
LangGraph integration for Dropshipping Automation MCP Server
Provides LangGraph agent with MCP tool integration
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_mcp_adapters import MultiServerMCPClient

# Configure logging
logger = logging.getLogger(__name__)

class DropshippingAutomationAgent:
    """LangGraph Agent for Dropshipping Automation"""
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000/mcp", api_key: str = "test-key"):
        self.mcp_server_url = mcp_server_url
        self.api_key = api_key
        self.mcp_client = None
        self.llm = None
        self.tools = []
        self.graph = None
        self._initialized = False
        
    async def initialize(self) -> bool:
        """Initialize the agent with MCP tools"""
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
            
            logger.info("Dropshipping Automation Agent initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize agent: {e}")
            return False
    
    async def run_query(self, query: str) -> Dict[str, Any]:
        """Run a query through the agent"""
        if not self._initialized:
            raise RuntimeError("Agent not initialized. Call initialize() first.")
        
        try:
            messages = [HumanMessage(content=query)]
            result = await self.graph.ainvoke({"messages": messages})
            return result
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise
    
    async def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools"""
        if not self._initialized:
            return []
        
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters
            }
            for tool in self.tools
        ]
    
    async def close(self):
        """Close the agent and clean up resources"""
        if self.mcp_client:
            await self.mcp_client.close()
        self._initialized = False

# Global agent instance
_agent_instance: Optional[DropshippingAutomationAgent] = None

async def get_agent() -> DropshippingAutomationAgent:
    """Get or create the global agent instance"""
    global _agent_instance
    
    if _agent_instance is None:
        _agent_instance = DropshippingAutomationAgent()
        await _agent_instance.initialize()
    
    return _agent_instance

async def create_agent(mcp_server_url: str = "http://localhost:8000/mcp", api_key: str = "test-key") -> DropshippingAutomationAgent:
    """Create a new agent instance"""
    agent = DropshippingAutomationAgent(mcp_server_url, api_key)
    await agent.initialize()
    return agent

# Export tools for LangGraph registration
async def get_tools():
    """Get tools for LangGraph registration"""
    agent = await get_agent()
    return agent.tools

# Export the agent class
__all__ = [
    "DropshippingAutomationAgent",
    "get_agent",
    "create_agent",
    "get_tools"
]
