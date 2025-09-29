"""
Tests for Shopify MCP Server
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from bases.mcp.shopify.core import ShopifyMCPServer
from components.mcp.shopify.database import DatabaseManager, DatabaseConfig
from components.mcp.shopify.models import (
    ProductManagementRequest,
    OrderProcessingRequest,
    CustomerManagementRequest,
    InventoryManagementRequest,
    WebhookManagementRequest,
)


@pytest.fixture
def mock_db_manager():
    """Mock database manager for testing."""
    return MagicMock(spec=DatabaseManager)


@pytest.fixture
def shopify_mcp_server(mock_db_manager):
    """Create Shopify MCP server instance for testing."""
    return ShopifyMCPServer(db_manager=mock_db_manager)


@pytest.mark.asyncio
class TestShopifyMCPServer:
    """Test cases for Shopify MCP Server."""
    
    async def test_server_initialization(self, shopify_mcp_server):
        """Test server initialization."""
        assert shopify_mcp_server.name == "Shopify MCP Server"
        assert shopify_mcp_server.db_manager is not None
        assert shopify_mcp_server.service is not None
    
    async def test_create_shopify_product_success(self, shopify_mcp_server):
        """Test successful product creation."""
        store_id = str(uuid4())
        product_data = {
            "title": "Test Product",
            "description": "Test Description",
            "price": "19.99",
            "sku": "TEST-001"
        }
        
        # Mock the service response
        mock_response = {
            "success": True,
            "message": "Product created successfully",
            "data": {
                "shopify_product_id": 12345,
                "title": "Test Product",
                "handle": "test-product",
                "status": "active"
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'create_shopify_product', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["create_shopify_product"](
                store_id=store_id,
                product_data=product_data
            )
            
            assert result["success"] is True
            assert result["data"]["shopify_product_id"] == 12345
            assert result["data"]["title"] == "Test Product"
    
    async def test_create_shopify_product_failure(self, shopify_mcp_server):
        """Test product creation failure."""
        store_id = str(uuid4())
        product_data = {
            "title": "Test Product",
            "description": "Test Description"
        }
        
        # Mock the service response
        mock_response = {
            "success": False,
            "message": "Failed to create product",
            "errors": ["Invalid product data"]
        }
        
        with patch.object(shopify_mcp_server.service, 'create_shopify_product', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["create_shopify_product"](
                store_id=store_id,
                product_data=product_data
            )
            
            assert result["success"] is False
            assert "Failed to create product" in result["message"]
    
    async def test_update_shopify_product_success(self, shopify_mcp_server):
        """Test successful product update."""
        store_id = str(uuid4())
        product_id = 12345
        product_data = {
            "title": "Updated Product",
            "price": "29.99"
        }
        
        # Mock the service response
        mock_response = {
            "success": True,
            "message": "Product updated successfully",
            "data": {
                "shopify_product_id": product_id,
                "title": "Updated Product",
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'update_shopify_product', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["update_shopify_product"](
                store_id=store_id,
                product_id=product_id,
                product_data=product_data
            )
            
            assert result["success"] is True
            assert result["data"]["shopify_product_id"] == product_id
            assert result["data"]["title"] == "Updated Product"
    
    async def test_get_shopify_product_success(self, shopify_mcp_server):
        """Test successful product retrieval."""
        store_id = str(uuid4())
        product_id = 12345
        
        # Mock the service response
        mock_response = {
            "success": True,
            "message": "Product retrieved successfully",
            "data": {
                "shopify_product_id": product_id,
                "title": "Test Product",
                "description": "Test Description",
                "price": "19.99",
                "status": "active"
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'get_shopify_product', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["get_shopify_product"](
                store_id=store_id,
                product_id=product_id
            )
            
            assert result["success"] is True
            assert result["data"]["shopify_product_id"] == product_id
            assert result["data"]["title"] == "Test Product"
    
    async def test_delete_shopify_product_success(self, shopify_mcp_server):
        """Test successful product deletion."""
        store_id = str(uuid4())
        product_id = 12345
        
        # Mock the service response
        mock_response = {
            "success": True,
            "message": "Product deleted successfully",
            "data": {"shopify_product_id": product_id}
        }
        
        with patch.object(shopify_mcp_server.service, 'delete_shopify_product', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["delete_shopify_product"](
                store_id=store_id,
                product_id=product_id
            )
            
            assert result["success"] is True
            assert result["data"]["shopify_product_id"] == product_id
    
    async def test_sync_shopify_inventory_success(self, shopify_mcp_server):
        """Test successful inventory sync."""
        store_id = str(uuid4())
        inventory_data = {
            "product_ids": [12345, 67890]
        }
        
        # Mock the service response
        mock_response = {
            "success": True,
            "message": "Inventory synced successfully",
            "data": {
                "inventory_items": [
                    {"product_id": 12345, "available": 100},
                    {"product_id": 67890, "available": 50}
                ],
                "total_items": 2
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'sync_shopify_inventory', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["sync_shopify_inventory"](
                store_id=store_id,
                inventory_data=inventory_data
            )
            
            assert result["success"] is True
            assert result["data"]["total_items"] == 2
    
    async def test_process_shopify_orders_success(self, shopify_mcp_server):
        """Test successful order processing."""
        store_id = str(uuid4())
        order_id = 12345
        order_data = {
            "status": "fulfilled",
            "tracking_number": "TRACK123"
        }
        
        # Mock the service response
        mock_response = {
            "success": True,
            "message": "Order processed successfully",
            "data": {
                "shopify_order_id": order_id,
                "status": "fulfilled",
                "tracking_number": "TRACK123"
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'process_shopify_orders', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["process_shopify_orders"](
                store_id=store_id,
                order_data=order_data,
                order_id=order_id,
                operation="update"
            )
            
            assert result["success"] is True
            assert result["data"]["shopify_order_id"] == order_id
    
    async def test_manage_shopify_customers_success(self, shopify_mcp_server):
        """Test successful customer management."""
        store_id = str(uuid4())
        customer_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com"
        }
        
        # Mock the service response
        mock_response = {
            "success": True,
            "message": "Customer managed successfully",
            "data": {
                "shopify_customer_id": 12345,
                "email": "john.doe@example.com",
                "first_name": "John",
                "last_name": "Doe"
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'manage_shopify_customers', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["manage_shopify_customers"](
                store_id=store_id,
                customer_data=customer_data,
                operation="create"
            )
            
            assert result["success"] is True
            assert result["data"]["email"] == "john.doe@example.com"
    
    async def test_setup_shopify_webhooks_success(self, shopify_mcp_server):
        """Test successful webhook setup."""
        store_id = str(uuid4())
        webhook_data = {
            "topic": "orders/create",
            "address": "https://example.com/webhook",
            "format": "json"
        }
        
        # Mock the service response
        mock_response = {
            "success": True,
            "message": "Webhook setup successfully",
            "data": {
                "webhook_id": 12345,
                "topic": "orders/create",
                "address": "https://example.com/webhook",
                "status": "active"
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'setup_shopify_webhooks', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["setup_shopify_webhooks"](
                store_id=store_id,
                webhook_data=webhook_data
            )
            
            assert result["success"] is True
            assert result["data"]["webhook_id"] == 12345
    
    async def test_query_shopify_data_success(self, shopify_mcp_server):
        """Test successful data query."""
        query = "SELECT * FROM shopify_products LIMIT 10"
        
        # Mock the service response
        mock_response = {
            "query": query,
            "results": [
                {"id": 1, "title": "Product 1"},
                {"id": 2, "title": "Product 2"}
            ],
            "row_count": 2,
            "execution_time": 0.045,
            "error": None
        }
        
        with patch.object(shopify_mcp_server.service, 'query_shopify_data', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["query_shopify_data"](
                query=query
            )
            
            assert result["row_count"] == 2
            assert len(result["results"]) == 2
    
    async def test_sync_shopify_metrics_success(self, shopify_mcp_server):
        """Test successful metrics sync."""
        start_date = "2024-01-01"
        end_date = "2024-01-31"
        
        # Mock the service response
        mock_response = {
            "store_id": "12345",
            "store_name": "Test Store",
            "metrics": {
                "total_orders": 150,
                "total_revenue": 50000
            },
            "time_range": {
                "start": "2024-01-01T00:00:00Z",
                "end": "2024-01-31T23:59:59Z"
            },
            "aggregation_level": "daily"
        }
        
        with patch.object(shopify_mcp_server.service, 'sync_shopify_metrics', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["sync_shopify_metrics"](
                start_date=start_date,
                end_date=end_date
            )
            
            assert result["store_name"] == "Test Store"
            assert result["metrics"]["total_orders"] == 150
    
    async def test_process_shopify_analytics_success(self, shopify_mcp_server):
        """Test successful analytics processing."""
        analysis_type = "sales_trends"
        start_date = "2024-01-01"
        end_date = "2024-01-31"
        
        # Mock the service response
        mock_response = {
            "analysis_type": analysis_type,
            "results": {
                "analytics": [
                    {"date": "2024-01-01", "revenue": 1000},
                    {"date": "2024-01-02", "revenue": 1500}
                ]
            },
            "insights": ["Revenue is growing steadily"],
            "recommendations": ["Consider expanding product line"]
        }
        
        with patch.object(shopify_mcp_server.service, 'process_shopify_analytics', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["process_shopify_analytics"](
                analysis_type=analysis_type,
                start_date=start_date,
                end_date=end_date
            )
            
            assert result["analysis_type"] == analysis_type
            assert len(result["insights"]) > 0
    
    async def test_get_shopify_health_status(self, shopify_mcp_server):
        """Test health status retrieval."""
        # Mock the service response
        mock_response = {
            "overall_status": "healthy",
            "components": {
                "database": {"status": "healthy"},
                "services": {"product_management": "healthy"}
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'get_health_status', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["get_shopify_health_status"]()
            
            assert result["overall_status"] == "healthy"
            assert "components" in result
    
    async def test_get_shopify_performance_metrics(self, shopify_mcp_server):
        """Test performance metrics retrieval."""
        # Mock the service response
        mock_response = {
            "system_metrics": {
                "cpu_usage_percent": 45.2,
                "memory_usage_percent": 67.8
            },
            "shopify_metrics": {
                "total_stores": 5,
                "success_rate_percent": 95.5
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'get_metrics_summary', return_value=mock_response):
            result = await shopify_mcp_server.mcp.tools["get_shopify_performance_metrics"]()
            
            assert "system_metrics" in result
            assert "shopify_metrics" in result
    
    async def test_get_shopify_system_status(self, shopify_mcp_server):
        """Test system status retrieval."""
        # Mock the service response
        mock_response = {
            "system_overview": {
                "name": "Shopify MCP Server",
                "status": "healthy"
            },
            "components": {
                "database": {"status": "healthy"}
            },
            "metrics": {
                "total_stores": 5
            }
        }
        
        with patch.object(shopify_mcp_server.service, 'get_health_status', return_value=mock_response):
            with patch.object(shopify_mcp_server.service, 'get_metrics_summary', return_value=mock_response):
                result = await shopify_mcp_server.mcp.tools["get_shopify_system_status"]()
                
                assert result["system_overview"]["name"] == "Shopify MCP Server"
                assert "components" in result
                assert "metrics" in result
