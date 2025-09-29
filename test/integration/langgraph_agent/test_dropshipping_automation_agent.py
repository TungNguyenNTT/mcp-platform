#!/usr/bin/env python3
"""
Integration tests for Dropshipping Automation LangGraph Agent
Tests the integration between LangGraph and MCP tools
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_mcp_adapters import MultiServerMCPClient

# Test configuration
TEST_CONFIG = {
    "mcp_server_url": "http://localhost:8000/mcp",
    "openai_api_key": os.getenv("OPENAI_API_KEY", "test-key"),
    "test_scenarios": [
        {
            "name": "Workflow Automation",
            "query": "Automate a complete dropshipping workflow for a new product launch including inventory management, order processing, and customer communication.",
            "expected_tools": ["automate_dropshipping_workflow", "execute_workflow"]
        },
        {
            "name": "Platform Integration",
            "query": "Integrate with Shopify and WooCommerce platforms to sync product data, manage inventory levels, and process orders automatically.",
            "expected_tools": ["integrate_ecommerce_platforms", "sync_platform_data"]
        },
        {
            "name": "Process Optimization",
            "query": "Analyze our current dropshipping processes and provide recommendations for improving efficiency, reducing costs, and increasing profit margins.",
            "expected_tools": ["optimize_business_processes", "process_automation_analytics"]
        },
        {
            "name": "Exception Handling",
            "query": "Handle a scenario where a supplier is out of stock for a popular product and automatically find alternative suppliers or notify customers.",
            "expected_tools": ["handle_exceptions", "update_automation_rules"]
        },
        {
            "name": "Performance Monitoring",
            "query": "Monitor the performance of our dropshipping automation system and identify bottlenecks or areas for improvement.",
            "expected_tools": ["monitor_automation_performance", "get_metrics_summary"]
        },
        {
            "name": "Business Process Analysis",
            "query": "Analyze our dropshipping business processes and suggest optimizations for better customer experience and operational efficiency.",
            "expected_tools": ["optimize_business_processes", "process_automation_analytics"]
        },
        {
            "name": "System Health Check",
            "query": "Check the current system health status and provide performance recommendations for the Dropshipping Automation server.",
            "expected_tools": ["get_health_status", "get_system_status"]
        }
    ]
}

class DropshippingAutomationAgent:
    """LangGraph Agent for Dropshipping Automation"""
    
    def __init__(self, mcp_client: MultiServerMCPClient):
        self.mcp_client = mcp_client
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=TEST_CONFIG["openai_api_key"],
            temperature=0.1
        )
        self.tools = []
        self.graph = None
        
    async def initialize(self):
        """Initialize the agent with MCP tools"""
        try:
            # Get available tools from MCP server
            tools = await self.mcp_client.get_tools()
            self.tools = tools
            
            # Create tool node
            tool_node = ToolNode(tools)
            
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
            
            print(f"✅ Agent initialized with {len(self.tools)} tools")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize agent: {e}")
            return False
    
    async def run_query(self, query: str) -> Dict[str, Any]:
        """Run a query through the agent"""
        try:
            messages = [HumanMessage(content=query)]
            result = await self.graph.ainvoke({"messages": messages})
            return result
        except Exception as e:
            print(f"❌ Query failed: {e}")
            return {"error": str(e)}

async def test_mcp_connection():
    """Test MCP server connection"""
    try:
        client = MultiServerMCPClient()
        await client.connect(TEST_CONFIG["mcp_server_url"])
        
        # Test basic connection
        tools = await client.get_tools()
        print(f"✅ MCP connection successful - {len(tools)} tools available")
        
        # List available tools
        print("\n📋 Available MCP Tools:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
        
        return client
        
    except Exception as e:
        print(f"❌ MCP connection failed: {e}")
        return None

async def test_agent_scenarios():
    """Test agent with various business scenarios"""
    print("\n🧪 Testing Dropshipping Automation Agent Scenarios...")
    
    # Connect to MCP server
    client = await test_mcp_connection()
    if not client:
        return False
    
    # Initialize agent
    agent = DropshippingAutomationAgent(client)
    if not await agent.initialize():
        return False
    
    # Test each scenario
    results = []
    for i, scenario in enumerate(TEST_CONFIG["test_scenarios"], 1):
        print(f"\n📝 Test {i}: {scenario['name']}")
        print(f"Query: {scenario['query']}")
        
        try:
            result = await agent.run_query(scenario['query'])
            
            if "error" in result:
                print(f"❌ Test failed: {result['error']}")
                results.append(False)
            else:
                print(f"✅ Test passed - Agent responded successfully")
                results.append(True)
                
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append(False)
    
    # Summary
    passed = sum(results)
    total = len(results)
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    return passed == total

async def test_tool_execution():
    """Test individual tool execution"""
    print("\n🔧 Testing Individual Tool Execution...")
    
    try:
        client = MultiServerMCPClient()
        await client.connect(TEST_CONFIG["mcp_server_url"])
        
        # Test system status tool
        tools = await client.get_tools()
        system_status_tool = next((t for t in tools if t.name == "get_system_status"), None)
        
        if system_status_tool:
            print("Testing get_system_status tool...")
            result = await client.call_tool("get_system_status", {})
            print(f"✅ System status: {result}")
        else:
            print("❌ get_system_status tool not found")
        
        # Test health status tool
        health_tool = next((t for t in tools if t.name == "get_health_status"), None)
        
        if health_tool:
            print("Testing get_health_status tool...")
            result = await client.call_tool("get_health_status", {})
            print(f"✅ Health status: {result}")
        else:
            print("❌ get_health_status tool not found")
        
        return True
        
    except Exception as e:
        print(f"❌ Tool execution test failed: {e}")
        return False

async def main():
    """Main test function"""
    print("🚀 Starting Dropshipping Automation Agent Integration Tests")
    print("=" * 60)
    
    # Check if OpenAI API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not set. Some tests may fail.")
        print("   Set it with: export OPENAI_API_KEY='your-api-key'")
    
    # Run tests
    tests = [
        ("MCP Connection", test_mcp_connection),
        ("Tool Execution", test_tool_execution),
        ("Agent Scenarios", test_agent_scenarios)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name} Test...")
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed: {e}")
            results.append((test_name, False))
    
    # Final summary
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed! Dropshipping Automation Agent is ready.")
    else:
        print("⚠️  Some tests failed. Check the logs above for details.")
    
    return passed == len(results)

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
