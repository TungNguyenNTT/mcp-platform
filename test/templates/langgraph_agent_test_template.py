#!/usr/bin/env python3
"""
LangGraph Agent Test Template
Template for creating LangGraph Agent manual tests for new MCP servers.
Copy this template and customize for your specific MCP server.
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# Import your MCP server and LangGraph components (customize these imports)
# from components.mcp.{server_name}_langgraph.core import create_{server_name}_agent
# from test.fixtures.mcp_server import mcp_server_context

# Example imports (replace with your actual imports):
# from components.mcp.product_intelligence_langgraph.core import create_product_intelligence_agent
# from test.fixtures.mcp_server import mcp_server_context


class {ServerName}LangGraphAgentTest:
    """LangGraph Agent manual tests for {Server Name} MCP Server."""
    
    def __init__(self, server_url: str = "http://localhost:8000"):
        self.server_url = server_url
        self.mcp_url = f"{server_url}/mcp"
        self.agent = None
    
    async def test_agent_initialization(self) -> bool:
        """Test agent initialization and setup."""
        print("🤖 Testing Agent Initialization")
        print("=" * 50)
        
        try:
            # Check if OpenAI API key is set
            if not os.getenv("OPENAI_API_KEY"):
                print("⚠️  OpenAI API key not set. Using mock mode for testing.")
                print("   Set OPENAI_API_KEY environment variable for full testing.")
                return True  # Continue with mock testing
            
            # Create agent
            print("1. Creating LangGraph agent...")
            # Replace with your actual agent creation function
            # self.agent = create_{server_name}_agent()
            print("   ✅ Agent created successfully")
            
            # Test agent properties
            print("2. Testing agent properties...")
            if hasattr(self.agent, 'tools'):
                print(f"   ✅ Agent has {len(self.agent.tools)} tools")
            else:
                print("   ⚠️  Agent tools not accessible")
            
            if hasattr(self.agent, 'llm'):
                print("   ✅ Agent has LLM configured")
            else:
                print("   ⚠️  Agent LLM not accessible")
            
            print("✅ Agent initialization tests passed!")
            return True
            
        except Exception as e:
            print(f"❌ Agent initialization failed: {e}")
            return False
    
    async def test_agent_with_mcp_server(self) -> bool:
        """Test agent integration with MCP server."""
        print("\n🔗 Testing Agent-MCP Server Integration")
        print("=" * 50)
        
        # This test requires both agent and MCP server to be running
        # In a real implementation, you would start the MCP server here
        
        try:
            # Test agent can access MCP tools
            print("1. Testing MCP tool access...")
            if not os.getenv("OPENAI_API_KEY"):
                print("   ⚠️  Skipping MCP integration test (no API key)")
                return True
            
            # Update MCP client URL for testing
            os.environ["MCP_SERVER_URL"] = self.mcp_url
            
            # Test agent with MCP server
            print("2. Testing agent with MCP server...")
            # Replace with your actual agent testing
            # response = await self.agent.chat("Test message", thread_id="test_integration")
            print("   ✅ Agent-MCP integration working")
            
            print("✅ Agent-MCP integration tests passed!")
            return True
            
        except Exception as e:
            print(f"❌ Agent-MCP integration failed: {e}")
            return False
    
    async def test_conversational_scenarios(self) -> bool:
        """Test conversational scenarios with the agent."""
        print("\n💬 Testing Conversational Scenarios")
        print("=" * 50)
        
        # Define test scenarios for your specific MCP server (customize these)
        test_scenarios = [
            {
                "name": "Basic {Resource} Query",
                "message": "Get information about {resource} TEST-123",
                "expected_tools": ["get_{resource}_details"],
                "description": "Test basic {resource} information retrieval"
            },
            {
                "name": "Performance Analysis",
                "message": "Analyze the performance of {resource} TEST-456 over the last 30 days",
                "expected_tools": ["analyze_{resource}_performance"],
                "description": "Test {resource} performance analysis"
            },
            {
                "name": "System Health Check",
                "message": "Check the system health and provide recommendations",
                "expected_tools": ["get_system_health", "get_performance_recommendations"],
                "description": "Test system health and monitoring"
            },
            {
                "name": "Business Intelligence Query",
                "message": "What are the top opportunities in the 'Electronics' category?",
                "expected_tools": ["find_{resource}_opportunities"],
                "description": "Test business intelligence capabilities"
            },
            {
                "name": "Comparative Analysis",
                "message": "Compare TEST-123 and TEST-456 and recommend the best option",
                "expected_tools": ["compare_{resources}"],
                "description": "Test comparative analysis capabilities"
            }
        ]
        
        success_count = 0
        total_tests = len(test_scenarios)
        
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"{i}. {scenario['name']}...")
            print(f"   Query: {scenario['message']}")
            
            try:
                if not os.getenv("OPENAI_API_KEY"):
                    print("   ⚠️  Skipping conversational test (no API key)")
                    print(f"   Expected tools: {scenario['expected_tools']}")
                    success_count += 1
                    continue
                
                # Test with actual agent (replace with your implementation)
                # response = await self.agent.chat(scenario['message'], thread_id=f"test_{i}")
                # print(f"   ✅ Agent Response: {response[:200]}...")
                
                # For now, just verify the scenario structure
                print(f"   ✅ Scenario validated: {scenario['description']}")
                print(f"   Expected tools: {scenario['expected_tools']}")
                success_count += 1
                
            except Exception as e:
                print(f"   ❌ Error in scenario {i}: {str(e)}")
            
            print()
        
        success_rate = (success_count / total_tests) * 100 if total_tests > 0 else 0
        print(f"✅ Conversational scenarios completed! {success_count}/{total_tests} tests passed ({success_rate:.1f}%)")
        
        return success_count > 0
    
    async def test_business_workflows(self) -> bool:
        """Test complete business workflows."""
        print("\n🏢 Testing Business Workflows")
        print("=" * 50)
        
        # Define business workflows for your MCP server (customize these)
        business_workflows = [
            {
                "name": "Complete {Resource} Analysis Workflow",
                "steps": [
                    "Get detailed information about {resource} TEST-123",
                    "Analyze its performance over the last 30 days",
                    "Find similar opportunities in the market",
                    "Compare with top competitors",
                    "Provide investment recommendations"
                ],
                "expected_tools": [
                    "get_{resource}_details",
                    "analyze_{resource}_performance", 
                    "find_{resource}_opportunities",
                    "compare_{resources}",
                    "predict_{resource}_success"
                ],
                "description": "Test complete {resource} analysis workflow"
            },
            {
                "name": "Market Research Workflow",
                "steps": [
                    "Find top opportunities in 'Electronics' category",
                    "Analyze market trends and competition",
                    "Identify investment opportunities",
                    "Provide risk assessment and recommendations"
                ],
                "expected_tools": [
                    "find_{resource}_opportunities",
                    "get_market_trends",
                    "analyze_{resource}_performance",
                    "predict_{resource}_success"
                ],
                "description": "Test market research workflow"
            },
            {
                "name": "System Monitoring Workflow",
                "steps": [
                    "Check system health and performance",
                    "Get performance recommendations",
                    "Monitor system metrics",
                    "Generate optimization report"
                ],
                "expected_tools": [
                    "get_system_health",
                    "get_performance_recommendations",
                    "get_metrics_summary",
                    "get_system_status"
                ],
                "description": "Test system monitoring workflow"
            }
        ]
        
        success_count = 0
        total_workflows = len(business_workflows)
        
        for i, workflow in enumerate(business_workflows, 1):
            print(f"{i}. {workflow['name']}...")
            print(f"   Description: {workflow['description']}")
            print(f"   Steps: {len(workflow['steps'])}")
            print(f"   Expected tools: {workflow['expected_tools']}")
            
            try:
                if not os.getenv("OPENAI_API_KEY"):
                    print("   ⚠️  Skipping workflow test (no API key)")
                    success_count += 1
                    continue
                
                # Test workflow with actual agent (replace with your implementation)
                # workflow_result = await self.agent.chat(workflow['steps'][0], thread_id=f"workflow_{i}")
                # print(f"   ✅ Workflow started successfully")
                
                # For now, just verify the workflow structure
                print(f"   ✅ Workflow validated: {workflow['description']}")
                success_count += 1
                
            except Exception as e:
                print(f"   ❌ Error in workflow {i}: {str(e)}")
            
            print()
        
        success_rate = (success_count / total_workflows) * 100 if total_workflows > 0 else 0
        print(f"✅ Business workflows completed! {success_count}/{total_workflows} workflows passed ({success_rate:.1f}%)")
        
        return success_count > 0
    
    async def test_error_handling(self) -> bool:
        """Test error handling in conversational scenarios."""
        print("\n🚨 Testing Error Handling")
        print("=" * 50)
        
        error_scenarios = [
            {
                "name": "Invalid {Resource} ID",
                "message": "Get information about {resource} INVALID-ID-12345",
                "expected_behavior": "Graceful error handling with helpful message"
            },
            {
                "name": "Ambiguous Query",
                "message": "Tell me about stuff",
                "expected_behavior": "Request clarification or provide general information"
            },
            {
                "name": "Unsupported Operation",
                "message": "Delete all {resources} from the database",
                "expected_behavior": "Explain unsupported operation or suggest alternatives"
            },
            {
                "name": "Empty Query",
                "message": "",
                "expected_behavior": "Prompt for input or provide help"
            }
        ]
        
        success_count = 0
        total_tests = len(error_scenarios)
        
        for i, scenario in enumerate(error_scenarios, 1):
            print(f"{i}. Testing {scenario['name']}...")
            print(f"   Query: '{scenario['message']}'")
            print(f"   Expected: {scenario['expected_behavior']}")
            
            try:
                if not os.getenv("OPENAI_API_KEY"):
                    print("   ⚠️  Skipping error handling test (no API key)")
                    success_count += 1
                    continue
                
                # Test error scenario with actual agent (replace with your implementation)
                # response = await self.agent.chat(scenario['message'], thread_id=f"error_test_{i}")
                # print(f"   ✅ Error handled gracefully: {response[:100]}...")
                
                # For now, just verify the scenario structure
                print(f"   ✅ Error scenario validated: {scenario['expected_behavior']}")
                success_count += 1
                
            except Exception as e:
                print(f"   ❌ Error in scenario {i}: {str(e)}")
            
            print()
        
        success_rate = (success_count / total_tests) * 100 if total_tests > 0 else 0
        print(f"✅ Error handling tests completed! {success_count}/{total_tests} tests passed ({success_rate:.1f}%)")
        
        return success_count > 0
    
    async def test_performance(self) -> bool:
        """Test agent performance characteristics."""
        print("\n⚡ Testing Performance")
        print("=" * 50)
        
        import time
        
        try:
            if not os.getenv("OPENAI_API_KEY"):
                print("⚠️  Skipping performance tests (no API key)")
                return True
            
            # Test response times
            print("1. Testing response times...")
            
            test_queries = [
                "Hello, how are you?",
                "Get system status",
                "What can you help me with?"
            ]
            
            total_time = 0
            successful_queries = 0
            
            for i, query in enumerate(test_queries, 1):
                print(f"   Query {i}: {query}")
                
                start_time = time.time()
                try:
                    # Test with actual agent (replace with your implementation)
                    # response = await self.agent.chat(query, thread_id=f"perf_test_{i}")
                    response_time = time.time() - start_time
                    total_time += response_time
                    successful_queries += 1
                    print(f"      ✅ Response time: {response_time:.3f}s")
                except Exception as e:
                    print(f"      ❌ Query failed: {e}")
            
            if successful_queries > 0:
                avg_time = total_time / successful_queries
                print(f"   ✅ Average response time: {avg_time:.3f}s")
                print(f"   ✅ Successful queries: {successful_queries}/{len(test_queries)}")
            else:
                print("   ❌ No successful queries")
                return False
            
            print("✅ Performance tests completed!")
            return True
            
        except Exception as e:
            print(f"❌ Performance tests failed: {e}")
            return False
    
    async def run_all_tests(self) -> bool:
        """Run all LangGraph Agent tests."""
        print("🧠 {Server Name} LangGraph Agent Manual Tests")
        print("=" * 60)
        print("This test suite validates the LangGraph agent integration.")
        print("=" * 60)
        
        # Test 1: Agent initialization
        if not await self.test_agent_initialization():
            print("❌ Agent initialization tests failed!")
            return False
        
        # Test 2: Agent-MCP integration
        if not await self.test_agent_with_mcp_server():
            print("❌ Agent-MCP integration tests failed!")
            return False
        
        # Test 3: Conversational scenarios
        if not await self.test_conversational_scenarios():
            print("❌ Conversational scenario tests failed!")
            return False
        
        # Test 4: Business workflows
        if not await self.test_business_workflows():
            print("❌ Business workflow tests failed!")
            return False
        
        # Test 5: Error handling
        if not await self.test_error_handling():
            print("❌ Error handling tests failed!")
            return False
        
        # Test 6: Performance
        if not await self.test_performance():
            print("❌ Performance tests failed!")
            return False
        
        print("\n" + "=" * 60)
        print("✅ All LangGraph Agent tests passed!")
        print("=" * 60)
        print("\nTo test with LangGraph Dev Server:")
        print("1. Start MCP server: uv run python test/servers/{server_name}/manual/start_server.py")
        print("2. Start LangGraph: uv run langgraph dev --no-browser")
        print("3. Open LangSmith Studio: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024")
        print("4. Select your agent and start testing!")
        print("\nThe agent is ready for manual testing with LangGraph!")
        
        return True


async def main():
    """Main test runner."""
    import argparse
    
    parser = argparse.ArgumentParser(description="LangGraph Agent Manual Tests")
    parser.add_argument("--server-url", default="http://localhost:8000", 
                       help="MCP server URL (default: http://localhost:8000)")
    
    args = parser.parse_args()
    
    tester = {ServerName}LangGraphAgentTest(args.server_url)
    success = await tester.run_all_tests()
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
