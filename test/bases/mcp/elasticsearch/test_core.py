"""
Tests for Elasticsearch MCP Server Core
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from bases.mcp.elasticsearch.core import ElasticsearchMCPServer
from components.mcp.elasticsearch.models import (
    SearchRequest, SearchResponse, SearchResult,
    IndexManagementRequest, IndexManagementResponse,
    AnalyticsRequest, AnalyticsResponse,
    MonitoringRequest, MonitoringResponse
)


class TestElasticsearchMCPServer:
    """Test cases for Elasticsearch MCP Server."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Mock database manager."""
        return AsyncMock()
    
    @pytest.fixture
    def mock_cache_manager(self):
        """Mock cache manager."""
        return AsyncMock()
    
    @pytest.fixture
    def server(self, mock_db_manager, mock_cache_manager):
        """Create server instance with mocked dependencies."""
        return ElasticsearchMCPServer(
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager
        )
    
    @pytest.mark.asyncio
    async def test_search_products_success(self, server):
        """Test successful product search."""
        # Mock service response
        mock_response = SearchResponse(
            results=[
                SearchResult(
                    id="product_1",
                    score=1.0,
                    source={"name": "Test Product", "price": 100.0}
                )
            ],
            total_hits=1,
            max_score=1.0,
            took_ms=25,
            shards={"total": 1, "successful": 1, "failed": 0}
        )
        
        with patch.object(server.service, 'search_products', return_value=mock_response):
            result = await server.search_products(
                query="test product",
                index_name="products",
                size=20
            )
            
            assert result["total_hits"] == 1
            assert len(result["results"]) == 1
            assert result["results"][0]["id"] == "product_1"
    
    @pytest.mark.asyncio
    async def test_search_products_with_filters(self, server):
        """Test product search with filters."""
        mock_response = SearchResponse(
            results=[],
            total_hits=0,
            max_score=0.0,
            took_ms=15,
            shards={"total": 1, "successful": 1, "failed": 0}
        )
        
        with patch.object(server.service, 'search_products', return_value=mock_response):
            result = await server.search_products(
                query="laptop",
                index_name="products",
                filters={"category": "electronics", "price_range": "500-1000"},
                size=10
            )
            
            assert result["total_hits"] == 0
            assert len(result["results"]) == 0
    
    @pytest.mark.asyncio
    async def test_analyze_sales_data_success(self, server):
        """Test successful sales data analysis."""
        mock_response = AnalyticsResponse(
            aggregations=[],
            total_documents=1000,
            took_ms=50,
            shards={"total": 1, "successful": 1, "failed": 0},
            insights=["Sales increased by 15% this month"]
        )
        
        with patch.object(server.service, 'analyze_sales_data', return_value=mock_response):
            result = await server.analyze_sales_data(
                index_name="orders",
                aggregation_type="date_histogram",
                time_period="30d",
                metrics=["sum", "avg", "count"]
            )
            
            assert result["total_documents"] == 1000
            assert len(result["insights"]) == 1
            assert "Sales increased" in result["insights"][0]
    
    @pytest.mark.asyncio
    async def test_monitor_system_health_success(self, server):
        """Test successful system health monitoring."""
        mock_response = MonitoringResponse(
            cluster_health=None,
            nodes=[],
            indices=[],
            timestamp=datetime.utcnow(),
            recommendations=["System is healthy"]
        )
        
        with patch.object(server.service, 'monitor_system_health', return_value=mock_response):
            result = await server.monitor_system_health(
                cluster_name="test-cluster",
                include_node_stats=True,
                include_index_stats=True
            )
            
            assert len(result["recommendations"]) == 1
            assert "healthy" in result["recommendations"][0]
    
    @pytest.mark.asyncio
    async def test_optimize_indexes_success(self, server):
        """Test successful index optimization."""
        mock_response = IndexManagementResponse(
            operation="optimize",
            success=True,
            affected_indices=["products", "orders"],
            results={"products": {"optimized": True}, "orders": {"optimized": True}},
            duration_ms=5000
        )
        
        with patch.object(server.service, 'optimize_indexes', return_value=mock_response):
            result = await server.optimize_indexes(
                index_names=["products", "orders"],
                optimization_type="force_merge",
                max_num_segments=1
            )
            
            assert result["success"] is True
            assert len(result["affected_indices"]) == 2
            assert "products" in result["affected_indices"]
            assert "orders" in result["affected_indices"]
    
    @pytest.mark.asyncio
    async def test_backup_indices_success(self, server):
        """Test successful index backup."""
        mock_response = IndexManagementResponse(
            operation="backup",
            success=True,
            affected_indices=["products"],
            results={"backup": {"snapshot": "backup_20241219"}},
            duration_ms=10000
        )
        
        with patch.object(server.service, 'backup_indices', return_value=mock_response):
            result = await server.backup_indices(
                index_names=["products"],
                backup_name="daily_backup",
                backup_type="snapshot"
            )
            
            assert result["success"] is True
            assert result["operation"] == "backup"
            assert "products" in result["affected_indices"]
    
    @pytest.mark.asyncio
    async def test_restore_indices_success(self, server):
        """Test successful index restore."""
        mock_response = IndexManagementResponse(
            operation="restore",
            success=True,
            affected_indices=["products"],
            results={"restore": {"status": "completed"}},
            duration_ms=15000
        )
        
        with patch.object(server.service, 'restore_indices', return_value=mock_response):
            result = await server.restore_indices(
                backup_name="daily_backup",
                index_names=["products"],
                restore_type="snapshot"
            )
            
            assert result["success"] is True
            assert result["operation"] == "restore"
            assert "products" in result["affected_indices"]
    
    @pytest.mark.asyncio
    async def test_query_elasticsearch_data_success(self, server):
        """Test successful Elasticsearch data query."""
        mock_result = {
            "query": '{"query": {"match_all": {}}}',
            "index_name": "products",
            "query_type": "search",
            "results": [{"id": "1", "name": "Product 1"}],
            "execution_time_ms": 25,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(server.service, 'query_elasticsearch_data', return_value=mock_result):
            result = await server.query_elasticsearch_data(
                query='{"query": {"match_all": {}}}',
                index_name="products",
                query_type="search",
                limit=100
            )
            
            assert result["index_name"] == "products"
            assert result["query_type"] == "search"
            assert len(result["results"]) == 1
    
    @pytest.mark.asyncio
    async def test_get_elasticsearch_health_status_success(self, server):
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
        
        with patch.object(server.service, 'get_elasticsearch_health_status', return_value=mock_result):
            result = await server.get_elasticsearch_health_status()
            
            assert result["status"] == "healthy"
            assert result["elasticsearch"]["cluster_status"] == "green"
            assert result["elasticsearch"]["active_indices"] == 3
    
    @pytest.mark.asyncio
    async def test_get_elasticsearch_performance_metrics_success(self, server):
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
        
        with patch.object(server.service, 'get_elasticsearch_performance_metrics', return_value=mock_result):
            result = await server.get_elasticsearch_performance_metrics(
                time_range="1h",
                metric_types=["response_time", "throughput", "error_rate"]
            )
            
            assert result["time_range"] == "1h"
            assert result["search_metrics"]["avg_response_time_ms"] == 45
            assert result["cluster_metrics"]["cluster_health_score"] == 95.5
    
    @pytest.mark.asyncio
    async def test_get_elasticsearch_system_status_success(self, server):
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
                "analytics": {"status": "healthy"}
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(server.service, 'get_elasticsearch_system_status', return_value=mock_result):
            result = await server.get_elasticsearch_system_status()
            
            assert result["system_overview"]["name"] == "Elasticsearch MCP Server"
            assert result["system_overview"]["status"] == "operational"
            assert result["health"]["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_error_handling(self, server):
        """Test error handling in search operations."""
        with patch.object(server.service, 'search_products', side_effect=Exception("Test error")):
            with pytest.raises(Exception) as exc_info:
                await server.search_products(
                    query="test",
                    index_name="products"
                )
            
            assert "Test error" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_success(self, server):
        """Test successful metrics summary retrieval."""
        mock_result = {
            "timestamp": datetime.utcnow().isoformat(),
            "duration_minutes": 60,
            "search_metrics": {"avg_response_time_ms": 45},
            "index_metrics": {"total_indices": 3},
            "cluster_metrics": {"cluster_health_score": 95.5},
            "performance_metrics": {"throughput_requests_per_second": 12.5}
        }
        
        with patch.object(server.service, 'get_metrics_summary', return_value=mock_result):
            result = await server.get_metrics_summary(duration_minutes=60)
            
            assert result["duration_minutes"] == 60
            assert result["search_metrics"]["avg_response_time_ms"] == 45
            assert result["cluster_metrics"]["cluster_health_score"] == 95.5
    
    @pytest.mark.asyncio
    async def test_get_health_status_success(self, server):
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
        
        with patch.object(server.service, 'get_health_status', return_value=mock_result):
            result = await server.get_health_status()
            
            assert result["status"] == "healthy"
            assert result["components"]["elasticsearch"]["status"] == "healthy"
            assert result["components"]["database"]["status"] == "healthy"
            assert result["components"]["cache"]["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_get_alerts_success(self, server):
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
        
        with patch.object(server.service, 'get_alerts', return_value=mock_result):
            result = await server.get_alerts()
            
            assert len(result["active_alerts"]) == 0
            assert len(result["recent_alerts"]) == 1
            assert result["recent_alerts"][0]["severity"] == "warning"
    
    @pytest.mark.asyncio
    async def test_get_system_status_success(self, server):
        """Test successful system status retrieval."""
        mock_result = {
            "system_overview": {
                "name": "Elasticsearch MCP Server",
                "version": "1.0.0",
                "uptime_seconds": 86400,
                "status": "operational"
            },
            "components": {
                "elasticsearch": {"status": "healthy"},
                "database": {"status": "healthy"},
                "cache": {"status": "healthy"}
            },
            "metrics": {"avg_response_time_ms": 45},
            "elasticsearch_info": {
                "cluster_status": "green",
                "active_indices": 3,
                "total_documents": 100000
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(server.service, 'get_system_status', return_value=mock_result):
            result = await server.get_system_status()
            
            assert result["system_overview"]["name"] == "Elasticsearch MCP Server"
            assert result["system_overview"]["status"] == "operational"
            assert result["elasticsearch_info"]["cluster_status"] == "green"


if __name__ == "__main__":
    pytest.main([__file__])
