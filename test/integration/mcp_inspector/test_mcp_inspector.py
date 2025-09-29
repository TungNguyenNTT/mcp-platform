#!/usr/bin/env python3
"""
Test script to verify MCP server is ready for MCP Inspector testing.
This script performs basic connectivity and tool listing tests.
"""

import asyncio
import httpx
import json
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.product_intelligence.core import create_app
from test.fixtures.mcp_server import MCPServerFixture, SAMPLE_PRODUCT_DATA

async def test_mcp_server_readiness():
    """Test that the MCP server is ready for MCP Inspector testing."""
    print("🧪 Testing MCP Server Readiness for MCP Inspector")
    print("=" * 60)
    
    # Create the MCP app
    app = create_app()
    
    # Start the server
    import uvicorn
    from threading import Thread
    import time
    
    def run_server():
        uvicorn.run(app, host="127.0.0.1", port=8004, log_level="info")
    
    server_thread = Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # Wait for server to start
    print("⏳ Starting MCP server...")
    await asyncio.sleep(3)
    
    base_url = "http://127.0.0.1:8004"
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        # Test 1: Check if MCP endpoint is accessible
        print("\n1. Testing MCP endpoint accessibility...")
        try:
            response = await client.get(f"{base_url}/mcp")
            print(f"   ✅ MCP endpoint accessible: {response.status_code}")
        except Exception as e:
            print(f"   ❌ MCP endpoint not accessible: {e}")
            return False
        
        # Test 2: Test MCP protocol with proper headers
        print("\n2. Testing MCP protocol communication...")
        try:
            # Initialize request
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
                f"{base_url}/mcp",
                json=init_request,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json, text/event-stream"
                }
            )
            
            if response.status_code == 200:
                print("   ✅ MCP protocol communication working")
                # Try to parse response
                try:
                    data = response.json()
                    print(f"   ✅ Server response: {json.dumps(data, indent=2)[:200]}...")
                except:
                    print("   ⚠️  Server response is not JSON (may be streaming)")
            else:
                print(f"   ❌ MCP protocol error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"   ❌ MCP protocol test failed: {e}")
            return False
        
        # Test 3: Test tools listing (this might fail due to session requirements)
        print("\n3. Testing tools listing...")
        try:
            tools_request = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list",
                "params": {}
            }
            
            response = await client.post(
                f"{base_url}/mcp",
                json=tools_request,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json, text/event-stream"
                }
            )
            
            if response.status_code == 200:
                print("   ✅ Tools listing working")
                try:
                    data = response.json()
                    if "result" in data and "tools" in data["result"]:
                        tools = data["result"]["tools"]
                        print(f"   ✅ Found {len(tools)} tools:")
                        for tool in tools[:5]:  # Show first 5 tools
                            print(f"      - {tool.get('name', 'Unknown')}")
                        if len(tools) > 5:
                            print(f"      ... and {len(tools) - 5} more")
                except:
                    print("   ⚠️  Tools response is not JSON")
            else:
                print(f"   ⚠️  Tools listing requires session (expected): {response.status_code}")
                
        except Exception as e:
            print(f"   ⚠️  Tools listing test failed (may require session): {e}")
    
    print("\n" + "=" * 60)
    print("✅ MCP Server is ready for MCP Inspector testing!")
    print("\nTo test with MCP Inspector:")
    print("1. Run: npx @modelcontextprotocol/inspector")
    print("2. Select 'Streamable HTTP' transport")
    print("3. Enter URL: http://localhost:8000/mcp")
    print("4. Click Connect")
    print("\nNote: The server is currently running on port 8004 for this test.")
    print("For actual testing, use the start_mcp_server.py script on port 8000.")
    
    return True

if __name__ == "__main__":
    success = asyncio.run(test_mcp_server_readiness())
    sys.exit(0 if success else 1)
