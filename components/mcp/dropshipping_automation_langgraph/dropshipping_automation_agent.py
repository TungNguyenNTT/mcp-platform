#!/usr/bin/env python3
"""
Main LangGraph entry point for Dropshipping Automation Agent
This file is used by LangGraph dev server
"""

import asyncio
import logging
import os
from typing import Dict, Any

from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_mcp_adapters import MultiServerMCPClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "test-key")

class DropshippingAutomationAgent:
    """LangGraph Agent for Dropshipping Automation"""
    
    def __init__(self):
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
            await self.mcp_client.connect(MCP_SERVER_URL)
            logger.info(f"Connected to MCP server at {MCP_SERVER_URL}")
            
            # Get available tools
            self.tools = await self.mcp_client.get_tools()
            logger.info(f"Loaded {len(self.tools)} MCP tools")
            
            # Initialize LLM
            self.llm = ChatOpenAI(
                model="gpt-4o-mini",
                api_key=OPENAI_API_KEY,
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
    
    async def close(self):
        """Close the agent and clean up resources"""
        if self.mcp_client:
            await self.mcp_client.close()
        self._initialized = False

# Global agent instance
_agent_instance: DropshippingAutomationAgent = None

async def get_agent() -> DropshippingAutomationAgent:
    """Get or create the global agent instance"""
    global _agent_instance
    
    if _agent_instance is None:
        _agent_instance = DropshippingAutomationAgent()
        await _agent_instance.initialize()
    
    return _agent_instance

# Export for LangGraph
async def get_tools():
    """Get tools for LangGraph registration"""
    agent = await get_agent()
    return agent.tools

# Main function for testing
async def main():
    """Main function for testing"""
    agent = await get_agent()
    
    # Test queries
    test_queries = [
        "Automate a complete dropshipping workflow for a new product launch including inventory management, order processing, and customer communication.",
        "Integrate with Shopify and WooCommerce platforms to sync product data, manage inventory levels, and process orders automatically.",
        "Analyze our current dropshipping processes and provide recommendations for improving efficiency, reducing costs, and increasing profit margins.",
        "Handle a scenario where a supplier is out of stock for a popular product and automatically find alternative suppliers or notify customers.",
        "Monitor the performance of our dropshipping automation system and identify bottlenecks or areas for improvement."
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🧪 Test Query {i}: {query}")
        try:
            result = await agent.run_query(query)
            print(f"✅ Response received")
            if "messages" in result and result["messages"]:
                last_message = result["messages"][-1]
                if hasattr(last_message, 'content'):
                    print(f"Response: {last_message.content[:200]}...")
        except Exception as e:
            print(f"❌ Query failed: {e}")
    
    await agent.close()

if __name__ == "__main__":
    asyncio.run(main())
