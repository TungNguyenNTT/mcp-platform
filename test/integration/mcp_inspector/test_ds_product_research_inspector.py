"""
MCP Inspector Integration Tests for DS Product Research MCP Server
"""

import pytest
import asyncio
import httpx
import json
from typing import Dict, Any, List


class MCPInspectorClient:
    """Client for testing MCP server via HTTP."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def get_server_info(self) -> Dict[str, Any]:
        """Get MCP server information."""
        response = await self.client.get(f"{self.mcp_url}/info")
        response.raise_for_status()
        return response.json()
    
    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available MCP tools."""
        response = await self.client.post(
            f"{self.mcp_url}/tools/list",
            json={}
        )
        response.raise_for_status()
        return response.json().get("tools", [])
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call a specific MCP tool."""
        payload = {
            "name": tool_name,
            "arguments": arguments or {}
        }
        
        response = await self.client.post(
            f"{self.mcp_url}/tools/call",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    async def health_check(self) -> Dict[str, Any]:
        """Check server health."""
        try:
            response = await self.client.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError:
            # Fallback to MCP health tool
            return await self.call_tool("get_ds_research_health_status")


class TestMCPInspectorIntegration:
    """Test cases for MCP Inspector integration."""
    
    @pytest.fixture
    async def mcp_client(self):
        """Create MCP Inspector client."""
        client = MCPInspectorClient()
        yield client
        await client.close()
    
    @pytest.mark.asyncio
    async def test_server_connectivity(self, mcp_client):
        """Test basic server connectivity."""
        try:
            info = await mcp_client.get_server_info()
            assert "name" in info
            assert "version" in info
            print(f"✅ Connected to MCP server: {info.get('name', 'Unknown')}")
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_list_tools(self, mcp_client):
        """Test listing available tools."""
        try:
            tools = await mcp_client.list_tools()
            assert isinstance(tools, list)
            assert len(tools) > 0
            
            # Check for DS Product Research tools
            tool_names = [tool.get("name", "") for tool in tools]
            expected_tools = [
                "list_markets",
                "search_markets", 
                "get_product_detail",
                "analyze_sales_volume",
                "analyze_competitors",
                "get_ds_research_health_status"
            ]
            
            for expected_tool in expected_tools:
                assert expected_tool in tool_names, f"Tool {expected_tool} not found in {tool_names}"
            
            print(f"✅ Found {len(tools)} MCP tools")
            print(f"📋 Available tools: {', '.join(tool_names[:10])}{'...' if len(tool_names) > 10 else ''}")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_list_markets_tool(self, mcp_client):
        """Test list_markets tool."""
        try:
            result = await mcp_client.call_tool("list_markets", {
                "filters": {"category": "Electronics", "region": "US"},
                "pagination": {"page": 1, "page_size": 5}
            })
            
            assert "markets" in result
            assert "pagination" in result
            assert isinstance(result["markets"], list)
            assert isinstance(result["pagination"], dict)
            
            print(f"✅ list_markets tool working - found {len(result['markets'])} markets")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_search_markets_tool(self, mcp_client):
        """Test search_markets tool."""
        try:
            result = await mcp_client.call_tool("search_markets", {
                "query": "wireless headphones",
                "search_config": {"include_forecast": True}
            })
            
            assert "markets" in result
            assert "search_metadata" in result
            assert isinstance(result["markets"], list)
            assert result["search_metadata"]["query"] == "wireless headphones"
            
            print(f"✅ search_markets tool working - found {len(result['markets'])} results")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_get_product_detail_tool(self, mcp_client):
        """Test get_product_detail tool."""
        try:
            result = await mcp_client.call_tool("get_product_detail", {
                "product_id": "product_123",
                "detail_config": {"include_competitors": True}
            })
            
            assert "product_id" in result
            assert "title" in result
            assert "category" in result
            assert "price" in result
            assert "supplier" in result
            assert "market_analysis" in result
            
            print(f"✅ get_product_detail tool working - product: {result['title']}")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_analyze_sales_volume_tool(self, mcp_client):
        """Test analyze_sales_volume tool."""
        try:
            result = await mcp_client.call_tool("analyze_sales_volume", {
                "product_id": "product_123",
                "time_period": "30d",
                "analysis_config": {"include_forecast": True}
            })
            
            assert "product_id" in result
            assert "time_period" in result
            assert "sales_volume_trends" in result
            assert "historical_data" in result
            assert "forecast" in result
            
            trends = result["sales_volume_trends"]
            assert "trend_direction" in trends
            assert "growth_rate" in trends
            
            print(f"✅ analyze_sales_volume tool working - trend: {trends['trend_direction']}")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_analyze_search_volume_tool(self, mcp_client):
        """Test analyze_search_volume tool."""
        try:
            result = await mcp_client.call_tool("analyze_search_volume", {
                "product_id": "product_123",
                "time_period": "30d",
                "analysis_config": {"include_forecast": True}
            })
            
            assert "product_id" in result
            assert "time_period" in result
            assert "search_volume_trends" in result
            assert "keyword_analysis" in result
            assert "forecast" in result
            
            trends = result["search_volume_trends"]
            assert "trend_direction" in trends
            assert "growth_rate" in trends
            
            print(f"✅ analyze_search_volume tool working - trend: {trends['trend_direction']}")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_analyze_profit_potential_tool(self, mcp_client):
        """Test analyze_profit_potential tool."""
        try:
            result = await mcp_client.call_tool("analyze_profit_potential", {
                "product_id": "product_123",
                "analysis_config": {"include_forecast": True}
            })
            
            assert "product_id" in result
            assert "profit_margin_analysis" in result
            assert "cost_breakdown" in result
            assert "revenue_projections" in result
            assert "profit_projections" in result
            
            margin_analysis = result["profit_margin_analysis"]
            assert "current_margin" in margin_analysis
            assert "target_margin" in margin_analysis
            
            print(f"✅ analyze_profit_potential tool working - margin: {margin_analysis['current_margin']:.1%}")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_analyze_competitors_tool(self, mcp_client):
        """Test analyze_competitors tool."""
        try:
            result = await mcp_client.call_tool("analyze_competitors", {
                "product_id": "product_123",
                "competitor_config": {"include_pricing": True}
            })
            
            assert "product_id" in result
            assert "competitor_count" in result
            assert "competitors" in result
            assert "competitive_positioning" in result
            assert "market_analysis" in result
            
            assert isinstance(result["competitors"], list)
            assert result["competitor_count"] > 0
            
            print(f"✅ analyze_competitors tool working - {result['competitor_count']} competitors found")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_analyze_social_media_tool(self, mcp_client):
        """Test analyze_social_media tool."""
        try:
            result = await mcp_client.call_tool("analyze_social_media", {
                "product_id": "product_123",
                "social_config": {"include_sentiment": True}
            })
            
            assert "product_id" in result
            assert "social_media_mentions" in result
            assert "platform_breakdown" in result
            assert "engagement_metrics" in result
            assert "influencer_analysis" in result
            
            mentions = result["social_media_mentions"]
            assert "total_mentions" in mentions
            assert "sentiment_score" in mentions
            
            print(f"✅ analyze_social_media tool working - {mentions['total_mentions']} mentions")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_get_supplier_products_tool(self, mcp_client):
        """Test get_supplier_products tool."""
        try:
            result = await mcp_client.call_tool("get_supplier_products", {
                "supplier_id": "supplier_123",
                "supplier_config": {"include_ratings": True}
            })
            
            assert "supplier_id" in result
            assert "supplier_info" in result
            assert "products" in result
            assert "quality_metrics" in result
            assert "pricing_analysis" in result
            
            assert isinstance(result["products"], list)
            supplier_info = result["supplier_info"]
            assert "name" in supplier_info
            assert "rating" in supplier_info
            
            print(f"✅ get_supplier_products tool working - {len(result['products'])} products from {supplier_info['name']}")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_add_sample_product_tool(self, mcp_client):
        """Test add_sample_product tool."""
        try:
            result = await mcp_client.call_tool("add_sample_product", {
                "product_data": {
                    "id": "sample_product_123",
                    "title": "Sample Product",
                    "category": "Electronics",
                    "price": 29.99
                },
                "sample_config": {"tracking_enabled": True}
            })
            
            assert "sample_id" in result
            assert "product_data" in result
            assert "research_setup" in result
            assert "testing_parameters" in result
            assert "monitoring_setup" in result
            
            print(f"✅ add_sample_product tool working - sample ID: {result['sample_id']}")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_health_status_tool(self, mcp_client):
        """Test health status tool."""
        try:
            result = await mcp_client.call_tool("get_ds_research_health_status")
            
            assert "status" in result
            assert "components" in result
            assert "timestamp" in result
            
            assert result["status"] in ["healthy", "unhealthy"]
            assert isinstance(result["components"], dict)
            
            print(f"✅ Health status tool working - status: {result['status']}")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_performance_metrics_tool(self, mcp_client):
        """Test performance metrics tool."""
        try:
            result = await mcp_client.call_tool("get_ds_research_performance_metrics", {
                "duration_minutes": 60
            })
            
            assert "response_time_p50" in result
            assert "response_time_p95" in result
            assert "response_time_p99" in result
            assert "error_rate" in result
            assert "throughput" in result
            assert "timestamp" in result
            
            print(f"✅ Performance metrics tool working - P95: {result['response_time_p95']}ms")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_error_handling(self, mcp_client):
        """Test error handling for invalid tool calls."""
        try:
            # Test with invalid tool name
            with pytest.raises(httpx.HTTPError):
                await mcp_client.call_tool("invalid_tool_name")
            
            # Test with invalid arguments
            result = await mcp_client.call_tool("list_markets", {
                "invalid_argument": "invalid_value"
            })
            
            # Should still work with default values
            assert "markets" in result
            
            print("✅ Error handling working correctly")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_response_times(self, mcp_client):
        """Test response times for critical tools."""
        try:
            import time
            
            tools_to_test = [
                ("list_markets", {"filters": {"category": "Electronics"}}),
                ("get_product_detail", {"product_id": "product_123"}),
                ("analyze_sales_volume", {"product_id": "product_123", "time_period": "30d"}),
                ("search_markets", {"query": "test"})
            ]
            
            for tool_name, args in tools_to_test:
                start_time = time.time()
                result = await mcp_client.call_tool(tool_name, args)
                end_time = time.time()
                
                response_time = (end_time - start_time) * 1000  # Convert to milliseconds
                
                # Should be under 100ms for critical operations
                assert response_time < 100, f"{tool_name} took {response_time:.2f}ms (expected < 100ms)"
                
                print(f"✅ {tool_name}: {response_time:.2f}ms")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self, mcp_client):
        """Test concurrent tool calls."""
        try:
            import asyncio
            
            # Create multiple concurrent requests
            tasks = [
                mcp_client.call_tool("list_markets", {"filters": {"category": "Electronics"}}),
                mcp_client.call_tool("get_product_detail", {"product_id": "product_123"}),
                mcp_client.call_tool("analyze_sales_volume", {"product_id": "product_123", "time_period": "30d"}),
                mcp_client.call_tool("search_markets", {"query": "test"}),
                mcp_client.call_tool("get_ds_research_health_status")
            ]
            
            start_time = time.time()
            results = await asyncio.gather(*tasks)
            end_time = time.time()
            
            total_time = (end_time - start_time) * 1000
            
            # All requests should complete successfully
            assert len(results) == 5
            assert all("error" not in result for result in results)
            
            print(f"✅ Concurrent requests completed in {total_time:.2f}ms")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")


class TestMCPInspectorWorkflow:
    """Test complete workflows using MCP Inspector."""
    
    @pytest.fixture
    async def mcp_client(self):
        """Create MCP Inspector client."""
        client = MCPInspectorClient()
        yield client
        await client.close()
    
    @pytest.mark.asyncio
    async def test_market_research_workflow(self, mcp_client):
        """Test complete market research workflow."""
        try:
            # Step 1: List markets
            markets_result = await mcp_client.call_tool("list_markets", {
                "filters": {"category": "Electronics", "region": "US"},
                "pagination": {"page": 1, "page_size": 5}
            })
            
            assert len(markets_result["markets"]) > 0
            market_id = markets_result["markets"][0]["id"]
            
            # Step 2: Search for specific products in the market
            search_result = await mcp_client.call_tool("search_markets", {
                "query": "wireless headphones",
                "search_config": {"include_forecast": True}
            })
            
            assert len(search_result["markets"]) > 0
            
            # Step 3: Get detailed product information
            product_result = await mcp_client.call_tool("get_product_detail", {
                "product_id": "product_123",
                "detail_config": {"include_competitors": True}
            })
            
            assert product_result["product_id"] == "product_123"
            
            # Step 4: Analyze sales volume
            sales_result = await mcp_client.call_tool("analyze_sales_volume", {
                "product_id": "product_123",
                "time_period": "30d",
                "analysis_config": {"include_forecast": True}
            })
            
            assert sales_result["product_id"] == "product_123"
            
            # Step 5: Analyze competitors
            competitor_result = await mcp_client.call_tool("analyze_competitors", {
                "product_id": "product_123",
                "competitor_config": {"include_pricing": True}
            })
            
            assert competitor_result["product_id"] == "product_123"
            
            print("✅ Complete market research workflow successful")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")
    
    @pytest.mark.asyncio
    async def test_supplier_evaluation_workflow(self, mcp_client):
        """Test supplier evaluation workflow."""
        try:
            # Step 1: Get supplier products
            supplier_result = await mcp_client.call_tool("get_supplier_products", {
                "supplier_id": "supplier_123",
                "supplier_config": {"include_ratings": True}
            })
            
            assert len(supplier_result["products"]) > 0
            product_id = supplier_result["products"][0]["id"]
            
            # Step 2: Analyze product profit potential
            profit_result = await mcp_client.call_tool("analyze_profit_potential", {
                "product_id": product_id,
                "analysis_config": {"include_forecast": True}
            })
            
            assert profit_result["product_id"] == product_id
            
            # Step 3: Analyze social media presence
            social_result = await mcp_client.call_tool("analyze_social_media", {
                "product_id": product_id,
                "social_config": {"include_sentiment": True}
            })
            
            assert social_result["product_id"] == product_id
            
            # Step 4: Add as sample product for testing
            sample_result = await mcp_client.call_tool("add_sample_product", {
                "product_data": {
                    "id": product_id,
                    "title": supplier_result["products"][0]["title"],
                    "category": supplier_result["products"][0]["category"],
                    "price": supplier_result["products"][0]["price"]
                },
                "sample_config": {"tracking_enabled": True}
            })
            
            assert sample_result["sample_id"] is not None
            
            print("✅ Complete supplier evaluation workflow successful")
            
        except httpx.ConnectError:
            pytest.skip("MCP server not running on localhost:8000")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
