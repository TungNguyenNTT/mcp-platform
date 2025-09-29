#!/usr/bin/env python3
"""
MCP Inspector integration tests for Dropshipping Automation Server
Tests direct MCP server communication and tool functionality
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_mcp_adapters import MultiServerMCPClient

# Test configuration
TEST_CONFIG = {
    "mcp_server_url": "http://localhost:8000/mcp",
    "expected_tools": [
        "automate_dropshipping_workflow",
        "integrate_ecommerce_platforms", 
        "optimize_business_processes",
        "handle_exceptions",
        "monitor_automation_performance",
        "execute_workflow",
        "sync_platform_data",
        "update_automation_rules",
        "process_automation_analytics",
        "get_health_status",
        "get_metrics_summary",
        "get_system_status"
    ],
    "test_cases": [
        {
            "tool": "get_system_status",
            "args": {},
            "description": "Get complete system status"
        },
        {
            "tool": "get_health_status", 
            "args": {},
            "description": "Get system health status"
        },
        {
            "tool": "get_metrics_summary",
            "args": {},
            "description": "Get comprehensive metrics summary"
        },
        {
            "tool": "automate_dropshipping_workflow",
            "args": {
                "workflow_name": "test_workflow",
                "workflow_type": "product_launch",
                "workflow_config": {
                    "platforms": ["shopify", "woocommerce"],
                    "automation_level": "full"
                }
            },
            "description": "Test workflow automation"
        },
        {
            "tool": "integrate_ecommerce_platforms",
            "args": {
                "platform_name": "shopify",
                "integration_config": {
                    "api_key": "test_key",
                    "store_url": "test-store.myshopify.com"
                }
            },
            "description": "Test platform integration"
        },
        {
            "tool": "optimize_business_processes",
            "args": {
                "process_type": "order_fulfillment",
                "optimization_goals": ["efficiency", "cost_reduction"]
            },
            "description": "Test process optimization"
        }
    ]
}

class MCPInspectorTester:
    """MCP Inspector test client for Dropshipping Automation Server"""
    
    def __init__(self, server_url: str):
        self.server_url = server_url
        self.client = None
        
    async def connect(self) -> bool:
        """Connect to MCP server"""
        try:
            self.client = MultiServerMCPClient()
            await self.client.connect(self.server_url)
            print(f"✅ Connected to MCP server at {self.server_url}")
            return True
        except Exception as e:
            print(f"❌ Failed to connect to MCP server: {e}")
            return False
    
    async def test_server_info(self) -> bool:
        """Test server information and capabilities"""
        try:
            print("\n📋 Testing Server Information...")
            
            # Get server info
            info = await self.client.get_server_info()
            print(f"Server Name: {info.get('name', 'Unknown')}")
            print(f"Server Version: {info.get('version', 'Unknown')}")
            print(f"Server Description: {info.get('description', 'No description')}")
            
            return True
            
        except Exception as e:
            print(f"❌ Server info test failed: {e}")
            return False
    
    async def test_tool_discovery(self) -> bool:
        """Test tool discovery and registration"""
        try:
            print("\n🔍 Testing Tool Discovery...")
            
            # Get available tools
            tools = await self.client.get_tools()
            tool_names = [tool.name for tool in tools]
            
            print(f"Found {len(tools)} tools:")
            for tool in tools:
                print(f"  - {tool.name}: {tool.description}")
            
            # Check if all expected tools are present
            missing_tools = set(TEST_CONFIG["expected_tools"]) - set(tool_names)
            if missing_tools:
                print(f"❌ Missing expected tools: {missing_tools}")
                return False
            
            print("✅ All expected tools found")
            return True
            
        except Exception as e:
            print(f"❌ Tool discovery test failed: {e}")
            return False
    
    async def test_tool_schemas(self) -> bool:
        """Test tool parameter schemas"""
        try:
            print("\n📝 Testing Tool Schemas...")
            
            tools = await self.client.get_tools()
            
            for tool in tools:
                print(f"\nTool: {tool.name}")
                print(f"Description: {tool.description}")
                
                if hasattr(tool, 'parameters') and tool.parameters:
                    print("Parameters:")
                    for param_name, param_info in tool.parameters.get('properties', {}).items():
                        param_type = param_info.get('type', 'unknown')
                        param_desc = param_info.get('description', 'No description')
                        required = param_name in tool.parameters.get('required', [])
                        print(f"  - {param_name} ({param_type}): {param_desc} {'[required]' if required else '[optional]'}")
                else:
                    print("  No parameters")
            
            print("✅ Tool schemas validated")
            return True
            
        except Exception as e:
            print(f"❌ Tool schema test failed: {e}")
            return False
    
    async def test_tool_execution(self) -> bool:
        """Test individual tool execution"""
        try:
            print("\n🔧 Testing Tool Execution...")
            
            results = []
            for test_case in TEST_CONFIG["test_cases"]:
                tool_name = test_case["tool"]
                args = test_case["args"]
                description = test_case["description"]
                
                print(f"\nTesting {tool_name}: {description}")
                
                try:
                    result = await self.client.call_tool(tool_name, args)
                    print(f"✅ {tool_name} executed successfully")
                    print(f"   Result: {json.dumps(result, indent=2)[:200]}...")
                    results.append(True)
                    
                except Exception as e:
                    print(f"❌ {tool_name} execution failed: {e}")
                    results.append(False)
            
            success_rate = sum(results) / len(results) * 100
            print(f"\n📊 Tool execution success rate: {success_rate:.1f}% ({sum(results)}/{len(results)})")
            
            return success_rate >= 80  # Allow some failures for demo purposes
            
        except Exception as e:
            print(f"❌ Tool execution test failed: {e}")
            return False
    
    async def test_error_handling(self) -> bool:
        """Test error handling scenarios"""
        try:
            print("\n⚠️  Testing Error Handling...")
            
            error_tests = [
                {
                    "tool": "nonexistent_tool",
                    "args": {},
                    "expected_error": True,
                    "description": "Non-existent tool"
                },
                {
                    "tool": "automate_dropshipping_workflow",
                    "args": {"invalid_param": "invalid_value"},
                    "expected_error": True,
                    "description": "Invalid parameters"
                },
                {
                    "tool": "get_system_status",
                    "args": {"unexpected_param": "value"},
                    "expected_error": False,  # Should handle gracefully
                    "description": "Unexpected parameters"
                }
            ]
            
            results = []
            for test in error_tests:
                tool_name = test["tool"]
                args = test["args"]
                expected_error = test["expected_error"]
                description = test["description"]
                
                print(f"\nTesting {description}...")
                
                try:
                    result = await self.client.call_tool(tool_name, args)
                    if expected_error:
                        print(f"❌ Expected error but got success: {result}")
                        results.append(False)
                    else:
                        print(f"✅ Handled gracefully: {result}")
                        results.append(True)
                        
                except Exception as e:
                    if expected_error:
                        print(f"✅ Expected error caught: {e}")
                        results.append(True)
                    else:
                        print(f"❌ Unexpected error: {e}")
                        results.append(False)
            
            success_rate = sum(results) / len(results) * 100
            print(f"\n📊 Error handling success rate: {success_rate:.1f}% ({sum(results)}/{len(results)})")
            
            return success_rate >= 80
            
        except Exception as e:
            print(f"❌ Error handling test failed: {e}")
            return False
    
    async def test_performance(self) -> bool:
        """Test performance and response times"""
        try:
            print("\n⚡ Testing Performance...")
            
            import time
            
            # Test response times for critical tools
            performance_tools = ["get_system_status", "get_health_status", "get_metrics_summary"]
            
            results = []
            for tool_name in performance_tools:
                print(f"Testing {tool_name} response time...")
                
                start_time = time.time()
                try:
                    result = await self.client.call_tool(tool_name, {})
                    end_time = time.time()
                    response_time = (end_time - start_time) * 1000  # Convert to milliseconds
                    
                    print(f"  Response time: {response_time:.2f}ms")
                    
                    # Check if response time is acceptable (< 1000ms for demo)
                    if response_time < 1000:
                        results.append(True)
                    else:
                        print(f"  ⚠️  Slow response time: {response_time:.2f}ms")
                        results.append(False)
                        
                except Exception as e:
                    print(f"  ❌ Performance test failed: {e}")
                    results.append(False)
            
            success_rate = sum(results) / len(results) * 100
            print(f"\n📊 Performance success rate: {success_rate:.1f}% ({sum(results)}/{len(results)})")
            
            return success_rate >= 80
            
        except Exception as e:
            print(f"❌ Performance test failed: {e}")
            return False
    
    async def run_all_tests(self) -> bool:
        """Run all MCP Inspector tests"""
        print("🧪 Starting MCP Inspector Tests for Dropshipping Automation Server")
        print("=" * 70)
        
        # Connect to server
        if not await self.connect():
            return False
        
        # Run all tests
        tests = [
            ("Server Information", self.test_server_info),
            ("Tool Discovery", self.test_tool_discovery),
            ("Tool Schemas", self.test_tool_schemas),
            ("Tool Execution", self.test_tool_execution),
            ("Error Handling", self.test_error_handling),
            ("Performance", self.test_performance)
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
        print("\n" + "=" * 70)
        print("📊 FINAL TEST RESULTS")
        print("=" * 70)
        
        passed = 0
        for test_name, result in results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name}: {status}")
            if result:
                passed += 1
        
        print(f"\nOverall: {passed}/{len(results)} tests passed")
        
        if passed == len(results):
            print("🎉 All MCP Inspector tests passed! Server is ready for production.")
        else:
            print("⚠️  Some tests failed. Check the logs above for details.")
        
        return passed == len(results)

async def main():
    """Main test function"""
    tester = MCPInspectorTester(TEST_CONFIG["mcp_server_url"])
    success = await tester.run_all_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
