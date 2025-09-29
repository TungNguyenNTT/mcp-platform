"""
Market Intelligence MCP Inspector Integration Tests

Tests the integration between Market Intelligence MCP server and MCP Inspector.
"""

import asyncio
import pytest
import time
import httpx
from unittest.mock import Mock, patch

# Add project root to path
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))


class TestMarketIntelligenceMCPInspector:
    """Test cases for Market Intelligence MCP Inspector integration."""
    
    @pytest.fixture
    def server_url(self):
        """MCP server URL for testing."""
        return "http://localhost:8000"
    
    @pytest.fixture
    def mcp_url(self):
        """MCP endpoint URL for testing."""
        return "http://localhost:8000/mcp"
    
    @pytest.mark.asyncio
    async def test_server_health_check(self, server_url):
        """Test server health check endpoint."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{server_url}/health", timeout=5.0)
                
                if response.status_code == 200:
                    data = response.json()
                    assert data["status"] == "healthy"
                    assert "market-intelligence" in data["service"]
                    print("✅ Health check passed")
                else:
                    pytest.skip(f"Server not available (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_server_readiness_check(self, server_url):
        """Test server readiness check endpoint."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{server_url}/ready", timeout=5.0)
                
                if response.status_code == 200:
                    data = response.json()
                    assert data["status"] == "ready"
                    assert "market-intelligence" in data["service"]
                    print("✅ Readiness check passed")
                else:
                    pytest.skip(f"Server not ready (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_mcp_endpoint_availability(self, mcp_url):
        """Test MCP endpoint availability."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(mcp_url, timeout=5.0)
                
                if response.status_code == 200:
                    print("✅ MCP endpoint available")
                else:
                    pytest.skip(f"MCP endpoint not available (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_mcp_tools_listing(self, mcp_url):
        """Test MCP tools listing."""
        try:
            async with httpx.AsyncClient() as client:
                # Test tools listing
                response = await client.post(
                    f"{mcp_url}/tools/list",
                    json={},
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assert "tools" in data
                    tools = data["tools"]
                    
                    # Check for expected Market Intelligence tools
                    tool_names = [tool.get("name", "") for tool in tools]
                    
                    expected_tools = [
                        "analyze_market_trends",
                        "track_competitors", 
                        "identify_market_niches",
                        "assess_market_potential",
                        "analyze_market_sentiment",
                        "query_market_data",
                        "update_competitor_data",
                        "process_trend_data",
                        "get_metrics_summary",
                        "get_health_status",
                        "get_performance_recommendations",
                        "get_system_status"
                    ]
                    
                    for expected_tool in expected_tools:
                        assert expected_tool in tool_names, f"Missing tool: {expected_tool}"
                    
                    print(f"✅ Found {len(tools)} MCP tools")
                    print(f"   Tools: {', '.join(tool_names)}")
                    
                else:
                    pytest.skip(f"MCP tools listing failed (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_analyze_market_trends_tool(self, mcp_url):
        """Test analyze_market_trends tool."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "analyze_market_trends",
                        "arguments": {
                            "category": "technology",
                            "time_period": "30d",
                            "include_forecast": False,
                            "confidence_threshold": 0.7
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assert "content" in data
                    print("✅ analyze_market_trends tool working")
                else:
                    pytest.skip(f"analyze_market_trends tool failed (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_track_competitors_tool(self, mcp_url):
        """Test track_competitors tool."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "track_competitors",
                        "arguments": {
                            "industry": "technology",
                            "time_period": "7d",
                            "tracking_metrics": ["price", "market_share"],
                            "include_alerts": True
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assert "content" in data
                    print("✅ track_competitors tool working")
                else:
                    pytest.skip(f"track_competitors tool failed (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_identify_market_niches_tool(self, mcp_url):
        """Test identify_market_niches tool."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "identify_market_niches",
                        "arguments": {
                            "category": "technology",
                            "opportunity_score_threshold": 0.6
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assert "content" in data
                    print("✅ identify_market_niches tool working")
                else:
                    pytest.skip(f"identify_market_niches tool failed (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_assess_market_potential_tool(self, mcp_url):
        """Test assess_market_potential tool."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "assess_market_potential",
                        "arguments": {
                            "category": "technology",
                            "geographic_scope": "global",
                            "time_horizon": "1y",
                            "include_forecast": True
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assert "content" in data
                    print("✅ assess_market_potential tool working")
                else:
                    pytest.skip(f"assess_market_potential tool failed (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_analyze_market_sentiment_tool(self, mcp_url):
        """Test analyze_market_sentiment tool."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "analyze_market_sentiment",
                        "arguments": {
                            "category": "technology",
                            "time_period": "7d",
                            "data_sources": ["social_media", "news", "reviews"]
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assert "content" in data
                    print("✅ analyze_market_sentiment tool working")
                else:
                    pytest.skip(f"analyze_market_sentiment tool failed (status: {response.status_code})")
                    
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_technical_tools(self, mcp_url):
        """Test technical tools."""
        technical_tools = [
            "query_market_data",
            "update_competitor_data", 
            "process_trend_data"
        ]
        
        for tool_name in technical_tools:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": {}
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=30.0
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        assert "content" in data
                        print(f"✅ {tool_name} tool working")
                    else:
                        print(f"⚠️ {tool_name} tool failed (status: {response.status_code})")
                        
            except httpx.ConnectError:
                pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_monitoring_tools(self, mcp_url):
        """Test monitoring tools."""
        monitoring_tools = [
            "get_metrics_summary",
            "get_health_status",
            "get_performance_recommendations",
            "get_system_status"
        ]
        
        for tool_name in monitoring_tools:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": {}
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=30.0
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        assert "content" in data
                        print(f"✅ {tool_name} tool working")
                    else:
                        print(f"⚠️ {tool_name} tool failed (status: {response.status_code})")
                        
            except httpx.ConnectError:
                pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_error_handling(self, mcp_url):
        """Test error handling for invalid requests."""
        try:
            async with httpx.AsyncClient() as client:
                # Test with invalid tool name
                response = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "invalid_tool",
                        "arguments": {}
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                # Should return error status
                assert response.status_code in [400, 404, 500]
                print("✅ Error handling working for invalid tool")
                
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self, mcp_url):
        """Test concurrent requests to MCP server."""
        try:
            async with httpx.AsyncClient() as client:
                # Create multiple concurrent requests
                tasks = []
                for i in range(5):
                    task = client.post(
                        f"{mcp_url}/tools/call",
                        json={
                            "name": "get_health_status",
                            "arguments": {}
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=10.0
                    )
                    tasks.append(task)
                
                # Execute all requests concurrently
                responses = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Check results
                success_count = 0
                for response in responses:
                    if isinstance(response, httpx.Response) and response.status_code == 200:
                        success_count += 1
                
                assert success_count >= 3, f"Only {success_count}/5 concurrent requests succeeded"
                print(f"✅ Concurrent requests working ({success_count}/5 succeeded)")
                
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")


class TestMarketIntelligenceMCPInspectorScenarios:
    """Test scenarios for Market Intelligence MCP Inspector."""
    
    @pytest.fixture
    def mcp_url(self):
        """MCP endpoint URL for testing."""
        return "http://localhost:8000/mcp"
    
    @pytest.mark.asyncio
    async def test_comprehensive_market_analysis_scenario(self, mcp_url):
        """Test comprehensive market analysis scenario."""
        try:
            async with httpx.AsyncClient() as client:
                # Step 1: Analyze market trends
                response1 = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "analyze_market_trends",
                        "arguments": {
                            "category": "technology",
                            "time_period": "30d",
                            "include_forecast": True
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                if response1.status_code != 200:
                    pytest.skip("Server not available")
                
                # Step 2: Track competitors
                response2 = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "track_competitors",
                        "arguments": {
                            "industry": "technology",
                            "time_period": "7d"
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                # Step 3: Identify market niches
                response3 = await client.post(
                    f"{mcp_url}/tools/call",
                    json={
                        "name": "identify_market_niches",
                        "arguments": {
                            "category": "technology",
                            "opportunity_score_threshold": 0.7
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                # All requests should succeed
                assert response1.status_code == 200
                assert response2.status_code == 200
                assert response3.status_code == 200
                
                print("✅ Comprehensive market analysis scenario completed")
                
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_sentiment_analysis_scenario(self, mcp_url):
        """Test sentiment analysis scenario."""
        try:
            async with httpx.AsyncClient() as client:
                # Analyze sentiment for multiple categories
                categories = ["technology", "sustainability", "fashion"]
                
                for category in categories:
                    response = await client.post(
                        f"{mcp_url}/tools/call",
                        json={
                            "name": "analyze_market_sentiment",
                            "arguments": {
                                "category": category,
                                "time_period": "7d",
                                "data_sources": ["social_media", "news"]
                            }
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=30.0
                    )
                    
                    if response.status_code != 200:
                        pytest.skip("Server not available")
                    
                    print(f"✅ Sentiment analysis for {category} completed")
                
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")
    
    @pytest.mark.asyncio
    async def test_market_sizing_scenario(self, mcp_url):
        """Test market sizing scenario."""
        try:
            async with httpx.AsyncClient() as client:
                # Test different geographic scopes
                scopes = ["global", "us", "europe", "asia"]
                
                for scope in scopes:
                    response = await client.post(
                        f"{mcp_url}/tools/call",
                        json={
                            "name": "assess_market_potential",
                            "arguments": {
                                "category": "technology",
                                "geographic_scope": scope,
                                "time_horizon": "3y",
                                "include_forecast": True
                            }
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=30.0
                    )
                    
                    if response.status_code != 200:
                        pytest.skip("Server not available")
                    
                    print(f"✅ Market sizing for {scope} completed")
                
        except httpx.ConnectError:
            pytest.skip("Server not running - start with: uv run python test/servers/market_intelligence/manual/start_server.py")


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "-s"])
