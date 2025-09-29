"""
Integration tests for Operational Support MCP Inspector
Tests the MCP server with MCP Inspector tool.
"""

import asyncio
import json
import pytest
import requests
import sys
import time
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))


class TestOperationalSupportMCPInspector:
    """Test cases for Operational Support MCP Inspector integration."""
    
    @pytest.fixture
    def server_url(self):
        """Get the MCP server URL."""
        return "http://localhost:8000/mcp"
    
    @pytest.fixture
    def health_url(self):
        """Get the health check URL."""
        return "http://localhost:8000/health"
    
    def test_server_health(self, health_url):
        """Test that the server is running and healthy."""
        try:
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
            data = response.json()
            assert data.get("status") == "healthy"
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_mcp_endpoint_available(self, server_url):
        """Test that the MCP endpoint is available."""
        try:
            response = requests.get(server_url, timeout=5)
            # MCP endpoint might return different status codes
            assert response.status_code in [200, 405]  # 405 is Method Not Allowed for GET
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_mcp_tools_list(self, server_url):
        """Test that MCP tools are available."""
        try:
            # Test with POST request to get tools
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list",
                "params": {}
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                tools = data["result"].get("tools", [])
                assert len(tools) > 0
                
                # Check for expected tools
                tool_names = [tool.get("name") for tool in tools]
                expected_tools = [
                    "get_inventory_status",
                    "optimize_logistics",
                    "manage_suppliers",
                    "process_orders",
                    "monitor_quality",
                    "get_metrics_summary",
                    "get_health_status",
                    "get_system_status"
                ]
                
                for expected_tool in expected_tools:
                    assert expected_tool in tool_names, f"Tool {expected_tool} not found"
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_inventory_status_tool(self, server_url):
        """Test the get_inventory_status tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_inventory_status",
                    "arguments": {
                        "include_alerts": True
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_logistics_optimization_tool(self, server_url):
        """Test the optimize_logistics tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "optimize_logistics",
                    "arguments": {
                        "origin_country": "US",
                        "destination_country": "CA",
                        "weight_kg": 5.0,
                        "volume_cubic_meters": 0.1,
                        "priority": "standard"
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_supplier_management_tool(self, server_url):
        """Test the manage_suppliers tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "manage_suppliers",
                    "arguments": {
                        "include_performance": True
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_order_processing_tool(self, server_url):
        """Test the process_orders tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "process_orders",
                    "arguments": {
                        "include_metrics": True
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_quality_monitoring_tool(self, server_url):
        """Test the monitor_quality tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "monitor_quality",
                    "arguments": {
                        "include_analytics": True
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_metrics_summary_tool(self, server_url):
        """Test the get_metrics_summary tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_metrics_summary",
                    "arguments": {
                        "duration_minutes": 60
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_health_status_tool(self, server_url):
        """Test the get_health_status tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_health_status",
                    "arguments": {}
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_system_status_tool(self, server_url):
        """Test the get_system_status tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_system_status",
                    "arguments": {}
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_invalid_tool_call(self, server_url):
        """Test calling a non-existent tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "non_existent_tool",
                    "arguments": {}
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                # Should contain an error
                assert "error" in data
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_invalid_arguments(self, server_url):
        """Test calling a tool with invalid arguments."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_inventory_status",
                    "arguments": {
                        "invalid_param": "invalid_value"
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                # Should still work with extra parameters (ignored)
                assert "result" in data or "error" in data
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")


def run_manual_mcp_inspector_tests():
    """Run manual MCP Inspector tests for demonstration."""
    print("🧪 Running Operational Support MCP Inspector Tests")
    print("=" * 60)
    
    server_url = "http://localhost:8000/mcp"
    health_url = "http://localhost:8000/health"
    
    # Test server health
    print("1. Testing server health...")
    try:
        response = requests.get(health_url, timeout=5)
        if response.status_code == 200:
            print("✅ Server is healthy")
        else:
            print(f"⚠️  Server returned status {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Server not running - please start the Operational Support MCP Server")
        return
    except Exception as e:
        print(f"❌ Error checking server health: {e}")
        return
    
    # Test MCP endpoint
    print("\n2. Testing MCP endpoint...")
    try:
        response = requests.get(server_url, timeout=5)
        print(f"✅ MCP endpoint accessible (status: {response.status_code})")
    except Exception as e:
        print(f"❌ Error accessing MCP endpoint: {e}")
        return
    
    # Test tools list
    print("\n3. Testing tools list...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
            "params": {}
        }
        
        response = requests.post(
            server_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if "result" in data:
                tools = data["result"].get("tools", [])
                print(f"✅ Found {len(tools)} tools")
                for tool in tools[:5]:  # Show first 5 tools
                    print(f"   - {tool.get('name', 'Unknown')}")
                if len(tools) > 5:
                    print(f"   ... and {len(tools) - 5} more")
            else:
                print("⚠️  No tools found in response")
        else:
            print(f"❌ Tools list request failed (status: {response.status_code})")
    except Exception as e:
        print(f"❌ Error getting tools list: {e}")
    
    # Test a specific tool
    print("\n4. Testing get_inventory_status tool...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "get_inventory_status",
                "arguments": {
                    "include_alerts": True
                }
            }
        }
        
        response = requests.post(
            server_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if "result" in data:
                print("✅ Tool call successful")
                result = data["result"]
                if "content" in result:
                    content = result["content"]
                    if isinstance(content, list) and len(content) > 0:
                        print(f"   Response preview: {str(content[0])[:100]}...")
            else:
                print("⚠️  Tool call returned no result")
        else:
            print(f"❌ Tool call failed (status: {response.status_code})")
    except Exception as e:
        print(f"❌ Error calling tool: {e}")
    
    print("\n🎉 MCP Inspector tests completed!")
    print("\nTo test with MCP Inspector:")
    print("1. Run: npx @modelcontextprotocol/inspector")
    print("2. Select 'Streamable HTTP' transport")
    print("3. Enter URL: http://localhost:8000/mcp")
    print("4. Click Connect and test individual tools")


if __name__ == "__main__":
    run_manual_mcp_inspector_tests()
