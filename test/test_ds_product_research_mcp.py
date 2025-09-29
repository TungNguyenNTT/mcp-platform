"""
Test suite for DS Product Research MCP Server
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from bases.mcp.ds_product_research.core import DSProductResearchMCPServer
from components.mcp.ds_product_research.core import DSProductResearchService
from components.mcp.ds_product_research.database import DatabaseManager, DatabaseConfig
from components.mcp.ds_product_research.cache import CacheManager, CacheConfig


class TestDSProductResearchMCPServer:
    """Test cases for DS Product Research MCP Server"""
    
    @pytest.fixture
    async def mock_db_manager(self):
        """Mock database manager"""
        config = DatabaseConfig()
        db_manager = DatabaseManager(config)
        db_manager.initialize = AsyncMock()
        db_manager.close = AsyncMock()
        return db_manager
    
    @pytest.fixture
    async def mock_cache_manager(self):
        """Mock cache manager"""
        config = CacheConfig()
        cache_manager = CacheManager(config)
        cache_manager.initialize = AsyncMock()
        cache_manager.close = AsyncMock()
        return cache_manager
    
    @pytest.fixture
    async def mcp_server(self, mock_db_manager, mock_cache_manager):
        """Create MCP server instance"""
        return DSProductResearchMCPServer(
            name="Test DS Product Research MCP Server",
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager
        )
    
    def test_server_initialization(self, mcp_server):
        """Test server initialization"""
        assert mcp_server.name == "Test DS Product Research MCP Server"
        assert mcp_server.mcp is not None
        assert mcp_server.service is not None
    
    def test_tools_registration(self, mcp_server):
        """Test that tools are properly registered"""
        # Check that tools are registered in the MCP server
        assert hasattr(mcp_server, '_setup_tools')
        assert hasattr(mcp_server, '_setup_monitoring_tools')
    
    @pytest.mark.asyncio
    async def test_list_markets_tool(self, mcp_server):
        """Test list markets tool"""
        # Mock the service method
        mcp_server.service.list_markets = AsyncMock(return_value={
            "markets": [
                {
                    "id": "market_1",
                    "name": "Test Market",
                    "category": "Electronics",
                    "region": "US"
                }
            ],
            "pagination": {"page": 1, "page_size": 20, "total_count": 1, "total_pages": 1},
            "metadata": {"timestamp": "2024-01-01T00:00:00Z"}
        })
        
        # Get the tool function
        tools = mcp_server.mcp._tools
        list_markets_tool = None
        for tool in tools.values():
            if tool.name == "list_markets":
                list_markets_tool = tool
                break
        
        assert list_markets_tool is not None
        
        # Test the tool execution
        result = await list_markets_tool.func(
            filters={"category": "Electronics"},
            pagination={"page": 1, "page_size": 20}
        )
        
        assert result["markets"][0]["id"] == "market_1"
        assert result["markets"][0]["name"] == "Test Market"
        assert result["pagination"]["total_count"] == 1
    
    @pytest.mark.asyncio
    async def test_get_product_detail_tool(self, mcp_server):
        """Test get product detail tool"""
        # Mock the service method
        mcp_server.service.get_product_detail = AsyncMock(return_value={
            "product_id": "product_123",
            "title": "Test Product",
            "description": "Test Description",
            "category": "Electronics",
            "price": 29.99,
            "currency": "USD",
            "supplier": {
                "name": "Test Supplier",
                "rating": 4.5,
                "location": "China"
            },
            "market_analysis": {
                "demand_score": 0.75,
                "competition_level": "medium",
                "growth_potential": 0.20
            },
            "performance_metrics": {
                "sales_volume": 1500,
                "search_volume": 2500,
                "profit_margin": 0.30
            }
        })
        
        # Get the tool function
        tools = mcp_server.mcp._tools
        get_product_detail_tool = None
        for tool in tools.values():
            if tool.name == "get_product_detail":
                get_product_detail_tool = tool
                break
        
        assert get_product_detail_tool is not None
        
        # Test the tool execution
        result = await get_product_detail_tool.func(
            product_id="product_123",
            detail_config={"include_competitors": True}
        )
        
        assert result["product_id"] == "product_123"
        assert result["title"] == "Test Product"
        assert result["price"] == 29.99
        assert result["supplier"]["rating"] == 4.5
    
    @pytest.mark.asyncio
    async def test_analyze_sales_volume_tool(self, mcp_server):
        """Test analyze sales volume tool"""
        # Mock the service method
        mcp_server.service.analyze_sales_volume = AsyncMock(return_value={
            "product_id": "product_123",
            "time_period": "30d",
            "sales_volume_trends": {
                "current_volume": 1500,
                "previous_volume": 1200,
                "growth_rate": 0.25,
                "trend_direction": "up"
            },
            "historical_data": [
                {"date": "2024-01-01", "volume": 1000},
                {"date": "2024-01-15", "volume": 1100},
                {"date": "2024-02-01", "volume": 1200}
            ],
            "forecast": {
                "next_30_days": 1600,
                "next_90_days": 1800,
                "confidence_level": 0.85
            }
        })
        
        # Get the tool function
        tools = mcp_server.mcp._tools
        analyze_sales_volume_tool = None
        for tool in tools.values():
            if tool.name == "analyze_sales_volume":
                analyze_sales_volume_tool = tool
                break
        
        assert analyze_sales_volume_tool is not None
        
        # Test the tool execution
        result = await analyze_sales_volume_tool.func(
            product_id="product_123",
            time_period="30d",
            analysis_config={"include_forecast": True}
        )
        
        assert result["product_id"] == "product_123"
        assert result["sales_volume_trends"]["growth_rate"] == 0.25
        assert result["forecast"]["confidence_level"] == 0.85


class TestDSProductResearchService:
    """Test cases for DS Product Research Service"""
    
    @pytest.fixture
    async def mock_db_manager(self):
        """Mock database manager"""
        config = DatabaseConfig()
        db_manager = DatabaseManager(config)
        db_manager.initialize = AsyncMock()
        return db_manager
    
    @pytest.fixture
    async def mock_cache_manager(self):
        """Mock cache manager"""
        config = CacheConfig()
        cache_manager = CacheManager(config)
        cache_manager.initialize = AsyncMock()
        return cache_manager
    
    @pytest.fixture
    async def service(self, mock_db_manager, mock_cache_manager):
        """Create service instance"""
        return DSProductResearchService(
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager
        )
    
    @pytest.mark.asyncio
    async def test_list_markets(self, service):
        """Test list markets service method"""
        result = await service.list_markets(
            filters={"category": "Electronics"},
            pagination={"page": 1, "page_size": 20}
        )
        
        assert "markets" in result
        assert "pagination" in result
        assert "metadata" in result
        assert len(result["markets"]) <= 20
        assert result["pagination"]["page"] == 1
        assert result["pagination"]["page_size"] == 20
    
    @pytest.mark.asyncio
    async def test_search_markets(self, service):
        """Test search markets service method"""
        result = await service.search_markets(
            query="electronics",
            search_config={"include_forecast": True}
        )
        
        assert "markets" in result
        assert "search_metadata" in result
        assert result["search_metadata"]["query"] == "electronics"
        assert len(result["markets"]) > 0
    
    @pytest.mark.asyncio
    async def test_get_product_detail(self, service):
        """Test get product detail service method"""
        result = await service.get_product_detail(
            product_id="product_123",
            detail_config={"include_competitors": True}
        )
        
        assert result["product_id"] == "product_123"
        assert "title" in result
        assert "category" in result
        assert "price" in result
        assert "supplier" in result
        assert "market_analysis" in result
        assert "performance_metrics" in result
    
    @pytest.mark.asyncio
    async def test_analyze_sales_volume(self, service):
        """Test analyze sales volume service method"""
        result = await service.analyze_sales_volume(
            product_id="product_123",
            time_period="30d",
            analysis_config={"include_forecast": True}
        )
        
        assert result["product_id"] == "product_123"
        assert result["time_period"] == "30d"
        assert "sales_volume_trends" in result
        assert "historical_data" in result
        assert "forecast" in result
        assert result["sales_volume_trends"]["trend_direction"] in ["up", "down", "stable"]
    
    @pytest.mark.asyncio
    async def test_health_status(self, service):
        """Test health status service method"""
        result = await service.get_ds_research_health_status()
        
        assert "status" in result
        assert "components" in result
        assert "timestamp" in result
        assert result["status"] in ["healthy", "unhealthy"]


class TestDatabaseManager:
    """Test cases for Database Manager"""
    
    @pytest.fixture
    def db_config(self):
        """Database configuration"""
        return DatabaseConfig()
    
    @pytest.fixture
    def db_manager(self, db_config):
        """Database manager instance"""
        return DatabaseManager(db_config)
    
    def test_config_initialization(self, db_config):
        """Test database configuration initialization"""
        assert db_config.mongodb_market_analyst_host == "localhost"
        assert db_config.mongodb_market_analyst_port == 27017
        assert db_config.mysql_product_analyst_host == "localhost"
        assert db_config.mysql_product_analyst_port == 3306
    
    def test_db_manager_initialization(self, db_manager):
        """Test database manager initialization"""
        assert db_manager.config is not None
        assert db_manager.mongodb_connections == {}
        assert db_manager.mysql_connections == {}
        assert db_manager._query_stats["total_queries"] == 0
    
    @pytest.mark.asyncio
    async def test_initialize(self, db_manager):
        """Test database manager initialization"""
        await db_manager.initialize()
        
        # Check that connections are initialized
        assert "market_analyst" in db_manager.mongodb_connections
        assert "aliexpress_crawler" in db_manager.mongodb_connections
        assert "social_crawler" in db_manager.mongodb_connections
        assert "product_analyst" in db_manager.mysql_connections
        assert "trend_database" in db_manager.mysql_connections
        assert "accounts" in db_manager.mysql_connections
    
    @pytest.mark.asyncio
    async def test_health_check(self, db_manager):
        """Test database health check"""
        await db_manager.initialize()
        result = await db_manager.health_check()
        
        assert "status" in result
        assert "mongodb_connections" in result
        assert "mysql_connections" in result
        assert "query_performance" in result
        assert result["status"] == "healthy"


class TestCacheManager:
    """Test cases for Cache Manager"""
    
    @pytest.fixture
    def cache_config(self):
        """Cache configuration"""
        return CacheConfig()
    
    @pytest.fixture
    def cache_manager(self, cache_config):
        """Cache manager instance"""
        return CacheManager(cache_config)
    
    def test_config_initialization(self, cache_config):
        """Test cache configuration initialization"""
        assert cache_config.redis_host == "localhost"
        assert cache_config.redis_port == 6379
        assert cache_config.default_ttl == 3600
        assert cache_config.cache_prefix == "ds_product_research:"
    
    def test_cache_manager_initialization(self, cache_manager):
        """Test cache manager initialization"""
        assert cache_manager.config is not None
        assert cache_manager.redis_client is None
        assert cache_manager._cache_stats["hits"] == 0
        assert cache_manager._cache_stats["misses"] == 0
    
    @pytest.mark.asyncio
    async def test_initialize(self, cache_manager):
        """Test cache manager initialization"""
        await cache_manager.initialize()
        
        # Check that Redis client is initialized
        assert cache_manager.redis_client is not None
        assert cache_manager.redis_client["status"] == "connected"
    
    @pytest.mark.asyncio
    async def test_set_and_get(self, cache_manager):
        """Test cache set and get operations"""
        await cache_manager.initialize()
        
        # Test set operation
        result = await cache_manager.set("test_key", "test_value", ttl=60)
        assert result is True
        
        # Test get operation
        value = await cache_manager.get("test_key")
        assert value == "test_value"
        
        # Test get non-existent key
        value = await cache_manager.get("non_existent_key")
        assert value is None
    
    @pytest.mark.asyncio
    async def test_health_check(self, cache_manager):
        """Test cache health check"""
        await cache_manager.initialize()
        result = await cache_manager.health_check()
        
        assert "status" in result
        assert "redis_status" in result
        assert "local_cache_size" in result
        assert "cache_stats" in result
        assert result["status"] == "healthy"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
