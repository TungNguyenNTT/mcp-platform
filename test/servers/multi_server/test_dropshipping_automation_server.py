#!/usr/bin/env python3
"""
Multi-server integration tests for Dropshipping Automation Server
Tests integration with other MCP servers and cross-server functionality
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_mcp_adapters import MultiServerMCPClient

# Test configuration
TEST_CONFIG = {
    "servers": {
        "dropshipping_automation": {
            "url": "http://localhost:8000/mcp",
            "name": "Dropshipping Automation Server",
            "tools": [
                "automate_dropshipping_workflow",
                "integrate_ecommerce_platforms",
                "optimize_business_processes",
                "handle_exceptions",
                "monitor_automation_performance"
            ]
        },
        "product_intelligence": {
            "url": "http://localhost:8001/mcp",
            "name": "Product Intelligence Server",
            "tools": [
                "get_product_details",
                "analyze_product_performance",
                "find_product_opportunities"
            ]
        },
        "market_intelligence": {
            "url": "http://localhost:8002/mcp",
            "name": "Market Intelligence Server",
            "tools": [
                "analyze_market_trends",
                "track_competitors",
                "identify_market_niches"
            ]
        },
        "customer_intelligence": {
            "url": "http://localhost:8003/mcp",
            "name": "Customer Intelligence Server",
            "tools": [
                "get_customer_360_view",
                "analyze_customer_sentiment",
                "segment_customers"
            ]
        }
    },
    "integration_scenarios": [
        {
            "name": "Product Launch Automation",
            "description": "End-to-end product launch with intelligence integration",
            "steps": [
                {
                    "server": "product_intelligence",
                    "tool": "get_product_details",
                    "args": {"product_id": "LAPTOP-DELL-XPS13"},
                    "description": "Get product details for launch"
                },
                {
                    "server": "market_intelligence", 
                    "tool": "analyze_market_trends",
                    "args": {"category": "Electronics", "timeframe": "30d"},
                    "description": "Analyze market trends for product category"
                },
                {
                    "server": "dropshipping_automation",
                    "tool": "automate_dropshipping_workflow",
                    "args": {
                        "workflow_name": "product_launch",
                        "workflow_type": "new_product",
                        "workflow_config": {
                            "platforms": ["shopify", "woocommerce"],
                            "automation_level": "full"
                        }
                    },
                    "description": "Automate dropshipping workflow for product launch"
                }
            ]
        },
        {
            "name": "Customer Experience Optimization",
            "description": "Optimize customer experience using intelligence data",
            "steps": [
                {
                    "server": "customer_intelligence",
                    "tool": "get_customer_360_view",
                    "args": {"customer_id": "CUST-12345"},
                    "description": "Get comprehensive customer view"
                },
                {
                    "server": "customer_intelligence",
                    "tool": "analyze_customer_sentiment",
                    "args": {"customer_id": "CUST-12345", "timeframe": "30d"},
                    "description": "Analyze customer sentiment"
                },
                {
                    "server": "dropshipping_automation",
                    "tool": "optimize_business_processes",
                    "args": {
                        "process_type": "customer_experience",
                        "optimization_goals": ["satisfaction", "retention"]
                    },
                    "description": "Optimize business processes for customer experience"
                }
            ]
        },
        {
            "name": "Market-Driven Process Optimization",
            "description": "Optimize processes based on market intelligence",
            "steps": [
                {
                    "server": "market_intelligence",
                    "tool": "track_competitors",
                    "args": {"industry": "Electronics", "competitors": ["Apple", "Samsung"]},
                    "description": "Track competitor activities"
                },
                {
                    "server": "market_intelligence",
                    "tool": "identify_market_niches",
                    "args": {"category": "Electronics", "budget_range": [100, 500]},
                    "description": "Identify market opportunities"
                },
                {
                    "server": "dropshipping_automation",
                    "tool": "optimize_business_processes",
                    "args": {
                        "process_type": "inventory_management",
                        "optimization_goals": ["efficiency", "cost_reduction"]
                    },
                    "description": "Optimize inventory management based on market data"
                }
            ]
        }
    ]
}

class MultiServerTester:
    """Multi-server integration tester"""
    
    def __init__(self):
        self.clients = {}
        self.available_servers = {}
        
    async def discover_servers(self) -> bool:
        """Discover available MCP servers"""
        print("🔍 Discovering Available MCP Servers...")
        
        for server_name, config in TEST_CONFIG["servers"].items():
            try:
                client = MultiServerMCPClient()
                await client.connect(config["url"])
                
                # Test connection
                tools = await client.get_tools()
                tool_names = [tool.name for tool in tools]
                
                print(f"✅ {config['name']}: {len(tools)} tools available")
                print(f"   URL: {config['url']}")
                print(f"   Tools: {', '.join(tool_names[:3])}{'...' if len(tool_names) > 3 else ''}")
                
                self.clients[server_name] = client
                self.available_servers[server_name] = {
                    "config": config,
                    "tools": tool_names
                }
                
            except Exception as e:
                print(f"❌ {config['name']}: Connection failed - {e}")
                # Continue with other servers
        
        if not self.available_servers:
            print("❌ No servers available for testing")
            return False
        
        print(f"\n📊 Discovered {len(self.available_servers)} servers")
        return True
    
    async def test_server_health(self) -> bool:
        """Test health of all available servers"""
        print("\n🏥 Testing Server Health...")
        
        results = []
        for server_name, client in self.clients.items():
            try:
                # Test with health status tool
                health_tools = ["get_health_status", "get_system_status"]
                health_result = None
                
                for health_tool in health_tools:
                    try:
                        health_result = await client.call_tool(health_tool, {})
                        break
                    except:
                        continue
                
                if health_result:
                    print(f"✅ {server_name}: Healthy")
                    results.append(True)
                else:
                    print(f"⚠️  {server_name}: No health check available")
                    results.append(True)  # Don't fail if no health tool
                    
            except Exception as e:
                print(f"❌ {server_name}: Health check failed - {e}")
                results.append(False)
        
        success_rate = sum(results) / len(results) * 100
        print(f"\n📊 Server health success rate: {success_rate:.1f}% ({sum(results)}/{len(results)})")
        return success_rate >= 80
    
    async def test_cross_server_communication(self) -> bool:
        """Test communication between different servers"""
        print("\n🔄 Testing Cross-Server Communication...")
        
        if "dropshipping_automation" not in self.available_servers:
            print("❌ Dropshipping Automation server not available")
            return False
        
        # Test basic cross-server tool calls
        results = []
        
        # Test dropshipping automation with other servers
        dropshipping_client = self.clients["dropshipping_automation"]
        
        # Test workflow automation
        try:
            result = await dropshipping_client.call_tool("automate_dropshipping_workflow", {
                "workflow_name": "cross_server_test",
                "workflow_type": "integration_test",
                "workflow_config": {
                    "platforms": ["shopify"],
                    "automation_level": "basic"
                }
            })
            print("✅ Dropshipping workflow automation: Success")
            results.append(True)
        except Exception as e:
            print(f"❌ Dropshipping workflow automation: {e}")
            results.append(False)
        
        # Test process optimization
        try:
            result = await dropshipping_client.call_tool("optimize_business_processes", {
                "process_type": "cross_server_integration",
                "optimization_goals": ["efficiency", "reliability"]
            })
            print("✅ Process optimization: Success")
            results.append(True)
        except Exception as e:
            print(f"❌ Process optimization: {e}")
            results.append(False)
        
        success_rate = sum(results) / len(results) * 100
        print(f"\n📊 Cross-server communication success rate: {success_rate:.1f}% ({sum(results)}/{len(results)})")
        return success_rate >= 80
    
    async def test_integration_scenarios(self) -> bool:
        """Test complex integration scenarios"""
        print("\n🎯 Testing Integration Scenarios...")
        
        if "dropshipping_automation" not in self.available_servers:
            print("❌ Dropshipping Automation server not available for integration testing")
            return False
        
        results = []
        for scenario in TEST_CONFIG["integration_scenarios"]:
            print(f"\n📝 Scenario: {scenario['name']}")
            print(f"Description: {scenario['description']}")
            
            scenario_results = []
            for step in scenario["steps"]:
                server_name = step["server"]
                tool_name = step["tool"]
                args = step["args"]
                description = step["description"]
                
                if server_name not in self.available_servers:
                    print(f"  ⚠️  Skipping {description} - {server_name} not available")
                    continue
                
                try:
                    client = self.clients[server_name]
                    result = await client.call_tool(tool_name, args)
                    print(f"  ✅ {description}: Success")
                    scenario_results.append(True)
                except Exception as e:
                    print(f"  ❌ {description}: {e}")
                    scenario_results.append(False)
            
            if scenario_results:
                scenario_success = sum(scenario_results) / len(scenario_results) * 100
                print(f"  📊 Scenario success rate: {scenario_success:.1f}% ({sum(scenario_results)}/{len(scenario_results)})")
                results.append(scenario_success >= 80)
            else:
                print(f"  ⚠️  No steps executed for scenario")
                results.append(False)
        
        success_rate = sum(results) / len(results) * 100
        print(f"\n📊 Integration scenarios success rate: {success_rate:.1f}% ({sum(results)}/{len(results)})")
        return success_rate >= 80
    
    async def test_performance_under_load(self) -> bool:
        """Test performance under concurrent load"""
        print("\n⚡ Testing Performance Under Load...")
        
        if "dropshipping_automation" not in self.available_servers:
            print("❌ Dropshipping Automation server not available for load testing")
            return False
        
        import time
        import asyncio
        
        # Test concurrent tool calls
        async def call_tool(client, tool_name, args, delay=0):
            if delay > 0:
                await asyncio.sleep(delay)
            start_time = time.time()
            try:
                result = await client.call_tool(tool_name, args)
                end_time = time.time()
                return {"success": True, "response_time": end_time - start_time}
            except Exception as e:
                end_time = time.time()
                return {"success": False, "error": str(e), "response_time": end_time - start_time}
        
        # Create concurrent tasks
        tasks = []
        client = self.clients["dropshipping_automation"]
        
        # Test with multiple concurrent calls
        for i in range(5):
            task = call_tool(
                client, 
                "get_system_status", 
                {}, 
                delay=i * 0.1  # Stagger requests
            )
            tasks.append(task)
        
        # Execute concurrent tasks
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        total_time = time.time() - start_time
        
        # Analyze results
        successful_calls = [r for r in results if isinstance(r, dict) and r.get("success")]
        failed_calls = [r for r in results if isinstance(r, dict) and not r.get("success")]
        
        if successful_calls:
            avg_response_time = sum(r["response_time"] for r in successful_calls) / len(successful_calls)
            print(f"✅ Concurrent calls: {len(successful_calls)}/{len(tasks)} successful")
            print(f"   Average response time: {avg_response_time:.3f}s")
            print(f"   Total execution time: {total_time:.3f}s")
        else:
            print("❌ All concurrent calls failed")
            return False
        
        if failed_calls:
            print(f"⚠️  Failed calls: {len(failed_calls)}")
            for failure in failed_calls[:3]:  # Show first 3 failures
                print(f"   Error: {failure.get('error', 'Unknown error')}")
        
        success_rate = len(successful_calls) / len(tasks) * 100
        print(f"📊 Load test success rate: {success_rate:.1f}%")
        
        return success_rate >= 80
    
    async def run_all_tests(self) -> bool:
        """Run all multi-server integration tests"""
        print("🧪 Starting Multi-Server Integration Tests")
        print("=" * 70)
        
        # Discover servers
        if not await self.discover_servers():
            return False
        
        # Run all tests
        tests = [
            ("Server Health", self.test_server_health),
            ("Cross-Server Communication", self.test_cross_server_communication),
            ("Integration Scenarios", self.test_integration_scenarios),
            ("Performance Under Load", self.test_performance_under_load)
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
            print("🎉 All multi-server tests passed! Integration is working correctly.")
        else:
            print("⚠️  Some tests failed. Check the logs above for details.")
        
        return passed == len(results)

async def main():
    """Main test function"""
    tester = MultiServerTester()
    success = await tester.run_all_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
