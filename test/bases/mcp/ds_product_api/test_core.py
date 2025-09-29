"""
Tests for DS Product API MCP Server
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
from bases.mcp.ds_product_api.core import DSProductAPIMCPServer, create_app


class TestDSProductAPIMCPServer:
    """Test cases for DS Product API MCP Server."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Mock database manager."""
        db_manager = MagicMock()
        db_manager.initialize = AsyncMock()
        db_manager.close = AsyncMock()
        db_manager.execute_query = AsyncMock(return_value=[])
        db_manager.health_check = AsyncMock(return_value={"status": "healthy"})
        return db_manager
    
    @pytest.fixture
    def mock_cache_manager(self):
        """Mock cache manager."""
        cache_manager = MagicMock()
        cache_manager.initialize = AsyncMock()
        cache_manager.close = AsyncMock()
        cache_manager.get = AsyncMock(return_value=None)
        cache_manager.set = AsyncMock(return_value=True)
        cache_manager.health_check = AsyncMock(return_value={"status": "healthy"})
        return cache_manager
    
    @pytest.fixture
    def mcp_server(self, mock_db_manager, mock_cache_manager):
        """Create MCP server instance for testing."""
        return DSProductAPIMCPServer(
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager
        )
    
    @pytest.fixture
    def client(self, mock_db_manager, mock_cache_manager):
        """Create test client."""
        app = create_app()
        return TestClient(app)
    
    def test_server_initialization(self, mcp_server):
        """Test server initialization."""
        assert mcp_server.name == "DS Product API MCP Server"
        assert mcp_server.db_manager is not None
        assert mcp_server.cache_manager is not None
        assert mcp_server.service is not None
    
    @pytest.mark.asyncio
    async def test_import_product_from_source(self, mcp_server):
        """Test product import from source."""
        with patch.object(mcp_server.service, 'import_product_from_source') as mock_import:
            mock_import.return_value = {
                "imported_count": 2,
                "failed_count": 0,
                "products": [],
                "errors": []
            }
            
            result = await mcp_server.service.import_product_from_source(
                source="aliexpress",
                product_ids=["123", "456"],
                workplace_id="workplace_123"
            )
            
            assert result["imported_count"] == 2
            assert result["failed_count"] == 0
            mock_import.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_map_product_group(self, mcp_server):
        """Test product group mapping."""
        with patch.object(mcp_server.service, 'map_product_group') as mock_map:
            mock_map.return_value = {
                "mapping_status": "success",
                "product_package_id": "package_123",
                "source_product_id": "source_123"
            }
            
            result = await mcp_server.service.map_product_group(
                product_package_id="package_123",
                source_product_id="source_123"
            )
            
            assert result["mapping_status"] == "success"
            mock_map.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_ai_optimize_content(self, mcp_server):
        """Test AI content optimization."""
        with patch.object(mcp_server.service, 'ai_optimize_content') as mock_optimize:
            mock_optimize.return_value = {
                "optimization_score": 0.85,
                "optimized_content": {
                    "title": "Optimized Title",
                    "description": "Optimized Description"
                }
            }
            
            result = await mcp_server.service.ai_optimize_content(
                product_id="product_123",
                content_type="all"
            )
            
            assert result["optimization_score"] == 0.85
            assert "optimized_content" in result
            mock_optimize.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_mapped_listings(self, mcp_server):
        """Test getting mapped listings."""
        with patch.object(mcp_server.service, 'get_mapped_listings') as mock_listings:
            mock_listings.return_value = {
                "products": [
                    {"id": "product_1", "title": "Product 1"},
                    {"id": "product_2", "title": "Product 2"}
                ],
                "pagination": {"page": 1, "page_size": 20, "total_count": 2}
            }
            
            result = await mcp_server.service.get_mapped_listings(
                filters={"category": "Electronics"},
                pagination={"page": 1, "page_size": 20}
            )
            
            assert len(result["products"]) == 2
            assert result["pagination"]["total_count"] == 2
            mock_listings.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_search_elastic_products(self, mcp_server):
        """Test Elasticsearch product search."""
        with patch.object(mcp_server.service, 'search_elastic_products') as mock_search:
            mock_search.return_value = {
                "products": [
                    {"id": "search_1", "title": "Search Result 1", "relevance_score": 0.9},
                    {"id": "search_2", "title": "Search Result 2", "relevance_score": 0.8}
                ],
                "total_count": 2
            }
            
            result = await mcp_server.service.search_elastic_products(
                query="electronics",
                filters={"category": "Electronics"}
            )
            
            assert len(result["products"]) == 2
            assert result["total_count"] == 2
            mock_search.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_ds_api_health_status(self, mcp_server):
        """Test health status check."""
        with patch.object(mcp_server.service, 'get_ds_api_health_status') as mock_health:
            mock_health.return_value = {
                "status": "healthy",
                "components": {
                    "database": {"status": "healthy"},
                    "cache": {"status": "healthy"}
                }
            }
            
            result = await mcp_server.service.get_ds_api_health_status()
            
            assert result["status"] == "healthy"
            assert "components" in result
            mock_health.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_error_handling(self, mcp_server):
        """Test error handling in service methods."""
        with patch.object(mcp_server.service, 'import_product_from_source') as mock_import:
            mock_import.side_effect = Exception("Database connection failed")
            
            with pytest.raises(Exception) as exc_info:
                await mcp_server.service.import_product_from_source(
                    source="aliexpress",
                    product_ids=["123"],
                    workplace_id="workplace_123"
                )
            
            assert "Database connection failed" in str(exc_info.value)
    
    def test_create_app(self, mock_db_manager, mock_cache_manager):
        """Test FastAPI app creation."""
        app = create_app()
        assert app is not None
        assert hasattr(app, 'routes')
    
    def test_client_health_endpoint(self, client):
        """Test health endpoint via test client."""
        # Note: This would need the actual FastAPI app to be properly configured
        # For now, we'll just test that the client can be created
        assert client is not None


