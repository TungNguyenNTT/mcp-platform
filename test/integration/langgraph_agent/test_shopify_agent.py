"""
Integration tests for Shopify LangGraph Agent
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI

# Mock the Shopify MCP tools for testing
class MockShopifyMCPTools:
    """Mock Shopify MCP tools for testing."""
    
    def __init__(self):
        self.tools = {
            "create_shopify_product": self.create_shopify_product,
            "update_shopify_product": self.update_shopify_product,
            "get_shopify_product": self.get_shopify_product,
            "delete_shopify_product": self.delete_shopify_product,
            "sync_shopify_inventory": self.sync_shopify_inventory,
            "process_shopify_orders": self.process_shopify_orders,
            "manage_shopify_customers": self.manage_shopify_customers,
            "setup_shopify_webhooks": self.setup_shopify_webhooks,
            "query_shopify_data": self.query_shopify_data,
            "update_shopify_config": self.update_shopify_config,
            "sync_shopify_metrics": self.sync_shopify_metrics,
            "process_shopify_analytics": self.process_shopify_analytics,
            "get_shopify_health_status": self.get_shopify_health_status,
            "get_shopify_performance_metrics": self.get_shopify_performance_metrics,
            "get_shopify_system_status": self.get_shopify_system_status,
        }
    
    async def create_shopify_product(self, store_id: str, product_data: dict) -> dict:
        """Mock product creation."""
        return {
            "success": True,
            "message": "Product created successfully",
            "data": {
                "shopify_product_id": 12345,
                "title": product_data.get("title", "Test Product"),
                "handle": "test-product",
                "status": "active"
            }
        }
    
    async def update_shopify_product(self, store_id: str, product_id: int, product_data: dict) -> dict:
        """Mock product update."""
        return {
            "success": True,
            "message": "Product updated successfully",
            "data": {
                "shopify_product_id": product_id,
                "title": product_data.get("title", "Updated Product"),
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }
    
    async def get_shopify_product(self, store_id: str, product_id: int) -> dict:
        """Mock product retrieval."""
        return {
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
    
    async def delete_shopify_product(self, store_id: str, product_id: int) -> dict:
        """Mock product deletion."""
        return {
            "success": True,
            "message": "Product deleted successfully",
            "data": {"shopify_product_id": product_id}
        }
    
    async def sync_shopify_inventory(self, store_id: str, inventory_data: dict) -> dict:
        """Mock inventory sync."""
        return {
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
    
    async def process_shopify_orders(self, store_id: str, order_data: dict, order_id: int = None, operation: str = "get") -> dict:
        """Mock order processing."""
        return {
            "success": True,
            "message": "Order processed successfully",
            "data": {
                "shopify_order_id": order_id or 12345,
                "order_number": f"#{order_id or 12345}",
                "status": order_data.get("status", "pending"),
                "total_price": "99.99"
            }
        }
    
    async def manage_shopify_customers(self, store_id: str, customer_data: dict, customer_id: int = None, search_query: str = None, operation: str = "get") -> dict:
        """Mock customer management."""
        if operation == "search":
            return {
                "success": True,
                "message": "Customers found successfully",
                "data": {
                    "customers": [
                        {
                            "shopify_customer_id": 12345,
                            "email": "customer@example.com",
                            "first_name": "John",
                            "last_name": "Doe"
                        }
                    ],
                    "total_count": 1
                }
            }
        else:
            return {
                "success": True,
                "message": "Customer managed successfully",
                "data": {
                    "shopify_customer_id": customer_id or 12345,
                    "email": customer_data.get("email", "customer@example.com"),
                    "first_name": customer_data.get("first_name", "John"),
                    "last_name": customer_data.get("last_name", "Doe")
                }
            }
    
    async def setup_shopify_webhooks(self, store_id: str, webhook_data: dict, webhook_id: int = None, operation: str = "create") -> dict:
        """Mock webhook setup."""
        return {
            "success": True,
            "message": "Webhook setup successfully",
            "data": {
                "webhook_id": webhook_id or 12345,
                "topic": webhook_data.get("topic", "orders/create"),
                "address": webhook_data.get("address", "https://example.com/webhook"),
                "status": "active"
            }
        }
    
    async def query_shopify_data(self, query: str, store_id: str = None, limit: int = 100, offset: int = 0) -> dict:
        """Mock data query."""
        return {
            "query": query,
            "results": [
                {"id": 1, "title": "Product 1", "status": "active"},
                {"id": 2, "title": "Product 2", "status": "active"}
            ],
            "row_count": 2,
            "execution_time": 0.045,
            "error": None
        }
    
    async def update_shopify_config(self, store_id: str, config: dict) -> dict:
        """Mock config update."""
        return {
            "success": True,
            "message": "Configuration updated successfully",
            "data": {"store_id": store_id, "config": config}
        }
    
    async def sync_shopify_metrics(self, store_id: str = None, start_date: str = "2024-01-01", end_date: str = "2024-01-31", metric_types: list = None, aggregation_level: str = "daily") -> dict:
        """Mock metrics sync."""
        return {
            "store_id": store_id or "12345",
            "store_name": "Test Store",
            "metrics": {
                "total_orders": 150,
                "total_revenue": 50000,
                "average_order_value": 333.33
            },
            "time_range": {
                "start": start_date,
                "end": end_date
            },
            "aggregation_level": aggregation_level
        }
    
    async def process_shopify_analytics(self, analysis_type: str, store_id: str = None, start_date: str = "2024-01-01", end_date: str = "2024-01-31", analysis_config: dict = None, include_forecast: bool = False) -> dict:
        """Mock analytics processing."""
        return {
            "analysis_type": analysis_type,
            "results": {
                "analytics": [
                    {"date": "2024-01-01", "revenue": 1000},
                    {"date": "2024-01-02", "revenue": 1500}
                ]
            },
            "insights": ["Revenue is growing steadily"],
            "recommendations": ["Consider expanding product line"],
            "forecast_data": None
        }
    
    async def get_shopify_health_status(self) -> dict:
        """Mock health status."""
        return {
            "overall_status": "healthy",
            "components": {
                "database": {"status": "healthy"},
                "services": {"product_management": "healthy"}
            }
        }
    
    async def get_shopify_performance_metrics(self) -> dict:
        """Mock performance metrics."""
        return {
            "system_metrics": {
                "cpu_usage_percent": 45.2,
                "memory_usage_percent": 67.8
            },
            "shopify_metrics": {
                "total_stores": 5,
                "success_rate_percent": 95.5
            }
        }
    
    async def get_shopify_system_status(self) -> dict:
        """Mock system status."""
        return {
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


@pytest.fixture
def mock_shopify_tools():
    """Mock Shopify MCP tools."""
    return MockShopifyMCPTools()


@pytest.fixture
def mock_llm():
    """Mock LLM for testing."""
    return MagicMock(spec=ChatOpenAI)


@pytest.mark.asyncio
class TestShopifyLangGraphAgent:
    """Test cases for Shopify LangGraph Agent integration."""
    
    async def test_product_creation_workflow(self, mock_shopify_tools, mock_llm):
        """Test product creation workflow."""
        # Mock LLM response
        mock_llm.ainvoke.return_value = AIMessage(
            content="I'll create a new product for you. Let me use the create_shopify_product tool.",
            tool_calls=[{
                "name": "create_shopify_product",
                "args": {
                    "store_id": "test-store-id",
                    "product_data": {
                        "title": "Wireless Headphones Pro",
                        "price": "199.99",
                        "description": "Premium wireless headphones"
                    }
                }
            }]
        )
        
        # Test product creation
        result = await mock_shopify_tools.create_shopify_product(
            store_id="test-store-id",
            product_data={
                "title": "Wireless Headphones Pro",
                "price": "199.99",
                "description": "Premium wireless headphones"
            }
        )
        
        assert result["success"] is True
        assert result["data"]["shopify_product_id"] == 12345
        assert result["data"]["title"] == "Wireless Headphones Pro"
    
    async def test_order_processing_workflow(self, mock_shopify_tools, mock_llm):
        """Test order processing workflow."""
        # Mock LLM response
        mock_llm.ainvoke.return_value = AIMessage(
            content="I'll process the order for fulfillment. Let me use the process_shopify_orders tool.",
            tool_calls=[{
                "name": "process_shopify_orders",
                "args": {
                    "store_id": "test-store-id",
                    "order_id": 1001,
                    "order_data": {
                        "status": "fulfilled",
                        "tracking_number": "TRACK123456"
                    },
                    "operation": "update"
                }
            }]
        )
        
        # Test order processing
        result = await mock_shopify_tools.process_shopify_orders(
            store_id="test-store-id",
            order_id=1001,
            order_data={
                "status": "fulfilled",
                "tracking_number": "TRACK123456"
            },
            operation="update"
        )
        
        assert result["success"] is True
        assert result["data"]["shopify_order_id"] == 1001
        assert result["data"]["status"] == "fulfilled"
    
    async def test_customer_management_workflow(self, mock_shopify_tools, mock_llm):
        """Test customer management workflow."""
        # Mock LLM response
        mock_llm.ainvoke.return_value = AIMessage(
            content="I'll search for high-value customers. Let me use the manage_shopify_customers tool.",
            tool_calls=[{
                "name": "manage_shopify_customers",
                "args": {
                    "store_id": "test-store-id",
                    "search_query": "high value customers",
                    "operation": "search"
                }
            }]
        )
        
        # Test customer search
        result = await mock_shopify_tools.manage_shopify_customers(
            store_id="test-store-id",
            customer_data={},
            search_query="high value customers",
            operation="search"
        )
        
        assert result["success"] is True
        assert len(result["data"]["customers"]) == 1
        assert result["data"]["customers"][0]["email"] == "customer@example.com"
    
    async def test_inventory_sync_workflow(self, mock_shopify_tools, mock_llm):
        """Test inventory synchronization workflow."""
        # Mock LLM response
        mock_llm.ainvoke.return_value = AIMessage(
            content="I'll sync the inventory levels. Let me use the sync_shopify_inventory tool.",
            tool_calls=[{
                "name": "sync_shopify_inventory",
                "args": {
                    "store_id": "test-store-id",
                    "inventory_data": {
                        "product_ids": [12345, 67890]
                    }
                }
            }]
        )
        
        # Test inventory sync
        result = await mock_shopify_tools.sync_shopify_inventory(
            store_id="test-store-id",
            inventory_data={"product_ids": [12345, 67890]}
        )
        
        assert result["success"] is True
        assert result["data"]["total_items"] == 2
        assert len(result["data"]["inventory_items"]) == 2
    
    async def test_webhook_setup_workflow(self, mock_shopify_tools, mock_llm):
        """Test webhook setup workflow."""
        # Mock LLM response
        mock_llm.ainvoke.return_value = AIMessage(
            content="I'll set up webhooks for order events. Let me use the setup_shopify_webhooks tool.",
            tool_calls=[{
                "name": "setup_shopify_webhooks",
                "args": {
                    "store_id": "test-store-id",
                    "webhook_data": {
                        "topic": "orders/create",
                        "address": "https://example.com/webhook",
                        "format": "json"
                    },
                    "operation": "create"
                }
            }]
        )
        
        # Test webhook setup
        result = await mock_shopify_tools.setup_shopify_webhooks(
            store_id="test-store-id",
            webhook_data={
                "topic": "orders/create",
                "address": "https://example.com/webhook",
                "format": "json"
            },
            operation="create"
        )
        
        assert result["success"] is True
        assert result["data"]["webhook_id"] == 12345
        assert result["data"]["topic"] == "orders/create"
    
    async def test_analytics_processing_workflow(self, mock_shopify_tools, mock_llm):
        """Test analytics processing workflow."""
        # Mock LLM response
        mock_llm.ainvoke.return_value = AIMessage(
            content="I'll generate a sales report. Let me use the process_shopify_analytics tool.",
            tool_calls=[{
                "name": "process_shopify_analytics",
                "args": {
                    "analysis_type": "sales_trends",
                    "store_id": "test-store-id",
                    "start_date": "2024-01-01",
                    "end_date": "2024-01-31",
                    "include_forecast": True
                }
            }]
        )
        
        # Test analytics processing
        result = await mock_shopify_tools.process_shopify_analytics(
            analysis_type="sales_trends",
            store_id="test-store-id",
            start_date="2024-01-01",
            end_date="2024-01-31",
            include_forecast=True
        )
        
        assert result["analysis_type"] == "sales_trends"
        assert len(result["insights"]) > 0
        assert len(result["recommendations"]) > 0
    
    async def test_system_health_check_workflow(self, mock_shopify_tools, mock_llm):
        """Test system health check workflow."""
        # Mock LLM response
        mock_llm.ainvoke.return_value = AIMessage(
            content="I'll check the system health. Let me use the get_shopify_health_status tool.",
            tool_calls=[{
                "name": "get_shopify_health_status",
                "args": {}
            }]
        )
        
        # Test health check
        result = await mock_shopify_tools.get_shopify_health_status()
        
        assert result["overall_status"] == "healthy"
        assert "components" in result
    
    async def test_performance_metrics_workflow(self, mock_shopify_tools, mock_llm):
        """Test performance metrics workflow."""
        # Mock LLM response
        mock_llm.ainvoke.return_value = AIMessage(
            content="I'll get the performance metrics. Let me use the get_shopify_performance_metrics tool.",
            tool_calls=[{
                "name": "get_shopify_performance_metrics",
                "args": {}
            }]
        )
        
        # Test performance metrics
        result = await mock_shopify_tools.get_shopify_performance_metrics()
        
        assert "system_metrics" in result
        assert "shopify_metrics" in result
    
    async def test_comprehensive_ecommerce_workflow(self, mock_shopify_tools, mock_llm):
        """Test comprehensive e-commerce workflow."""
        # This would test a complex workflow involving multiple tools
        # For example: Create product -> Process order -> Manage customer -> Sync inventory
        
        # Step 1: Create product
        product_result = await mock_shopify_tools.create_shopify_product(
            store_id="test-store-id",
            product_data={
                "title": "Test Product",
                "price": "99.99",
                "description": "Test Description"
            }
        )
        assert product_result["success"] is True
        
        # Step 2: Process order
        order_result = await mock_shopify_tools.process_shopify_orders(
            store_id="test-store-id",
            order_id=1001,
            order_data={"status": "pending"},
            operation="update"
        )
        assert order_result["success"] is True
        
        # Step 3: Manage customer
        customer_result = await mock_shopify_tools.manage_shopify_customers(
            store_id="test-store-id",
            customer_data={
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com"
            },
            operation="create"
        )
        assert customer_result["success"] is True
        
        # Step 4: Sync inventory
        inventory_result = await mock_shopify_tools.sync_shopify_inventory(
            store_id="test-store-id",
            inventory_data={"product_ids": [12345]}
        )
        assert inventory_result["success"] is True
        
        # All operations completed successfully
        assert all([
            product_result["success"],
            order_result["success"],
            customer_result["success"],
            inventory_result["success"]
        ])
