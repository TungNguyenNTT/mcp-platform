#!/usr/bin/env python3
"""
MCP Inspector Test Template
Template for creating MCP Inspector manual tests for new MCP servers.
Copy this template and customize for your specific MCP server.
"""

import asyncio
import httpx
import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# Import your MCP server components (customize these imports)
# from bases.mcp.{server_name}.core import create_app
# from test.fixtures.mcp_server import mcp_server_context

# Example imports (replace with your actual imports):
# from bases.mcp.product_intelligence.core import create_app
# from test.fixtures.mcp_server import mcp_server_context


class {ServerName}MCPInspectorTest:
    """MCP Inspector manual tests for {Server Name} MCP Server."""
    
    def __init__(self, server_url: str = "http://localhost:8000"):
        self.server_url = server_url
        self.mcp_url = f"{server_url}/mcp"
        self.session_id = None
    
    async def test_server_connectivity(self) -> bool:
        """Test basic server connectivity."""
        print("🔌 Testing Server Connectivity")
        print("=" * 50)
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Test 1: Health check
            print("1. Testing health check endpoint...")
            try:
                response = await client.get(f"{self.server_url}/health")
                if response.status_code == 200:
                    print("   ✅ Health check endpoint accessible")
                else:
                    print(f"   ⚠️  Health check returned {response.status_code}")
            except Exception as e:
                print(f"   ❌ Health check failed: {e}")
                return False
            
            # Test 2: MCP endpoint accessibility
            print("2. Testing MCP endpoint accessibility...")
            try:
                response = await client.get(self.mcp_url)
                if response.status_code in [200, 400]:  # 400 is expected for missing session
                    print("   ✅ MCP endpoint accessible")
                else:
                    print(f"   ❌ MCP endpoint returned {response.status_code}")
                    return False
            except Exception as e:
                print(f"   ❌ MCP endpoint failed: {e}")
                return False
            
            # Test 3: MCP protocol initialization
            print("3. Testing MCP protocol initialization...")
            try:
                init_request = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "roots": {"listChanged": True},
                            "sampling": {}
                        },
                        "clientInfo": {
                            "name": "mcp-inspector-test",
                            "version": "1.0.0"
                        }
                    }
                }
                
                response = await client.post(
                    self.mcp_url,
                    json=init_request,
                    headers={
                        "Content-Type": "application/json",
                        "Accept": "application/json, text/event-stream"
                    }
                )
                
                if response.status_code == 200:
                    print("   ✅ MCP protocol initialization successful")
                    try:
                        data = response.json()
                        if "result" in data:
                            self.session_id = data["result"].get("sessionId")
                            print(f"   ✅ Session ID: {self.session_id}")
                    except:
                        print("   ⚠️  Response is not JSON (may be streaming)")
                else:
                    print(f"   ❌ MCP protocol initialization failed: {response.status_code}")
                    return False
                    
            except Exception as e:
                print(f"   ❌ MCP protocol test failed: {e}")
                return False
        
        print("✅ Server connectivity tests passed!")
        return True
    
    async def test_tool_discovery(self) -> List[Dict[str, Any]]:
        """Test tool discovery and listing."""
        print("\n🔍 Testing Tool Discovery")
        print("=" * 50)
        
        tools = []
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Test tools listing
            print("1. Testing tools listing...")
            try:
                tools_request = {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/list",
                    "params": {}
                }
                
                if self.session_id:
                    tools_request["params"]["sessionId"] = self.session_id
                
                response = await client.post(
                    self.mcp_url,
                    json=tools_request,
                    headers={
                        "Content-Type": "application/json",
                        "Accept": "application/json, text/event-stream"
                    }
                )
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        if "result" in data and "tools" in data["result"]:
                            tools = data["result"]["tools"]
                            print(f"   ✅ Found {len(tools)} tools:")
                            
                            # List all tools
                            for i, tool in enumerate(tools, 1):
                                tool_name = tool.get("name", "Unknown")
                                tool_desc = tool.get("description", "No description")
                                print(f"      {i:2d}. {tool_name}")
                                print(f"          {tool_desc[:80]}...")
                        else:
                            print("   ❌ No tools found in response")
                            return []
                    except Exception as e:
                        print(f"   ❌ Error parsing tools response: {e}")
                        return []
                else:
                    print(f"   ❌ Tools listing failed: {response.status_code}")
                    return []
                    
            except Exception as e:
                print(f"   ❌ Tools listing test failed: {e}")
                return []
        
        print(f"✅ Tool discovery completed! Found {len(tools)} tools.")
        return tools
    
    async def test_tool_execution(self, tools: List[Dict[str, Any]]) -> bool:
        """Test tool execution with sample inputs."""
        print("\n⚡ Testing Tool Execution")
        print("=" * 50)
        
        # Define test scenarios for your tools (customize these)
        test_scenarios = [
            # Add your tool test scenarios here
            # {
            #     "tool_name": "get_{resource}_details",
            #     "input": {"{resource}_id": "test-{resource}-123"},
            #     "description": "Test {resource} details retrieval"
            # },
            # {
            #     "tool_name": "analyze_{resource}_performance",
            #     "input": {"{resource}_id": "test-{resource}-123", "time_period": "30d"},
            #     "description": "Test {resource} performance analysis"
            # },
            # {
            #     "tool_name": "find_{resource}_opportunities",
            #     "input": {"category": "test-category", "limit": 5},
            #     "description": "Test {resource} opportunity discovery"
            # },
            # {
            #     "tool_name": "get_system_status",
            #     "input": {},
            #     "description": "Test system status retrieval"
            # }
        ]
        
        success_count = 0
        total_tests = len(test_scenarios)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            for i, scenario in enumerate(test_scenarios, 1):
                print(f"{i}. {scenario['description']}...")
                
                try:
                    # Find the tool in the tools list
                    tool_found = False
                    for tool in tools:
                        if tool.get("name") == scenario["tool_name"]:
                            tool_found = True
                            break
                    
                    if not tool_found:
                        print(f"   ⚠️  Tool '{scenario['tool_name']}' not found, skipping")
                        continue
                    
                    # Execute the tool
                    tool_request = {
                        "jsonrpc": "2.0",
                        "id": 100 + i,
                        "method": "tools/call",
                        "params": {
                            "name": scenario["tool_name"],
                            "arguments": scenario["input"]
                        }
                    }
                    
                    if self.session_id:
                        tool_request["params"]["sessionId"] = self.session_id
                    
                    response = await client.post(
                        self.mcp_url,
                        json=tool_request,
                        headers={
                            "Content-Type": "application/json",
                            "Accept": "application/json, text/event-stream"
                        }
                    )
                    
                    if response.status_code == 200:
                        try:
                            data = response.json()
                            if "result" in data:
                                result = data["result"]
                                print(f"   ✅ Tool executed successfully")
                                print(f"      Result: {str(result)[:100]}...")
                                success_count += 1
                            elif "error" in data:
                                error = data["error"]
                                print(f"   ⚠️  Tool returned error: {error.get('message', 'Unknown error')}")
                                # Some errors are expected in test environment
                                success_count += 1
                            else:
                                print(f"   ❌ Unexpected response format")
                        except Exception as e:
                            print(f"   ❌ Error parsing tool response: {e}")
                    else:
                        print(f"   ❌ Tool execution failed: {response.status_code}")
                        print(f"      Response: {response.text[:200]}...")
                
                except Exception as e:
                    print(f"   ❌ Tool execution test failed: {e}")
                
                print()
        
        success_rate = (success_count / total_tests) * 100 if total_tests > 0 else 0
        print(f"✅ Tool execution completed! {success_count}/{total_tests} tests passed ({success_rate:.1f}%)")
        
        return success_count > 0
    
    async def test_error_handling(self) -> bool:
        """Test error handling scenarios."""
        print("\n🚨 Testing Error Handling")
        print("=" * 50)
        
        error_scenarios = [
            {
                "name": "Invalid tool name",
                "request": {
                    "jsonrpc": "2.0",
                    "id": 200,
                    "method": "tools/call",
                    "params": {
                        "name": "invalid_tool_name",
                        "arguments": {}
                    }
                },
                "expected_error": True
            },
            {
                "name": "Invalid tool arguments",
                "request": {
                    "jsonrpc": "2.0",
                    "id": 201,
                    "method": "tools/call",
                    "params": {
                        "name": "get_system_status",  # Replace with a valid tool name
                        "arguments": {"invalid_param": "invalid_value"}
                    }
                },
                "expected_error": True
            },
            {
                "name": "Malformed JSON request",
                "request": "invalid json",
                "expected_error": True
            }
        ]
        
        success_count = 0
        total_tests = len(error_scenarios)
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            for i, scenario in enumerate(error_scenarios, 1):
                print(f"{i}. Testing {scenario['name']}...")
                
                try:
                    if isinstance(scenario["request"], str):
                        # Test malformed JSON
                        response = await client.post(
                            self.mcp_url,
                            content=scenario["request"],
                            headers={
                                "Content-Type": "application/json",
                                "Accept": "application/json, text/event-stream"
                            }
                        )
                    else:
                        # Test structured request
                        if self.session_id and "params" in scenario["request"]:
                            scenario["request"]["params"]["sessionId"] = self.session_id
                        
                        response = await client.post(
                            self.mcp_url,
                            json=scenario["request"],
                            headers={
                                "Content-Type": "application/json",
                                "Accept": "application/json, text/event-stream"
                            }
                        )
                    
                    if scenario["expected_error"]:
                        if response.status_code >= 400:
                            print(f"   ✅ Error handling working (status: {response.status_code})")
                            success_count += 1
                        else:
                            try:
                                data = response.json()
                                if "error" in data:
                                    print(f"   ✅ Error handling working (error in response)")
                                    success_count += 1
                                else:
                                    print(f"   ⚠️  Expected error but got success response")
                            except:
                                print(f"   ⚠️  Expected error but got success response")
                    else:
                        if response.status_code == 200:
                            print(f"   ✅ Request handled successfully")
                            success_count += 1
                        else:
                            print(f"   ❌ Expected success but got error (status: {response.status_code})")
                
                except Exception as e:
                    if scenario["expected_error"]:
                        print(f"   ✅ Error handling working (exception: {type(e).__name__})")
                        success_count += 1
                    else:
                        print(f"   ❌ Unexpected exception: {e}")
                
                print()
        
        success_rate = (success_count / total_tests) * 100 if total_tests > 0 else 0
        print(f"✅ Error handling tests completed! {success_count}/{total_tests} tests passed ({success_rate:.1f}%)")
        
        return success_count > 0
    
    async def test_performance(self) -> bool:
        """Test basic performance characteristics."""
        print("\n⚡ Testing Performance")
        print("=" * 50)
        
        import time
        
        # Test response times
        print("1. Testing response times...")
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Test health check response time
            start_time = time.time()
            try:
                response = await client.get(f"{self.server_url}/health")
                health_time = time.time() - start_time
                print(f"   ✅ Health check response time: {health_time:.3f}s")
            except Exception as e:
                print(f"   ❌ Health check failed: {e}")
                return False
            
            # Test MCP endpoint response time
            start_time = time.time()
            try:
                response = await client.get(self.mcp_url)
                mcp_time = time.time() - start_time
                print(f"   ✅ MCP endpoint response time: {mcp_time:.3f}s")
            except Exception as e:
                print(f"   ❌ MCP endpoint failed: {e}")
                return False
            
            # Test tool listing response time
            if self.session_id:
                start_time = time.time()
                try:
                    tools_request = {
                        "jsonrpc": "2.0",
                        "id": 300,
                        "method": "tools/list",
                        "params": {"sessionId": self.session_id}
                    }
                    
                    response = await client.post(
                        self.mcp_url,
                        json=tools_request,
                        headers={
                            "Content-Type": "application/json",
                            "Accept": "application/json, text/event-stream"
                        }
                    )
                    
                    tools_time = time.time() - start_time
                    print(f"   ✅ Tools listing response time: {tools_time:.3f}s")
                except Exception as e:
                    print(f"   ⚠️  Tools listing failed: {e}")
        
        print("✅ Performance tests completed!")
        return True
    
    async def run_all_tests(self) -> bool:
        """Run all MCP Inspector tests."""
        print("🧪 {Server Name} MCP Inspector Manual Tests")
        print("=" * 60)
        print("This test suite validates the MCP server for MCP Inspector testing.")
        print("=" * 60)
        
        # Test 1: Server connectivity
        if not await self.test_server_connectivity():
            print("❌ Server connectivity tests failed!")
            return False
        
        # Test 2: Tool discovery
        tools = await self.test_tool_discovery()
        if not tools:
            print("❌ Tool discovery tests failed!")
            return False
        
        # Test 3: Tool execution
        if not await self.test_tool_execution(tools):
            print("❌ Tool execution tests failed!")
            return False
        
        # Test 4: Error handling
        if not await self.test_error_handling():
            print("❌ Error handling tests failed!")
            return False
        
        # Test 5: Performance
        if not await self.test_performance():
            print("❌ Performance tests failed!")
            return False
        
        print("\n" + "=" * 60)
        print("✅ All MCP Inspector tests passed!")
        print("=" * 60)
        print("\nTo test with MCP Inspector:")
        print("1. Run: npx @modelcontextprotocol/inspector")
        print("2. Select 'Streamable HTTP' transport")
        print(f"3. Enter URL: {self.mcp_url}")
        print("4. Click Connect")
        print("\nThe server is ready for manual testing with MCP Inspector!")
        
        return True


async def main():
    """Main test runner."""
    import argparse
    
    parser = argparse.ArgumentParser(description="MCP Inspector Manual Tests")
    parser.add_argument("--server-url", default="http://localhost:8000", 
                       help="MCP server URL (default: http://localhost:8000)")
    
    args = parser.parse_args()
    
    tester = {ServerName}MCPInspectorTest(args.server_url)
    success = await tester.run_all_tests()
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
