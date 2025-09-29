"""
Tests for Shopify Service
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from datetime import datetime

from components.mcp.shopify.core import ShopifyService
from components.mcp.shopify.database import DatabaseManager, DatabaseConfig
from components.mcp.shopify.models import (
    ProductManagementRequest,
    OrderProcessingRequest,
    CustomerManagementRequest,
    InventoryManagementRequest,
    WebhookManagementRequest,
    ShopifyQueryRequest,
    ShopifyMetricsRequest,
    ShopifyAnalyticsRequest,
)


@pytest.fixture
def mock_db_manager():
    """Mock database manager for testing."""
    return MagicMock(spec=DatabaseManager)


@pytest.fixture
def shopify_service(mock_db_manager):
    """Create Shopify service instance for testing."""
    return ShopifyService(db_manager=mock_db_manager)


@pytest.mark.asyncio
class TestShopifyService:
    """Test cases for Shopify Service."""
    
    async def test_service_initialization(self, shopify_service):
        """Test service initialization."""
        assert shopify_service.db_manager is not None
        assert shopify_service.product_service is not None
        assert shopify_service.order_service is not None
        assert shopify_service.customer_service is not None
        assert shopify_service.inventory_service is not None
        assert shopify_service.webhook_service is not None
    
    async def test_create_shopify_product_success(self, shopify_service):
        """Test successful product creation."""
        store_id = uuid4()
        product_data = {
            "title": "Test Product",
            "description": "Test Description",
            "price": "19.99"
        }
        
        request = ProductManagementRequest(
            store_id=store_id,
            operation="create",
            product_data=product_data
        )
        
        # Mock store info
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        # Mock product service response
        mock_response = {
            "success": True,
            "message": "Product created successfully",
            "data": {
                "shopify_product_id": 12345,
                "title": "Test Product",
                "handle": "test-product"
            }
        }
        
        with patch.object(shopify_service, '_get_store_info', return_value=mock_store):
            with patch.object(shopify_service.product_service, 'create_shopify_product', return_value=mock_response):
                result = await shopify_service.create_shopify_product(request)
                
                assert result.success is True
                assert result.data["shopify_product_id"] == 12345
    
    async def test_create_shopify_product_store_not_found(self, shopify_service):
        """Test product creation when store not found."""
        store_id = uuid4()
        product_data = {"title": "Test Product"}
        
        request = ProductManagementRequest(
            store_id=store_id,
            operation="create",
            product_data=product_data
        )
        
        with patch.object(shopify_service, '_get_store_info', return_value=None):
            result = await shopify_service.create_shopify_product(request)
            
            assert result.success is False
            assert "Store not found" in result.message
    
    async def test_update_shopify_product_success(self, shopify_service):
        """Test successful product update."""
        store_id = uuid4()
        product_id = 12345
        product_data = {"title": "Updated Product"}
        
        request = ProductManagementRequest(
            store_id=store_id,
            operation="update",
            product_id=product_id,
            product_data=product_data
        )
        
        # Mock store info
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        # Mock product service response
        mock_response = {
            "success": True,
            "message": "Product updated successfully",
            "data": {"shopify_product_id": product_id}
        }
        
        with patch.object(shopify_service, '_get_store_info', return_value=mock_store):
            with patch.object(shopify_service.product_service, 'update_shopify_product', return_value=mock_response):
                result = await shopify_service.update_shopify_product(request)
                
                assert result.success is True
                assert result.data["shopify_product_id"] == product_id
    
    async def test_get_shopify_product_success(self, shopify_service):
        """Test successful product retrieval."""
        store_id = uuid4()
        product_id = 12345
        
        request = ProductManagementRequest(
            store_id=store_id,
            operation="get",
            product_id=product_id,
            product_data={}
        )
        
        # Mock store info
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        # Mock product service response
        mock_response = {
            "success": True,
            "message": "Product retrieved successfully",
            "data": {
                "shopify_product_id": product_id,
                "title": "Test Product"
            }
        }
        
        with patch.object(shopify_service, '_get_store_info', return_value=mock_store):
            with patch.object(shopify_service.product_service, 'get_shopify_product', return_value=mock_response):
                result = await shopify_service.get_shopify_product(request)
                
                assert result.success is True
                assert result.data["shopify_product_id"] == product_id
    
    async def test_delete_shopify_product_success(self, shopify_service):
        """Test successful product deletion."""
        store_id = uuid4()
        product_id = 12345
        
        request = ProductManagementRequest(
            store_id=store_id,
            operation="delete",
            product_id=product_id,
            product_data={}
        )
        
        # Mock store info
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        # Mock product service response
        mock_response = {
            "success": True,
            "message": "Product deleted successfully",
            "data": {"shopify_product_id": product_id}
        }
        
        with patch.object(shopify_service, '_get_store_info', return_value=mock_store):
            with patch.object(shopify_service.product_service, 'delete_shopify_product', return_value=mock_response):
                result = await shopify_service.delete_shopify_product(request)
                
                assert result.success is True
                assert result.data["shopify_product_id"] == product_id
    
    async def test_process_shopify_orders_success(self, shopify_service):
        """Test successful order processing."""
        store_id = uuid4()
        order_id = 12345
        order_data = {"status": "fulfilled"}
        
        request = OrderProcessingRequest(
            store_id=store_id,
            operation="update",
            order_data=order_data,
            order_id=order_id
        )
        
        # Mock store info
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        # Mock order service response
        mock_response = {
            "success": True,
            "message": "Order processed successfully",
            "data": {"shopify_order_id": order_id}
        }
        
        with patch.object(shopify_service, '_get_store_info', return_value=mock_store):
            with patch.object(shopify_service.order_service, 'update_shopify_order', return_value=mock_response):
                result = await shopify_service.process_shopify_orders(request)
                
                assert result.success is True
                assert result.data["shopify_order_id"] == order_id
    
    async def test_manage_shopify_customers_success(self, shopify_service):
        """Test successful customer management."""
        store_id = uuid4()
        customer_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com"
        }
        
        request = CustomerManagementRequest(
            store_id=store_id,
            operation="create",
            customer_data=customer_data
        )
        
        # Mock store info
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        # Mock customer service response
        mock_response = {
            "success": True,
            "message": "Customer managed successfully",
            "data": {
                "shopify_customer_id": 12345,
                "email": "john.doe@example.com"
            }
        }
        
        with patch.object(shopify_service, '_get_store_info', return_value=mock_store):
            with patch.object(shopify_service.customer_service, 'create_shopify_customer', return_value=mock_response):
                result = await shopify_service.manage_shopify_customers(request)
                
                assert result.success is True
                assert result.data["email"] == "john.doe@example.com"
    
    async def test_sync_shopify_inventory_success(self, shopify_service):
        """Test successful inventory sync."""
        store_id = uuid4()
        inventory_data = {"product_ids": [12345, 67890]}
        
        request = InventoryManagementRequest(
            store_id=store_id,
            operation="sync",
            inventory_data=inventory_data
        )
        
        # Mock store info
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        # Mock inventory service response
        mock_response = {
            "success": True,
            "message": "Inventory synced successfully",
            "data": {"total_items": 2}
        }
        
        with patch.object(shopify_service, '_get_store_info', return_value=mock_store):
            with patch.object(shopify_service.inventory_service, 'sync_shopify_inventory', return_value=mock_response):
                result = await shopify_service.sync_shopify_inventory(request)
                
                assert result.success is True
                assert result.data["total_items"] == 2
    
    async def test_setup_shopify_webhooks_success(self, shopify_service):
        """Test successful webhook setup."""
        store_id = uuid4()
        webhook_data = {
            "topic": "orders/create",
            "address": "https://example.com/webhook"
        }
        
        request = WebhookManagementRequest(
            store_id=store_id,
            operation="create",
            webhook_data=webhook_data
        )
        
        # Mock store info
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        # Mock webhook service response
        mock_response = {
            "success": True,
            "message": "Webhook setup successfully",
            "data": {"webhook_id": 12345}
        }
        
        with patch.object(shopify_service, '_get_store_info', return_value=mock_store):
            with patch.object(shopify_service.webhook_service, 'create_shopify_webhook', return_value=mock_response):
                result = await shopify_service.setup_shopify_webhooks(request)
                
                assert result.success is True
                assert result.data["webhook_id"] == 12345
    
    async def test_query_shopify_data_success(self, shopify_service):
        """Test successful data query."""
        query = "SELECT * FROM shopify_products LIMIT 10"
        
        request = ShopifyQueryRequest(
            query=query,
            limit=10,
            offset=0
        )
        
        # Mock data access response
        mock_response = {
            "query": query,
            "results": [{"id": 1, "title": "Product 1"}],
            "row_count": 1,
            "execution_time": 0.045,
            "error": None
        }
        
        with patch.object(shopify_service.shopify_data_access, 'execute_query', return_value=mock_response):
            result = await shopify_service.query_shopify_data(request)
            
            assert result.row_count == 1
            assert len(result.results) == 1
    
    async def test_sync_shopify_metrics_success(self, shopify_service):
        """Test successful metrics sync."""
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 1, 31)
        
        request = ShopifyMetricsRequest(
            start_date=start_date,
            end_date=end_date,
            metric_types=["sales"],
            aggregation_level="daily"
        )
        
        # Mock analytics data access response
        mock_response = {
            "metrics": [{"metric": "sales", "value": 1000}],
            "time_range": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "aggregation_level": "daily",
            "total_metrics": 1
        }
        
        with patch.object(shopify_service.analytics_data_access, 'get_shopify_metrics', return_value=mock_response):
            result = await shopify_service.sync_shopify_metrics(request)
            
            assert result.store_name == "Shopify Store"
            assert result.metrics["total_metrics"] == 1
    
    async def test_process_shopify_analytics_success(self, shopify_service):
        """Test successful analytics processing."""
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 1, 31)
        
        request = ShopifyAnalyticsRequest(
            analysis_type="sales_trends",
            start_date=start_date,
            end_date=end_date,
            analysis_config={},
            include_forecast=False
        )
        
        # Mock analytics data access response
        mock_response = {
            "analysis_type": "sales_trends",
            "analytics": [{"date": "2024-01-01", "revenue": 1000}],
            "time_range": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "total_records": 1
        }
        
        with patch.object(shopify_service.analytics_data_access, 'get_shopify_analytics', return_value=mock_response):
            result = await shopify_service.process_shopify_analytics(request)
            
            assert result.analysis_type == "sales_trends"
            assert len(result.insights) > 0
    
    async def test_get_health_status_success(self, shopify_service):
        """Test successful health status retrieval."""
        # Mock database health check
        mock_db_health = {
            "overall_status": "healthy",
            "components": {
                "postgres": {"status": "healthy"},
                "clickhouse": {"status": "healthy"}
            }
        }
        
        with patch.object(shopify_service.db_manager, 'health_check', return_value=mock_db_health):
            result = await shopify_service.get_health_status()
            
            assert result.overall_status == "healthy"
            assert "components" in result
    
    async def test_get_metrics_summary_success(self, shopify_service):
        """Test successful metrics summary retrieval."""
        result = await shopify_service.get_metrics_summary(60)
        
        assert "system_metrics" in result
        assert "shopify_metrics" in result
        assert "business_metrics" in result
    
    async def test_generate_analytics_insights(self, shopify_service):
        """Test analytics insights generation."""
        analytics = {
            "analytics": [
                {"daily_revenue": 1000},
                {"daily_revenue": 1500}
            ]
        }
        
        insights = shopify_service._generate_analytics_insights(analytics, "sales_trends")
        
        assert len(insights) > 0
        assert any("performance" in insight.lower() for insight in insights)
    
    async def test_generate_analytics_recommendations(self, shopify_service):
        """Test analytics recommendations generation."""
        analytics = {"analytics": []}
        
        recommendations = shopify_service._generate_analytics_recommendations(analytics, "sales_trends")
        
        assert len(recommendations) > 0
        assert any("monitor" in rec.lower() for rec in recommendations)
    
    async def test_get_store_info_success(self, shopify_service):
        """Test successful store info retrieval."""
        store_id = uuid4()
        
        # Mock store data
        mock_store = MagicMock()
        mock_store.store_domain = "test-store.myshopify.com"
        mock_store.access_token = "test-token"
        
        with patch.object(shopify_service.shopify_data_access, 'get_shopify_store', return_value=mock_store):
            result = await shopify_service._get_store_info(store_id)
            
            assert result is not None
            assert result.store_domain == "test-store.myshopify.com"
    
    async def test_get_store_info_not_found(self, shopify_service):
        """Test store info retrieval when store not found."""
        store_id = uuid4()
        
        with patch.object(shopify_service.shopify_data_access, 'get_shopify_store', return_value=None):
            result = await shopify_service._get_store_info(store_id)
            
            assert result is None
