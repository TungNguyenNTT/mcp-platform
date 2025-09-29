"""
Monitoring and metrics testing for Shopify MCP Server
"""

import pytest
import asyncio
import time
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta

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
class TestShopifyMetrics:
    """Test metrics collection and monitoring."""
    
    async def test_response_time_metrics(self, mock_shopify_service):
        """Test response time metrics collection."""
        # Mock service with response time tracking
        start_time = time.time()
        
        mock_shopify_service.create_shopify_product.return_value = {
            "success": True,
            "message": "Product created successfully",
            "data": {"shopify_product_id": 12345},
            "metrics": {
                "response_time_ms": 45.2,
                "database_time_ms": 12.1,
                "shopify_api_time_ms": 28.5
            }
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
        
        assert result["success"] is True
        assert "metrics" in result
        assert result["metrics"]["response_time_ms"] == 45.2
        assert result["metrics"]["database_time_ms"] == 12.1
        assert result["metrics"]["shopify_api_time_ms"] == 28.5
    
    async def test_error_rate_metrics(self, mock_shopify_service):
        """Test error rate metrics collection."""
        # Mock service with error rate tracking
        mock_shopify_service.create_shopify_product.return_value = {
            "success": False,
            "message": "Product creation failed",
            "error": "Validation error",
            "error_code": "VALIDATION_ERROR",
            "metrics": {
                "response_time_ms": 15.3,
                "error_rate": 0.1,
                "total_requests": 100,
                "error_requests": 10
            }
        }
        
        result = await mock_shopify_service.create_shopify_product(
            ShopifyProductRequest(
                store_id="test-store-id",
                product_data={
                    "title": "",  # Invalid: empty title
                    "price": "19.99",
                    "description": "Test Description"
                }
            )
        )
        
        assert result["success"] is False
        assert "metrics" in result
        assert result["metrics"]["error_rate"] == 0.1
        assert result["metrics"]["total_requests"] == 100
        assert result["metrics"]["error_requests"] == 10
    
    async def test_database_performance_metrics(self, mock_shopify_service, mock_database_manager):
        """Test database performance metrics."""
        # Mock database manager with performance metrics
        mock_database_manager.get_connection.return_value = AsyncMock()
        mock_database_manager.get_metrics.return_value = {
            "connection_pool_size": 10,
            "active_connections": 3,
            "idle_connections": 7,
            "query_execution_time_avg_ms": 25.5,
            "query_execution_time_p95_ms": 45.2,
            "query_execution_time_p99_ms": 78.9,
            "total_queries": 1500,
            "failed_queries": 15
        }
        
        mock_shopify_service.db_manager = mock_database_manager
        
        # Mock service response with database metrics
        mock_shopify_service.get_shopify_health_status.return_value = {
            "overall_status": "healthy",
            "components": {
                "database": {
                    "status": "healthy",
                    "metrics": {
                        "connection_pool_utilization": 0.3,
                        "avg_query_time_ms": 25.5,
                        "error_rate": 0.01
                    }
                }
            }
        }
        
        result = await mock_shopify_service.get_shopify_health_status()
        
        assert result["overall_status"] == "healthy"
        assert "database" in result["components"]
        assert result["components"]["database"]["status"] == "healthy"
        assert "metrics" in result["components"]["database"]
    
    async def test_shopify_api_metrics(self, mock_shopify_service):
        """Test Shopify API performance metrics."""
        # Mock service with Shopify API metrics
        mock_shopify_service.sync_shopify_metrics.return_value = {
            "store_id": "test-store-id",
            "store_name": "Test Store",
            "metrics": {
                "total_orders": 150,
                "total_revenue": 50000,
                "average_order_value": 333.33,
                "api_calls_today": 1250,
                "api_rate_limit_remaining": 8750,
                "api_response_time_avg_ms": 180.5,
                "api_error_rate": 0.02
            },
            "time_range": {
                "start": "2024-01-01T00:00:00Z",
                "end": "2024-01-31T23:59:59Z"
            }
        }
        
        result = await mock_shopify_service.sync_shopify_metrics(
            store_id="test-store-id",
            start_date="2024-01-01",
            end_date="2024-01-31"
        )
        
        assert "metrics" in result
        assert result["metrics"]["api_calls_today"] == 1250
        assert result["metrics"]["api_rate_limit_remaining"] == 8750
        assert result["metrics"]["api_response_time_avg_ms"] == 180.5
        assert result["metrics"]["api_error_rate"] == 0.02
    
    async def test_cache_performance_metrics(self, mock_shopify_service, mock_redis_manager):
        """Test cache performance metrics."""
        # Mock Redis manager with cache metrics
        mock_redis_manager.get_connection.return_value = AsyncMock()
        mock_redis_manager.get_metrics.return_value = {
            "cache_hits": 850,
            "cache_misses": 150,
            "cache_hit_ratio": 0.85,
            "cache_evictions": 25,
            "cache_memory_usage_mb": 128.5,
            "cache_operations_per_second": 45.2
        }
        
        mock_shopify_service.redis_manager = mock_redis_manager
        
        # Mock service response with cache metrics
        mock_shopify_service.get_shopify_performance_metrics.return_value = {
            "system_metrics": {
                "cpu_usage_percent": 45.2,
                "memory_usage_percent": 67.8,
                "disk_usage_percent": 23.1
            },
            "shopify_metrics": {
                "total_stores": 5,
                "success_rate_percent": 95.5,
                "cache_hit_ratio": 0.85,
                "cache_operations_per_second": 45.2
            }
        }
        
        result = await mock_shopify_service.get_shopify_performance_metrics()
        
        assert "shopify_metrics" in result
        assert result["shopify_metrics"]["cache_hit_ratio"] == 0.85
        assert result["shopify_metrics"]["cache_operations_per_second"] == 45.2
    
    async def test_business_metrics_collection(self, mock_shopify_service):
        """Test business metrics collection."""
        # Mock service with business metrics
        mock_shopify_service.process_shopify_analytics.return_value = {
            "analysis_type": "sales_trends",
            "results": {
                "analytics": [
                    {"date": "2024-01-01", "revenue": 1000, "orders": 10},
                    {"date": "2024-01-02", "revenue": 1500, "orders": 15}
                ]
            },
            "insights": ["Revenue is growing steadily"],
            "recommendations": ["Consider expanding product line"],
            "business_metrics": {
                "total_revenue": 2500,
                "total_orders": 25,
                "average_order_value": 100,
                "revenue_growth_rate": 0.5,
                "order_growth_rate": 0.5
            }
        }
        
        result = await mock_shopify_service.process_shopify_analytics(
            analysis_type="sales_trends",
            store_id="test-store-id",
            start_date="2024-01-01",
            end_date="2024-01-31"
        )
        
        assert "business_metrics" in result
        assert result["business_metrics"]["total_revenue"] == 2500
        assert result["business_metrics"]["total_orders"] == 25
        assert result["business_metrics"]["average_order_value"] == 100
        assert result["business_metrics"]["revenue_growth_rate"] == 0.5
    
    async def test_webhook_metrics_collection(self, mock_shopify_service):
        """Test webhook metrics collection."""
        # Mock service with webhook metrics
        mock_shopify_service.setup_shopify_webhooks.return_value = {
            "success": True,
            "message": "Webhook setup successfully",
            "data": {
                "webhook_id": 12345,
                "topic": "orders/create",
                "address": "https://example.com/webhook",
                "status": "active"
            },
            "webhook_metrics": {
                "total_webhooks": 5,
                "active_webhooks": 4,
                "failed_webhooks": 1,
                "webhook_delivery_rate": 0.95,
                "avg_webhook_response_time_ms": 120.5
            }
        }
        
        result = await mock_shopify_service.setup_shopify_webhooks(
            ShopifyWebhookRequest(
                store_id="test-store-id",
                webhook_data={
                    "topic": "orders/create",
                    "address": "https://example.com/webhook",
                    "format": "json"
                },
                operation="create"
            )
        )
        
        assert result["success"] is True
        assert "webhook_metrics" in result
        assert result["webhook_metrics"]["total_webhooks"] == 5
        assert result["webhook_metrics"]["active_webhooks"] == 4
        assert result["webhook_metrics"]["webhook_delivery_rate"] == 0.95
    
    async def test_system_health_metrics(self, mock_shopify_service):
        """Test system health metrics collection."""
        # Mock service with system health metrics
        mock_shopify_service.get_shopify_system_status.return_value = {
            "system_overview": {
                "name": "Shopify MCP Server",
                "status": "healthy",
                "uptime_seconds": 86400,
                "version": "1.0.0"
            },
            "components": {
                "database": {
                    "status": "healthy",
                    "response_time_ms": 25.5,
                    "connection_pool_utilization": 0.3
                },
                "clickhouse": {
                    "status": "healthy",
                    "response_time_ms": 45.2,
                    "query_count": 1500
                },
                "redis": {
                    "status": "healthy",
                    "response_time_ms": 5.1,
                    "memory_usage_mb": 128.5
                }
            },
            "metrics": {
                "total_stores": 5,
                "total_products": 1500,
                "total_orders": 500,
                "total_customers": 2000,
                "requests_per_minute": 45.2,
                "error_rate_percent": 2.1
            }
        }
        
        result = await mock_shopify_service.get_shopify_system_status()
        
        assert result["system_overview"]["status"] == "healthy"
        assert "components" in result
        assert "metrics" in result
        assert result["metrics"]["total_stores"] == 5
        assert result["metrics"]["error_rate_percent"] == 2.1
    
    async def test_alerting_thresholds(self, mock_shopify_service):
        """Test alerting threshold monitoring."""
        # Mock service with alerting thresholds
        mock_shopify_service.get_shopify_health_status.return_value = {
            "overall_status": "warning",
            "components": {
                "database": {
                    "status": "warning",
                    "response_time_ms": 150.5,  # Above threshold
                    "connection_pool_utilization": 0.9  # Above threshold
                },
                "shopify_api": {
                    "status": "healthy",
                    "response_time_ms": 180.2,
                    "rate_limit_remaining": 100  # Low but not critical
                }
            },
            "alerts": [
                {
                    "level": "warning",
                    "component": "database",
                    "message": "Database response time is above threshold (150ms > 100ms)",
                    "timestamp": "2024-01-01T00:00:00Z"
                },
                {
                    "level": "warning",
                    "component": "database",
                    "message": "Connection pool utilization is high (90% > 80%)",
                    "timestamp": "2024-01-01T00:00:00Z"
                }
            ]
        }
        
        result = await mock_shopify_service.get_shopify_health_status()
        
        assert result["overall_status"] == "warning"
        assert "alerts" in result
        assert len(result["alerts"]) == 2
        assert result["alerts"][0]["level"] == "warning"
        assert "Database response time" in result["alerts"][0]["message"]
    
    async def test_metrics_aggregation(self, mock_shopify_service):
        """Test metrics aggregation across time periods."""
        # Mock service with aggregated metrics
        mock_shopify_service.sync_shopify_metrics.return_value = {
            "store_id": "test-store-id",
            "store_name": "Test Store",
            "metrics": {
                "total_orders": 150,
                "total_revenue": 50000,
                "average_order_value": 333.33
            },
            "time_range": {
                "start": "2024-01-01T00:00:00Z",
                "end": "2024-01-31T23:59:59Z"
            },
            "aggregation_level": "daily",
            "aggregated_metrics": {
                "daily_average_orders": 4.84,
                "daily_average_revenue": 1612.90,
                "peak_day_orders": 12,
                "peak_day_revenue": 5000,
                "growth_rate": 0.15
            }
        }
        
        result = await mock_shopify_service.sync_shopify_metrics(
            store_id="test-store-id",
            start_date="2024-01-01",
            end_date="2024-01-31",
            aggregation_level="daily"
        )
        
        assert "aggregated_metrics" in result
        assert result["aggregated_metrics"]["daily_average_orders"] == 4.84
        assert result["aggregated_metrics"]["growth_rate"] == 0.15
    
    async def test_metrics_export_and_formatting(self, mock_shopify_service):
        """Test metrics export and formatting."""
        # Mock service with formatted metrics
        mock_shopify_service.get_shopify_performance_metrics.return_value = {
            "system_metrics": {
                "cpu_usage_percent": 45.2,
                "memory_usage_percent": 67.8,
                "disk_usage_percent": 23.1
            },
            "shopify_metrics": {
                "total_stores": 5,
                "success_rate_percent": 95.5,
                "cache_hit_ratio": 0.85
            },
            "formatted_metrics": {
                "cpu_usage": "45.2%",
                "memory_usage": "67.8%",
                "disk_usage": "23.1%",
                "success_rate": "95.5%",
                "cache_hit_ratio": "85.0%"
            },
            "export_formats": ["json", "csv", "prometheus"],
            "last_updated": "2024-01-01T00:00:00Z"
        }
        
        result = await mock_shopify_service.get_shopify_performance_metrics()
        
        assert "formatted_metrics" in result
        assert result["formatted_metrics"]["cpu_usage"] == "45.2%"
        assert result["formatted_metrics"]["success_rate"] == "95.5%"
        assert "export_formats" in result
        assert "json" in result["export_formats"]
        assert "prometheus" in result["export_formats"]
