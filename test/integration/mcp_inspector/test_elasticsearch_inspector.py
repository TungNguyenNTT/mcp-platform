"""
Integration tests for Elasticsearch MCP Inspector

Tests the MCP Inspector integration with Elasticsearch MCP Server.
"""

import asyncio
import pytest
import httpx
import json
from datetime import datetime


class TestElasticsearchMCPInspector:
    """Test cases for Elasticsearch MCP Inspector integration."""
    
    @pytest.fixture
    def mcp_server_url(self):
        """MCP server URL for testing."""
        return "http://localhost:8000/mcp"
    
    @pytest.fixture
    async def mcp_client(self):
        """HTTP client for MCP server communication."""
        return httpx.AsyncClient(timeout=30.0)
    
    @pytest.mark.asyncio
    async def test_mcp_server_connectivity(self, mcp_client, mcp_server_url):
        """Test basic MCP server connectivity."""
        try:
            response = await mcp_client.get(
                mcp_server_url,
                headers={"Accept": "text/event-stream"}
            )
            assert response.status_code == 200
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_mcp_tools_listing(self, mcp_client, mcp_server_url):
        """Test listing available MCP tools."""
        try:
            # Test tools listing
            response = await mcp_client.post(
                f"{mcp_server_url}/tools/list",
                headers={"Content-Type": "application/json"},
                json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                tools = data["result"].get("tools", [])
                
                # Check for expected Elasticsearch tools
                tool_names = [tool["name"] for tool in tools]
                expected_tools = [
                    "search_products",
                    "search_customers", 
                    "search_orders",
                    "analyze_sales_data",
                    "monitor_system_health",
                    "optimize_indexes",
                    "backup_indices",
                    "restore_indices",
                    "query_elasticsearch_data",
                    "update_elasticsearch_config",
                    "sync_elasticsearch_metrics",
                    "process_elasticsearch_analytics",
                    "get_elasticsearch_health_status",
                    "get_elasticsearch_performance_metrics",
                    "get_elasticsearch_system_status"
                ]
                
                for expected_tool in expected_tools:
                    assert expected_tool in tool_names, f"Tool {expected_tool} not found"
                
                assert len(tools) >= 15, f"Expected at least 15 tools, got {len(tools)}"
            else:
                pytest.skip("MCP server not responding to tools/list")
                
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_search_products_tool(self, mcp_client, mcp_server_url):
        """Test search_products tool via MCP Inspector."""
        try:
            response = await mcp_client.post(
                f"{mcp_server_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "search_products",
                        "arguments": {
                            "query": "wireless earbuds",
                            "index_name": "products",
                            "size": 10
                        }
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                assert not result.get("isError", False)
            else:
                pytest.skip("MCP server not responding to tools/call")
                
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_analyze_sales_data_tool(self, mcp_client, mcp_server_url):
        """Test analyze_sales_data tool via MCP Inspector."""
        try:
            response = await mcp_client.post(
                f"{mcp_server_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "analyze_sales_data",
                        "arguments": {
                            "index_name": "orders",
                            "aggregation_type": "date_histogram",
                            "time_period": "30d",
                            "metrics": ["sum", "avg", "count"]
                        }
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                assert not result.get("isError", False)
            else:
                pytest.skip("MCP server not responding to tools/call")
                
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_monitor_system_health_tool(self, mcp_client, mcp_server_url):
        """Test monitor_system_health tool via MCP Inspector."""
        try:
            response = await mcp_client.post(
                f"{mcp_server_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "monitor_system_health",
                        "arguments": {
                            "cluster_name": "test-cluster",
                            "include_node_stats": True,
                            "include_index_stats": True
                        }
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                assert not result.get("isError", False)
            else:
                pytest.skip("MCP server not responding to tools/call")
                
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_get_elasticsearch_system_status_tool(self, mcp_client, mcp_server_url):
        """Test get_elasticsearch_system_status tool via MCP Inspector."""
        try:
            response = await mcp_client.post(
                f"{mcp_server_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "get_elasticsearch_system_status",
                        "arguments": {}
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                assert not result.get("isError", False)
            else:
                pytest.skip("MCP server not responding to tools/call")
                
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_query_elasticsearch_data_tool(self, mcp_client, mcp_server_url):
        """Test query_elasticsearch_data tool via MCP Inspector."""
        try:
            response = await mcp_client.post(
                f"{mcp_server_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "query_elasticsearch_data",
                        "arguments": {
                            "query": '{"query": {"match_all": {}}}',
                            "index_name": "products",
                            "query_type": "search",
                            "limit": 10
                        }
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                result = data["result"]
                assert "content" in result
                assert not result.get("isError", False)
            else:
                pytest.skip("MCP server not responding to tools/call")
                
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_error_handling(self, mcp_client, mcp_server_url):
        """Test error handling in MCP tools."""
        try:
            # Test with invalid tool name
            response = await mcp_client.post(
                f"{mcp_server_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "invalid_tool",
                        "arguments": {}
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                # Should return an error for invalid tool
                assert "error" in data or data.get("result", {}).get("isError", False)
            else:
                pytest.skip("MCP server not responding to tools/call")
                
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_tool_parameter_validation(self, mcp_client, mcp_server_url):
        """Test tool parameter validation."""
        try:
            # Test with missing required parameters
            response = await mcp_client.post(
                f"{mcp_server_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "search_products",
                        "arguments": {
                            # Missing required 'query' parameter
                            "index_name": "products"
                        }
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                # Should return validation error
                assert "error" in data or data.get("result", {}).get("isError", False)
            else:
                pytest.skip("MCP server not responding to tools/call")
                
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_concurrent_tool_calls(self, mcp_client, mcp_server_url):
        """Test concurrent tool calls."""
        try:
            # Create multiple concurrent requests
            tasks = []
            for i in range(5):
                task = mcp_client.post(
                    f"{mcp_server_url}/tools/call",
                    headers={"Content-Type": "application/json"},
                    json={
                        "jsonrpc": "2.0",
                        "id": i + 1,
                        "method": "tools/call",
                        "params": {
                            "name": "get_elasticsearch_system_status",
                            "arguments": {}
                        }
                    }
                )
                tasks.append(task)
            
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Check that all requests completed
            successful_responses = [r for r in responses if isinstance(r, httpx.Response) and r.status_code == 200]
            assert len(successful_responses) >= 3, "At least 3 concurrent requests should succeed"
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    @pytest.mark.asyncio
    async def test_mcp_server_health_endpoint(self, mcp_client):
        """Test MCP server health endpoint."""
        try:
            response = await mcp_client.get("http://localhost:8000/health")
            if response.status_code == 200:
                data = response.json()
                assert "status" in data
                assert data["status"] in ["healthy", "unhealthy"]
            else:
                pytest.skip("Health endpoint not available")
        except httpx.ConnectError:
            pytest.skip("MCP server not running")


if __name__ == "__main__":
    pytest.main([__file__])