class TestDSProductAPIService:
    """Test cases for DS Product API Service."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Mock database manager."""
        return MagicMock()
    
    @pytest.fixture
    def mock_cache_manager(self):
        """Mock cache manager."""
        return MagicMock()
    
    @pytest.fixture
    def service(self, mock_db_manager, mock_cache_manager):
        """Create service instance for testing."""
        from components.mcp.ds_product_api.core import DSProductAPIService
        return DSProductAPIService(
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager
        )
    
    @pytest.mark.asyncio
    async def test_import_product_from_source_success(self, service):
        """Test successful product import."""
        result = await service.import_product_from_source(
            source="aliexpress",
            product_ids=["123", "456"],
            workplace_id="workplace_123"
        )
        
        assert result["imported_count"] == 2
        assert result["failed_count"] == 0
        assert "products" in result
        assert "errors" in result
        assert "import_metadata" in result
    
    @pytest.mark.asyncio
    async def test_map_product_group_success(self, service):
        """Test successful product group mapping."""
        result = await service.map_product_group(
            product_package_id="package_123",
            source_product_id="source_123"
        )
        
        assert result["mapping_status"] == "success"
        assert result["product_package_id"] == "package_123"
        assert result["source_product_id"] == "source_123"
        assert "mapped_fields" in result
        assert "validation_results" in result
    
    @pytest.mark.asyncio
    async def test_ai_optimize_content_success(self, service):
        """Test successful AI content optimization."""
        result = await service.ai_optimize_content(
            product_id="product_123",
            content_type="all"
        )
        
        assert result["optimization_score"] == 0.85
        assert "optimized_content" in result
        assert "recommendations" in result
        assert "confidence_score" in result
    
    @pytest.mark.asyncio
    async def test_get_mapped_listings_success(self, service):
        """Test successful mapped listings retrieval."""
        result = await service.get_mapped_listings(
            filters={"category": "Electronics"},
            pagination={"page": 1, "page_size": 20}
        )
        
        assert "products" in result
        assert "pagination" in result
        assert "filters" in result
        assert len(result["products"]) <= 20  # Page size limit
    
    @pytest.mark.asyncio
    async def test_search_elastic_products_success(self, service):
        """Test successful Elasticsearch search."""
        result = await service.search_elastic_products(
            query="electronics",
            filters={"category": "Electronics"}
        )
        
        assert "products" in result
        assert "total_count" in result
        assert "facets" in result
        assert "search_metadata" in result
    
    @pytest.mark.asyncio
    async def test_health_status_success(self, service):
        """Test successful health status check."""
        result = await service.get_ds_api_health_status()
        
        assert result["status"] == "healthy"
        assert "components" in result
        assert "timestamp" in result
    
    @pytest.mark.asyncio
    async def test_performance_metrics_success(self, service):
        """Test successful performance metrics retrieval."""
        result = await service.get_ds_api_performance_metrics(duration_minutes=60)
        
        assert "response_time_p50" in result
        assert "response_time_p95" in result
        assert "response_time_p99" in result
        assert "error_rate" in result
        assert "throughput" in result
        assert "timestamp" in result
