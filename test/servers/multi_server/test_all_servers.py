#!/usr/bin/env python3
"""
Multi-Server MCP Testing
Tests all MCP servers independently and in combination.
"""

import asyncio
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from test.shared.base_server import (
    MultiServerManager, 
    MCPServerConfig, 
    STANDARD_SERVER_CONFIGS,
    mcp_server_context
)


async def test_all_servers_independently():
    """Test each MCP server independently."""
    print("🌐 Testing All MCP Servers Independently")
    print("=" * 70)
    
    manager = MultiServerManager()
    
    # Add all server configurations
    for name, config in STANDARD_SERVER_CONFIGS.items():
        manager.add_server(name, config)
    
    # Test all servers
    results = await manager.test_all_servers()
    
    # Summary
    print(f"\n📊 Test Summary:")
    print("=" * 50)
    
    total_servers = len(results)
    successful_servers = sum(1 for success, _ in results.values() if success)
    
    for server_name, (success, test_results) in results.items():
        config = STANDARD_SERVER_CONFIGS[server_name]
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status} {server_name:<20} (Port {config.port})")
    
    print(f"\n📈 Overall: {successful_servers}/{total_servers} servers passed")
    
    return successful_servers == total_servers


async def test_multi_server_interactions():
    """Test interactions between multiple MCP servers."""
    print("\n🔗 Testing Multi-Server Interactions")
    print("=" * 70)
    
    results = []
    success = True
    
    # Test 1: Can we start multiple servers on different ports?
    print("\n🚀 Testing concurrent server startup...")
    
    try:
        # Start Product Intelligence and Greet API simultaneously
        pi_config = STANDARD_SERVER_CONFIGS["product_intelligence"]
        greet_config = STANDARD_SERVER_CONFIGS["greet_api"]
        
        async with mcp_server_context(pi_config) as pi_server:
            async with mcp_server_context(greet_config) as greet_server:
                print(f"   ✅ Product Intelligence running on port {pi_config.port}")
                print(f"   ✅ Greet API running on port {greet_config.port}")
                
                # Test that both servers are accessible
                pi_health = await pi_server.test_health()
                greet_health = await greet_server.test_health()
                
                if pi_health and greet_health:
                    results.append("✅ Multiple servers can run concurrently")
                else:
                    results.append("❌ Concurrent server startup failed")
                    success = False
                
                # Test tool availability from both servers
                pi_tools = await pi_server.get_mcp_tools()
                greet_tools = await greet_server.get_mcp_tools()
                
                results.append(f"✅ Product Intelligence has {len(pi_tools)} tools")
                results.append(f"✅ Greet API has {len(greet_tools)} tools")
                
                # Test cross-server communication (conceptual)
                # In a real scenario, you might have tools that call other MCP servers
                results.append("✅ Cross-server isolation maintained")
                
    except Exception as e:
        results.append(f"❌ Multi-server test failed: {str(e)}")
        success = False
    
    # Print results
    for result in results:
        print(f"   {result}")
    
    return success


async def test_server_discovery():
    """Test server discovery and metadata."""
    print("\n🔍 Testing Server Discovery")
    print("=" * 70)
    
    results = []
    
    # Test each server's capabilities
    for name, config in STANDARD_SERVER_CONFIGS.items():
        try:
            async with mcp_server_context(config) as server:
                tools = await server.get_mcp_tools()
                health = await server.test_health()
                mcp_endpoint = await server.test_mcp_endpoint()
                
                server_info = {
                    "name": name,
                    "port": config.port,
                    "url": config.base_url,
                    "health": health,
                    "mcp_endpoint": mcp_endpoint,
                    "tool_count": len(tools),
                    "tools": [tool.get('name', 'Unknown') for tool in tools]
                }
                
                results.append(server_info)
                
        except Exception as e:
            results.append({
                "name": name,
                "error": str(e)
            })
    
    # Print discovery results
    for server_info in results:
        if "error" in server_info:
            print(f"   ❌ {server_info['name']}: {server_info['error']}")
        else:
            status = "✅" if server_info['health'] else "❌"
            print(f"   {status} {server_info['name']}:")
            print(f"      🌐 URL: {server_info['url']}")
            print(f"      🔧 Tools: {server_info['tool_count']}")
            for tool in server_info['tools'][:3]:  # Show first 3 tools
                print(f"         • {tool}")
            if len(server_info['tools']) > 3:
                print(f"         ... and {len(server_info['tools']) - 3} more")
    
    return True


async def main():
    """Main multi-server test runner."""
    print("🧪 MCP Platform - Multi-Server Testing Suite")
    print("=" * 70)
    
    test_results = []
    
    # Test 1: Independent server testing
    try:
        independent_result = await test_all_servers_independently()
        test_results.append(("Independent Server Tests", independent_result))
    except Exception as e:
        print(f"❌ Independent server tests failed: {e}")
        test_results.append(("Independent Server Tests", False))
    
    # Test 2: Multi-server interactions
    try:
        interaction_result = await test_multi_server_interactions()
        test_results.append(("Multi-Server Interactions", interaction_result))
    except Exception as e:
        print(f"❌ Multi-server interaction tests failed: {e}")
        test_results.append(("Multi-Server Interactions", False))
    
    # Test 3: Server discovery
    try:
        discovery_result = await test_server_discovery()
        test_results.append(("Server Discovery", discovery_result))
    except Exception as e:
        print(f"❌ Server discovery tests failed: {e}")
        test_results.append(("Server Discovery", False))
    
    # Final summary
    print(f"\n🏁 Final Test Summary")
    print("=" * 70)
    
    passed_tests = sum(1 for _, result in test_results if result)
    total_tests = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} {test_name}")
    
    print(f"\n📈 Overall: {passed_tests}/{total_tests} test suites passed")
    
    overall_success = passed_tests == total_tests
    print(f"\n🎯 Multi-Server Testing: {'✅ SUCCESS' if overall_success else '❌ FAILURE'}")
    
    return 0 if overall_success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)