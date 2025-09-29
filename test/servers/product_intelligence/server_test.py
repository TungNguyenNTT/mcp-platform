#!/usr/bin/env python3
"""
Product Intelligence MCP Server Specific Tests
Comprehensive testing for the Product Intelligence server.
"""

import asyncio
import sys
from pathlib import Path
from typing import Tuple, List

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from test.shared.base_server import BaseMCPServerTest, MCPServerConfig, mcp_server_context


class ProductIntelligenceServerTest(BaseMCPServerTest):
    """Specific tests for Product Intelligence MCP Server."""
    
    async def run_server_specific_tests(self) -> Tuple[bool, List[str]]:
        """Run Product Intelligence specific tests."""
        results = []
        success = True
        
        # Test Product Intelligence specific tools
        expected_tools = [
            "get_product_details",
            "analyze_product_performance", 
            "find_product_opportunities",
            "compare_products",
            "predict_product_success",
            "query_product_database",
            "update_product_metrics",
            "sync_product_data"
        ]
        
        tools = await self.get_mcp_tools()
        tool_names = [tool.get('name') for tool in tools]
        
        for expected_tool in expected_tools:
            if expected_tool in tool_names:
                results.append(f"✅ Tool '{expected_tool}' available")
                
                # Test tool call with minimal args
                try:
                    if expected_tool == "get_product_details":
                        response = await self.call_mcp_tool(expected_tool, {"product_id": "TEST-PRODUCT"})
                        if "error" not in response:
                            results.append(f"   ✅ Tool '{expected_tool}' callable")
                        else:
                            results.append(f"   ⚠️  Tool '{expected_tool}' returned error: {response.get('error')}")
                    elif expected_tool == "get_system_status":
                        response = await self.call_mcp_tool(expected_tool, {})
                        if "error" not in response:
                            results.append(f"   ✅ Tool '{expected_tool}' callable")
                        else:
                            results.append(f"   ⚠️  Tool '{expected_tool}' returned error")
                            
                except Exception as e:
                    results.append(f"   ❌ Tool '{expected_tool}' call failed: {str(e)}")
                    
            else:
                results.append(f"❌ Tool '{expected_tool}' missing")
                success = False
        
        # Test business logic functionality
        try:
            # Test product details retrieval
            response = await self.call_mcp_tool("get_product_details", {"product_id": "LAPTOP-DELL-XPS13"})
            if "result" in response:
                results.append("✅ Product details retrieval working")
            else:
                results.append("⚠️  Product details retrieval returned no result")
            
            # Test performance analysis
            response = await self.call_mcp_tool("analyze_product_performance", {
                "product_id": "SMARTPHONE-IPHONE15",
                "time_period": "30d"
            })
            if "result" in response:
                results.append("✅ Performance analysis working")
            else:
                results.append("⚠️  Performance analysis returned no result")
                
        except Exception as e:
            results.append(f"❌ Business logic test failed: {str(e)}")
            success = False
        
        return success, results


async def test_product_intelligence_server():
    """Test the Product Intelligence MCP server independently."""
    print("🧠 Testing Product Intelligence MCP Server")
    print("=" * 60)
    
    config = MCPServerConfig(
        server_name="product_intelligence",
        port=8000,
        base_module="bases.mcp.product_intelligence.core"
    )
    
    try:
        async with mcp_server_context(config) as server:
            print(f"✅ Server started at {config.base_url}")
            
            # Create specific test instance
            pi_test = ProductIntelligenceServerTest(config)
            pi_test.app = server.app
            pi_test._tools_cache = server._tools_cache
            
            # Run basic tests
            print("\n📋 Running basic server tests...")
            basic_success, basic_results = await pi_test.run_basic_tests()
            
            for result in basic_results:
                print(f"   {result}")
            
            # Run server-specific tests
            print("\n🎯 Running Product Intelligence specific tests...")
            specific_success, specific_results = await pi_test.run_server_specific_tests()
            
            for result in specific_results:
                print(f"   {result}")
            
            # Overall result
            overall_success = basic_success and specific_success
            print(f"\n📊 Overall Result: {'✅ SUCCESS' if overall_success else '❌ FAILURE'}")
            
            return overall_success
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False


async def main():
    """Main test runner."""
    try:
        success = await test_product_intelligence_server()
        return 0 if success else 1
    except Exception as e:
        print(f"❌ Test execution failed: {str(e)}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)