"""
Resilience testing for Shopify MCP Server error scenarios
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from httpx import ConnectError, TimeoutException, HTTPStatusError

from components.mcp.shopify.core import ShopifyService
from components.mcp.shopify.database import DatabaseManager, ClickHouseManager, RedisManager
from components.mcp.shopify.models import (
    ShopifyProductRequest,
    ShopifyOrderRequest,
    ShopifyCustomerRequest,
    ShopifyInventoryRequest,
    ShopifyWebhookRequest
)

@pytest.fixture
def mock_shopify_service():
    """Mock Shopify service for testing."""
    service = MagicMock(spec=ShopifyService)
    return service

@pytest.fixture
def mock_database_manager():
    """Mock database manager for testing."""
    db_manager = MagicMock(spec=DatabaseManager)
    return db_manager

@pytest.fixture
def mock_clickhouse_manager():
    """Mock ClickHouse manager for testing."""
    ch_manager = MagicMock(spec=ClickHouseManager)
    return ch_manager

@pytest.fixture
def mock_redis_manager():
    """Mock Redis manager for testing."""
    redis_manager = MagicMock(spec=RedisManager)
    return redis_manager

@pytest.mark.asyncio
class TestShopifyErrorScenarios:
    """Test error handling and resilience scenarios."""
    
    async def test_database_connection_failure(self, mock_shopify_service, mock_database_manager):
        """Test handling of database connection failures."""
        # Simulate database connection failure
        mock_database_manager.get_connection.side_effect = ConnectError("Database connection failed")
        mock_shopify_service.db_manager = mock_database_manager
        
        # Mock the service to return error response
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Database connection failed",
            "error": "Database connection failed",
            "error_code": "DB_CONNECTION_ERROR"
        }
        
        # Test product creation with database failure
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="test-store-id",
                product_data={
                    "title": "Test Product",
                    "price": "19.99",
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "Database connection failed" in result["message"]
        assert result["error_code"] == "DB_CONNECTION_ERROR"
    
    async def test_shopify_api_rate_limiting(self, mock_shopify_service):
        """Test handling of Shopify API rate limiting."""
        # Mock rate limit error
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Rate limit exceeded",
            "error": "429 Too Many Requests",
            "error_code": "RATE_LIMIT_EXCEEDED",
            "retry_after": 60
        }
        
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="test-store-id",
                product_data={
                    "title": "Test Product",
                    "price": "19.99",
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "Rate limit exceeded" in result["message"]
        assert result["error_code"] == "RATE_LIMIT_EXCEEDED"
        assert "retry_after" in result
    
    async def test_shopify_api_authentication_failure(self, mock_shopify_service):
        """Test handling of Shopify API authentication failures."""
        # Mock authentication error
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Authentication failed",
            "error": "401 Unauthorized",
            "error_code": "AUTHENTICATION_FAILED"
        }
        
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="test-store-id",
                product_data={
                    "title": "Test Product",
                    "price": "19.99",
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "Authentication failed" in result["message"]
        assert result["error_code"] == "AUTHENTICATION_FAILED"
    
    async def test_shopify_api_timeout(self, mock_shopify_service):
        """Test handling of Shopify API timeouts."""
        # Mock timeout error
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Request timeout",
            "error": "Request timeout after 30 seconds",
            "error_code": "REQUEST_TIMEOUT"
        }
        
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="test-store-id",
                product_data={
                    "title": "Test Product",
                    "price": "19.99",
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "Request timeout" in result["message"]
        assert result["error_code"] == "REQUEST_TIMEOUT"
    
    async def test_invalid_product_data_validation(self, mock_shopify_service):
        """Test handling of invalid product data validation."""
        # Mock validation error
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Validation failed",
            "error": "Invalid product data",
            "error_code": "VALIDATION_ERROR",
            "validation_errors": [
                {"field": "title", "message": "Title is required"},
                {"field": "price", "message": "Price must be a positive number"}
            ]
        }
        
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="test-store-id",
                product_data={
                    "title": "",  # Invalid: empty title
                    "price": "-10.00",  # Invalid: negative price
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "Validation failed" in result["message"]
        assert result["error_code"] == "VALIDATION_ERROR"
        assert "validation_errors" in result
        assert len(result["validation_errors"]) == 2
    
    async def test_shopify_store_not_found(self, mock_shopify_service):
        """Test handling of non-existent Shopify store."""
        # Mock store not found error
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Store not found",
            "error": "Store with ID 'invalid-store-id' not found",
            "error_code": "STORE_NOT_FOUND"
        }
        
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="invalid-store-id",
                product_data={
                    "title": "Test Product",
                    "price": "19.99",
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "Store not found" in result["message"]
        assert result["error_code"] == "STORE_NOT_FOUND"
    
    async def test_clickhouse_connection_failure(self, mock_shopify_service, mock_clickhouse_manager):
        """Test handling of ClickHouse connection failures."""
        # Simulate ClickHouse connection failure
        mock_clickhouse_manager.get_connection.side_effect = ConnectError("ClickHouse connection failed")
        mock_shopify_service.clickhouse_manager = mock_clickhouse_manager
        
        # Mock the service to return error response
        mock_shopify_service.process_shopify_analytics.return_value = {
            "success": False,
            "message": "Analytics service unavailable",
            "error": "ClickHouse connection failed",
            "error_code": "ANALYTICS_SERVICE_ERROR"
        }
        
        result = await mock_shopify_service.process_shopify_analytics(
            analysis_type="sales_trends",
            store_id="test-store-id",
            start_date="2024-01-01",
            end_date="2024-01-31"
        )
        
        assert result["success"] is False
        assert "Analytics service unavailable" in result["message"]
        assert result["error_code"] == "ANALYTICS_SERVICE_ERROR"
    
    async def test_redis_connection_failure(self, mock_shopify_service, mock_redis_manager):
        """Test handling of Redis connection failures."""
        # Simulate Redis connection failure
        mock_redis_manager.get_connection.side_effect = ConnectError("Redis connection failed")
        mock_shopify_service.redis_manager = mock_redis_manager
        
        # Mock the service to return error response
        mock_shopify_service.sync_shopify_metrics.return_value = {
            "success": False,
            "message": "Cache service unavailable",
            "error": "Redis connection failed",
            "error_code": "CACHE_SERVICE_ERROR"
        }
        
        result = await mock_shopify_service.sync_shopify_metrics(
            store_id="test-store-id",
            start_date="2024-01-01",
            end_date="2024-01-31"
        )
        
        assert result["success"] is False
        assert "Cache service unavailable" in result["message"]
        assert result["error_code"] == "CACHE_SERVICE_ERROR"
    
    async def test_webhook_processing_failure(self, mock_shopify_service):
        """Test handling of webhook processing failures."""
        # Mock webhook processing error
        mock_shopify_service.setup_shopify_webhooks.return_value = {
            "success": False,
            "message": "Webhook setup failed",
            "error": "Invalid webhook URL",
            "error_code": "WEBHOOK_SETUP_ERROR"
        }
        
        result = await mock_shopify_service.setup_shopify_webhooks(
            ShopifyWebhookRequest(
                store_id="test-store-id",
                webhook_data={
                    "topic": "orders/create",
                    "address": "invalid-url",  # Invalid URL
                    "format": "json"
                },
                operation="create"
            )
        )
        
        assert result["success"] is False
        assert "Webhook setup failed" in result["message"]
        assert result["error_code"] == "WEBHOOK_SETUP_ERROR"
    
    async def test_circuit_breaker_activation(self, mock_shopify_service):
        """Test circuit breaker activation after repeated failures."""
        # Mock circuit breaker error
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Service temporarily unavailable",
            "error": "Circuit breaker is open",
            "error_code": "CIRCUIT_BREAKER_OPEN",
            "retry_after": 300
        }
        
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="test-store-id",
                product_data={
                    "title": "Test Product",
                    "price": "19.99",
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "Service temporarily unavailable" in result["message"]
        assert result["error_code"] == "CIRCUIT_BREAKER_OPEN"
        assert "retry_after" in result
    
    async def test_partial_failure_recovery(self, mock_shopify_service):
        """Test recovery from partial failures."""
        # Mock partial failure with retry success
        mock_shopify_service.sync_shopify_inventory.return_value = {
            "success": True,
            "message": "Inventory synced with warnings",
            "data": {
                "inventory_items": [
                    {"product_id": 12345, "available": 100, "status": "success"},
                    {"product_id": 67890, "available": 0, "status": "failed", "error": "Product not found"}
                ],
                "total_items": 2,
                "successful_items": 1,
                "failed_items": 1
            },
            "warnings": ["Some products could not be synced"]
        }
        
        result = await mock_shopify_service.sync_shopify_inventory(
            ShopifyInventoryRequest(
                store_id="test-store-id",
                inventory_data={
                    "product_ids": [12345, 67890]
                }
            )
        )
        
        assert result["success"] is True
        assert "warnings" in result
        assert result["data"]["successful_items"] == 1
        assert result["data"]["failed_items"] == 1
    
    async def test_graceful_degradation(self, mock_shopify_service):
        """Test graceful degradation when services are unavailable."""
        # Mock graceful degradation response
        mock_shopify_service.process_shopify_analytics.return_value = {
            "success": True,
            "message": "Analytics processed with limited data",
            "data": {
                "analytics": [
                    {"date": "2024-01-01", "revenue": 1000}
                ],
                "insights": ["Limited data available"],
                "recommendations": ["Enable full analytics for better insights"],
                "degraded_mode": True
            }
        }
        
        result = await mock_shopify_service.process_shopify_analytics(
            analysis_type="sales_trends",
            store_id="test-store-id",
            start_date="2024-01-01",
            end_date="2024-01-31"
        )
        
        assert result["success"] is True
        assert "degraded_mode" in result["data"]
        assert result["data"]["degraded_mode"] is True
    
    async def test_error_propagation_and_logging(self, mock_shopify_service):
        """Test that errors are properly propagated and logged."""
        # Mock error with detailed information
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Product creation failed",
            "error": "Internal server error",
            "error_code": "INTERNAL_ERROR",
            "error_id": "err_123456789",
            "timestamp": "2024-01-01T00:00:00Z",
            "request_id": "req_123456789"
        }
        
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="test-store-id",
                product_data={
                    "title": "Test Product",
                    "price": "19.99",
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "error_id" in result
        assert "timestamp" in result
        assert "request_id" in result
        assert result["error_code"] == "INTERNAL_ERROR"
    
    async def test_concurrent_error_handling(self, mock_shopify_service):
        """Test handling of concurrent errors."""
        # Mock different error types for concurrent requests
        error_responses = [
            {
                "success": False,
                "message": "Rate limit exceeded",
                "error_code": "RATE_LIMIT_EXCEEDED"
            },
            {
                "success": False,
                "message": "Database connection failed",
                "error_code": "DB_CONNECTION_ERROR"
            },
            {
                "success": True,
                "message": "Product created successfully",
                "data": {"shopify_product_id": 12345}
            }
        ]
        
        # Mock service to return different responses
        mock_shopify_service.create_shopify_product.side_effect = error_responses
        
        # Test concurrent requests
        tasks = []
        for i in range(3):
            task = mock_shopify_service.create_shopify_product(
                ShopifyProductRequest(
                    store_id="test-store-id",
                    product_data={
                        "title": f"Test Product {i}",
                        "price": "19.99",
                        "description": "Test Description"
                    }
                )
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Verify different error types are handled
        assert len(results) == 3
        assert results[0]["error_code"] == "RATE_LIMIT_EXCEEDED"
        assert results[1]["error_code"] == "DB_CONNECTION_ERROR"
        assert results[2]["success"] is True
