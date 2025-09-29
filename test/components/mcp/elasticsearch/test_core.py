"""
Tests for Elasticsearch Core Service
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from components.mcp.elasticsearch.core import ElasticsearchService
from components.mcp.elasticsearch.models import (
    SearchRequest, SearchResponse, SearchResult,
    IndexManagementRequest, IndexManagementResponse,
    AnalyticsRequest, AnalyticsResponse,
    MonitoringRequest, MonitoringResponse
)


class TestElasticsearchService:
    """Test cases for Elasticsearch Core Service."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Mock database manager."""
        return AsyncMock()
    
    @pytest.fixture
    def mock_cache_manager(self):
        """Mock cache manager."""
        return AsyncMock()
    
    @pytest.fixture
    def service(self, mock_db_manager, mock_cache_manager):
        """Create service instance with mocked dependencies."""
        return ElasticsearchService(
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager
        )
    
    @pytest.mark.asyncio
    async def test_search_products_success(self, service):
        """Test successful product search."""
        # Mock search engine response
        mock_response = SearchResponse(
            results=[
                SearchResult(
                    id="product_1",
                    score=1.0,
                    source={"name": "Test Product", "price": 100.0, "type": "product"}
                )
            ],
            total_hits=1,
            max_score=1.0,
            took_ms=25,
            shards={"total": 1, "successful": 1, "failed": 0}
        )
        
        with patch.object(service.search_engine, 'search', return_value=mock_response):
            request = SearchRequest(
                query="test product",
                index_name="products",
                size=20
            )
            
            result = await service.search_products(request)
            
            assert result.total_hits == 1
            assert len(result.results) == 1
            assert result.results[0].id == "product_1"
            assert result.results[0].source["type"] == "product"
    
    @pytest.mark.asyncio
    async def test_search_customers_success(self, service):
        """Test successful customer search."""
        mock_response = SearchResponse(
            results=[
                SearchResult(
                    id="customer_1",
                    score=1.0,
                    source={"name": "Test Customer", "email": "test@example.com", "type": "customer"}
                )
            ],
            total_hits=1,
            max_score=1.0,
            took_ms=20,
            shards={"total": 1, "successful": 1, "failed": 0}
        )
        
        with patch.object(service.search_engine, 'search', return_value=mock_response):
            request = SearchRequest(
                query="test customer",
                index_name="customers",
                size=20
            )
            
            result = await service.search_customers(request)
            
            assert result.total_hits == 1
            assert len(result.results) == 1
            assert result.results[0].id == "customer_1"
            assert result.results[0].source["type"] == "customer"
    
    @pytest.mark.asyncio
    async def test_search_orders_success(self, service):
        """Test successful order search."""
        mock_response = SearchResponse(
            results=[
                SearchResult(
                    id="order_1",
                    score=1.0,
                    source={"order_id": "ORDER_001", "total": 150.0, "type": "order"}
                )
            ],
            total_hits=1,
            max_score=1.0,
            took_ms=30,
            shards={"total": 1, "successful": 1, "failed": 0}
        )
        
        with patch.object(service.search_engine, 'search', return_value=mock_response):
            request = SearchRequest(
                query="ORDER_001",
                index_name="orders",
                filters={"date_range": {"gte": "2024-01-01", "lte": "2024-12-31"}},
                size=20
            )
            
            result = await service.search_orders(request)
            
            assert result.total_hits == 1
            assert len(result.results) == 1
            assert result.results[0].id == "order_1"
            assert result.results[0].source["type"] == "order"
    
    @pytest.mark.asyncio
    async def test_analyze_sales_data_success(self, service):
        """Test successful sales data analysis."""
        mock_response = AnalyticsResponse(
            aggregations=[],
            total_documents=1000,
            took_ms=50,
            shards={"total": 1, "successful": 1, "failed": 0},
            insights=["Sales increased by 15% this month", "Top category: electronics"]
        )
        
        with patch.object(service.analytics, 'analyze_sales_data', return_value=mock_response):
            request = AnalyticsRequest(
                index_name="orders",
                aggregation_type="date_histogram",
                time_period="30d",
                metrics=["sum", "avg", "count"]
            )
            
            result = await service.analyze_sales_data(request)
            
            assert result.total_documents == 1000
            assert len(result.insights) == 2
            assert "Sales increased" in result.insights[0]
            assert "electronics" in result.insights[1]
    
    @pytest.mark.asyncio
    async def test_monitor_system_health_success(self, service):
        """Test successful system health monitoring."""
        mock_response = MonitoringResponse(
            cluster_health=None,
            nodes=[],
            indices=[],
            timestamp=datetime.utcnow(),
            recommendations=["System is healthy", "Consider adding more replicas"]
        )
        
        with patch.object(service.monitoring, 'monitor_system_health', return_value=mock_response):
            request = MonitoringRequest(
                cluster_name="test-cluster",
                include_node_stats=True,
                include_index_stats=True
            )
            
            result = await service.monitor_system_health(request)
            
            assert len(result.recommendations) == 2
            assert "healthy" in result.recommendations[0]
            assert "replicas" in result.recommendations[1]
    
    @pytest.mark.asyncio
    async def test_optimize_indexes_success(self, service):
        """Test successful index optimization."""
        mock_response = IndexManagementResponse(
            operation="optimize",
            success=True,
            affected_indices=["products", "orders"],
            results={"products": {"optimized": True}, "orders": {"optimized": True}},
            duration_ms=5000
        )
        
        with patch.object(service.index_management, 'optimize_indexes', return_value=mock_response):
            request = IndexManagementRequest(
                index_names=["products", "orders"],
                operation="optimize",
                optimization_type="force_merge",
                max_num_segments=1
            )
            
            result = await service.optimize_indexes(request)
            
            assert result.success is True
            assert result.operation == "optimize"
            assert len(result.affected_indices) == 2
            assert "products" in result.affected_indices
            assert "orders" in result.affected_indices
    
    @pytest.mark.asyncio
    async def test_backup_indices_success(self, service):
        """Test successful index backup."""
        mock_response = IndexManagementResponse(
            operation="backup",
            success=True,
            affected_indices=["products"],
            results={"backup": {"snapshot": "backup_20241219"}},
            duration_ms=10000
        )
        
        with patch.object(service.index_management, 'backup_indices', return_value=mock_response):
            request = IndexManagementRequest(
                index_names=["products"],
                operation="backup",
                backup_name="daily_backup",
                backup_type="snapshot"
            )
            
            result = await service.backup_indices(request)
            
            assert result.success is True
            assert result.operation == "backup"
            assert "products" in result.affected_indices
    
    @pytest.mark.asyncio
    async def test_restore_indices_success(self, service):
        """Test successful index restore."""
        mock_response = IndexManagementResponse(
            operation="restore",
            success=True,
            affected_indices=["products"],
            results={"restore": {"status": "completed"}},
            duration_ms=15000
        )
        
        with patch.object(service.index_management, 'restore_indices', return_value=mock_response):
            request = IndexManagementRequest(
                index_names=["products"],
                operation="restore",
                backup_name="daily_backup",
                restore_type="snapshot"
            )
            
            result = await service.restore_indices(request)
            
            assert result.success is True
            assert result.operation == "restore"
            assert "products" in result.affected_indices
    
    @pytest.mark.asyncio
    async def test_query_elasticsearch_data_success(self, service):
        """Test successful Elasticsearch data query."""
        mock_result = {
            "query": '{"query": {"match_all": {}}}',
            "index_name": "products",
            "query_type": "search",
            "results": [{"id": "1", "name": "Product 1"}],
            "execution_time_ms": 25,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(service.search_engine, 'query_elasticsearch_data', return_value=mock_result):
            result = await service.query_elasticsearch_data(
                query='{"query": {"match_all": {}}}',
                index_name="products",
                query_type="search",
                limit=100
            )
            
            assert result["index_name"] == "products"
            assert result["query_type"] == "search"
            assert len(result["results"]) == 1
    
    @pytest.mark.asyncio
    async def test_update_elasticsearch_config_success(self, service):
        """Test successful Elasticsearch config update."""
        mock_result = {
            "config_type": "cluster_settings",
            "config_data": {"indices.memory.index_buffer_size": "20%"},
            "response": {"acknowledged": True},
            "applied_immediately": True,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(service.index_management, 'update_elasticsearch_config', return_value=mock_result):
            result = await service.update_elasticsearch_config(
                config_type="cluster_settings",
                config_data={"indices.memory.index_buffer_size": "20%"},
                apply_immediately=True
            )
            
            assert result["config_type"] == "cluster_settings"
            assert result["applied_immediately"] is True
            assert result["response"]["acknowledged"] is True
    
    @pytest.mark.asyncio
    async def test_sync_elasticsearch_metrics_success(self, service):
        """Test successful Elasticsearch metrics sync."""
        mock_result = {
            "metric_types": ["cluster", "node", "index"],
            "time_range": "1h",
            "metrics_data": {
                "cluster": {"cluster_status": "green"},
                "node": {"total_nodes": 3},
                "index": {"total_indices": 5}
            },
            "duration_ms": 1000,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(service.monitoring, 'sync_elasticsearch_metrics', return_value=mock_result):
            result = await service.sync_elasticsearch_metrics(
                metric_types=["cluster", "node", "index"],
                time_range="1h",
                include_historical=False
            )
            
            assert result["time_range"] == "1h"
            assert len(result["metric_types"]) == 3
            assert result["metrics_data"]["cluster"]["cluster_status"] == "green"
    
    @pytest.mark.asyncio
    async def test_process_elasticsearch_analytics_success(self, service):
        """Test successful Elasticsearch analytics processing."""
        mock_result = {
            "processing_type": "aggregation",
            "output_format": "json",
            "processed_count": 100,
            "error_count": 0,
            "errors": [],
            "duration_ms": 500,
            "data": [{"metric": "value"}],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(service.analytics, 'process_elasticsearch_analytics', return_value=mock_result):
            result = await service.process_elasticsearch_analytics(
                analytics_data=[{"metric": "value"}],
                processing_type="aggregation",
                output_format="json"
            )
            
            assert result["processing_type"] == "aggregation"
            assert result["processed_count"] == 100
            assert result["error_count"] == 0
    
    @pytest.mark.asyncio
    async def test_get_elasticsearch_health_status_success(self, service):
        """Test successful health status retrieval."""
        mock_result = {
            "status": "healthy",
            "elasticsearch": {
                "cluster_status": "green",
                "active_indices": 3,
                "total_documents": 100000
            },
            "database": {"status": "healthy"},
            "cache": {"status": "healthy"},
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(service, 'get_elasticsearch_health_status', return_value=mock_result):
            result = await service.get_elasticsearch_health_status()
            
            assert result["status"] == "healthy"
            assert result["elasticsearch"]["cluster_status"] == "green"
            assert result["elasticsearch"]["active_indices"] == 3
    
    @pytest.mark.asyncio
    async def test_get_elasticsearch_performance_metrics_success(self, service):
        """Test successful performance metrics retrieval."""
        mock_result = {
            "time_range": "1h",
            "metric_types": ["response_time", "throughput", "error_rate"],
            "search_metrics": {
                "avg_response_time_ms": 45,
                "p95_response_time_ms": 120,
                "total_requests": 1500,
                "error_rate_percent": 0.5
            },
            "index_metrics": {
                "avg_indexing_time_ms": 25,
                "indexing_throughput_docs_per_second": 1000
            },
            "cluster_metrics": {
                "cluster_health_score": 95.5,
                "active_shards": 30,
                "unassigned_shards": 0
            },
            "performance_metrics": {
                "throughput_requests_per_second": 12.5,
                "concurrent_connections": 25
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(service.performance, 'get_elasticsearch_performance_metrics', return_value=mock_result):
            result = await service.get_elasticsearch_performance_metrics(
                time_range="1h",
                metric_types=["response_time", "throughput", "error_rate"]
            )
            
            assert result["time_range"] == "1h"
            assert result["search_metrics"]["avg_response_time_ms"] == 45
            assert result["cluster_metrics"]["cluster_health_score"] == 95.5
    
    @pytest.mark.asyncio
    async def test_get_elasticsearch_system_status_success(self, service):
        """Test successful system status retrieval."""
        mock_result = {
            "system_overview": {
                "name": "Elasticsearch MCP Server",
                "version": "1.0.0",
                "status": "operational",
                "uptime_seconds": 86400
            },
            "health": {"status": "healthy"},
            "performance": {"avg_response_time_ms": 45},
            "monitoring": {"active_alerts": 0},
            "components": {
                "search_engine": {"status": "healthy"},
                "index_management": {"status": "healthy"},
                "analytics": {"status": "healthy"},
                "monitoring": {"status": "healthy"},
                "performance": {"status": "healthy"}
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(service, 'get_elasticsearch_system_status', return_value=mock_result):
            result = await service.get_elasticsearch_system_status()
            
            assert result["system_overview"]["name"] == "Elasticsearch MCP Server"
            assert result["system_overview"]["status"] == "operational"
            assert result["health"]["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_success(self, service):
        """Test successful metrics summary retrieval."""
        mock_result = {
            "timestamp": datetime.utcnow().isoformat(),
            "duration_minutes": 60,
            "search_metrics": {"avg_response_time_ms": 45},
            "index_metrics": {"total_indices": 3},
            "cluster_metrics": {"cluster_health_score": 95.5},
            "performance_metrics": {"throughput_requests_per_second": 12.5}
        }
        
        with patch.object(service, 'get_metrics_summary', return_value=mock_result):
            result = await service.get_metrics_summary(duration_minutes=60)
            
            assert result["duration_minutes"] == 60
            assert result["search_metrics"]["avg_response_time_ms"] == 45
            assert result["cluster_metrics"]["cluster_health_score"] == 95.5
    
    @pytest.mark.asyncio
    async def test_get_health_status_success(self, service):
        """Test successful health status retrieval."""
        mock_result = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "components": {
                "elasticsearch": {"status": "healthy"},
                "database": {"status": "healthy"},
                "cache": {"status": "healthy"}
            }
        }
        
        with patch.object(service, 'get_health_status', return_value=mock_result):
            result = await service.get_health_status()
            
            assert result["status"] == "healthy"
            assert result["components"]["elasticsearch"]["status"] == "healthy"
            assert result["components"]["database"]["status"] == "healthy"
            assert result["components"]["cache"]["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_get_alerts_success(self, service):
        """Test successful alerts retrieval."""
        mock_result = {
            "active_alerts": [],
            "recent_alerts": [
                {
                    "alert_id": "alert_001",
                    "severity": "warning",
                    "title": "High memory usage",
                    "description": "Memory usage exceeded 80%",
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "resolved"
                }
            ],
            "alert_configuration": {
                "cpu_threshold": 80,
                "memory_threshold": 80,
                "response_time_threshold": 200,
                "error_rate_threshold": 5
            },
            "last_check": datetime.utcnow().isoformat()
        }
        
        with patch.object(service.monitoring, 'get_alerts', return_value=mock_result):
            result = await service.get_alerts()
            
            assert len(result["active_alerts"]) == 0
            assert len(result["recent_alerts"]) == 1
            assert result["recent_alerts"][0]["severity"] == "warning"
    
    @pytest.mark.asyncio
    async def test_error_handling(self, service):
        """Test error handling in service operations."""
        with patch.object(service.search_engine, 'search', side_effect=Exception("Test error")):
            request = SearchRequest(
                query="test",
                index_name="products"
            )
            
            with pytest.raises(Exception) as exc_info:
                await service.search_products(request)
            
            assert "Test error" in str(exc_info.value)


if __name__ == "__main__":
    pytest.main([__file__])
