#!/usr/bin/env python3
"""
Greet API MCP Server Specific Tests
Comprehensive testing for the Greet API server.
"""

import asyncio
import sys
from pathlib import Path
from typing import Tuple, List

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from test.shared.base_server import BaseMCPServerTest, MCPServerConfig, mcp_server_context


class GreetApiServerTest(BaseMCPServerTest):
    """Specific tests for Greet API MCP Server."""
    
    async def run_server_specific_tests(self) -> Tuple[bool, List[str]]:
        """Run Greet API specific tests."""
        results = []
        success = True
        
        # Get available tools
        tools = await self.get_mcp_tools()
        tool_names = [tool.get('name') for tool in tools]
        
        results.append(f"📋 Available tools: {tool_names}")
        
        # Test greeting functionality
        if tool_names:
            # Test first available tool (likely a greeting tool)
            first_tool = tool_names[0]
            try:
                response = await self.call_mcp_tool(first_tool, {"name": "Test User"})
                if "result" in response:
                    results.append(f"✅ Tool '{first_tool}' working")
                else:
                    results.append(f"⚠️  Tool '{first_tool}' returned no result")
            except Exception as e:
                results.append(f"❌ Tool '{first_tool}' failed: {str(e)}")
                success = False
        else:
            results.append("⚠️  No tools found for testing")
        
        return success, results


async def test_greet_api_server():
    """Test the Greet API MCP server independently."""
    print("👋 Testing Greet API MCP Server")
    print("=" * 60)
    
    config = MCPServerConfig(
        server_name="greet_api",
        port=8001,
        base_module="bases.mcp.greet_api.core"
    )
    
    try:
        async with mcp_server_context(config) as server:
            print(f"✅ Server started at {config.base_url}")
            
            # Create specific test instance
            greet_test = GreetApiServerTest(config)
            greet_test.app = server.app
            greet_test._tools_cache = server._tools_cache
            
            # Run basic tests
            print("\n📋 Running basic server tests...")
            basic_success, basic_results = await greet_test.run_basic_tests()
            
            for result in basic_results:
                print(f"   {result}")
            
            # Run server-specific tests
            print("\n🎯 Running Greet API specific tests...")
            specific_success, specific_results = await greet_test.run_server_specific_tests()
            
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
        success = await test_greet_api_server()
        return 0 if success else 1
    except Exception as e:
        print(f"❌ Test execution failed: {str(e)}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)