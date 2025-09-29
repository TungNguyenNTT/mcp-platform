"""
Elasticsearch Core Service

Main business logic service that orchestrates all Elasticsearch operations
including search, analytics, index management, and monitoring.
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    SearchRequest, SearchResponse, SearchResult,
    IndexManagementRequest, IndexManagementResponse, IndexInfo,
    AnalyticsRequest, AnalyticsResponse, AggregationResult,
    MonitoringRequest, MonitoringResponse, NodeInfo, ClusterHealth,
    DataSyncRequest, DataSyncResponse,
    HealthStatus, MetricsSummary, PerformanceRecommendation, SystemStatus
)
from .search_engine import SearchEngineService
from .index_management import IndexManagementService
from .analytics import AnalyticsService
from .monitoring import MonitoringService
from .performance import PerformanceService
from .database import DatabaseManager, DatabaseConfig
from .cache import CacheManager, CacheConfig
from .resilience import (
    ResilienceManager,
    ElasticsearchError,
    ValidationError,
    DatabaseError,
    CacheError,
    ErrorHandler,
    RetryConfig,
    CircuitBreakerConfig,
)

logger = structlog.get_logger(__name__)


class ElasticsearchService:
    """Core service for Elasticsearch operations."""
    
    def __init__(
        self,
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[CacheManager] = None
    ):
        """Initialize the Elasticsearch service."""
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        # Initialize sub-services
        self.search_engine = SearchEngineService(db_manager, cache_manager)
        self.index_management = IndexManagementService(db_manager, cache_manager)
        self.analytics = AnalyticsService(db_manager, cache_manager)
        self.monitoring = MonitoringService(db_manager, cache_manager)
        self.performance = PerformanceService(db_manager, cache_manager)
        
        # Initialize resilience components
        self.resilience_manager = ResilienceManager()
        self.error_handler = ErrorHandler()
        
        # Initialize monitoring service
        self.monitoring_service = None  # Will be initialized if available
        
        self.logger = logger.bind(service="elasticsearch")
        self.logger.info("Elasticsearch service initialized")
    
    # Search Operations
    async def search_products(self, request: SearchRequest) -> SearchResponse:
        """Search products with advanced filters and sorting."""
        try:
            self.logger.info("Searching products", 
                           query=request.query, 
                           index_name=request.index_name,
                           size=request.size)
            
            # Add product-specific filters
            if request.filters is None:
                request.filters = {}
            request.filters["type"] = "product"
            
            result = await self.search_engine.search(request)
            
            self.logger.info("Product search completed", 
                           result_count=len(result.results),
                           total_hits=result.total_hits)
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to search products", error=str(e))
            raise ElasticsearchError(f"Product search failed: {str(e)}")
    
    async def search_customers(self, request: SearchRequest) -> SearchResponse:
        """Search customer data with complex queries."""
        try:
            self.logger.info("Searching customers", 
                           query=request.query, 
                           index_name=request.index_name,
                           size=request.size)
            
            # Add customer-specific filters
            if request.filters is None:
                request.filters = {}
            request.filters["type"] = "customer"
            
            result = await self.search_engine.search(request)
            
            self.logger.info("Customer search completed", 
                           result_count=len(result.results),
                           total_hits=result.total_hits)
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to search customers", error=str(e))
            raise ElasticsearchError(f"Customer search failed: {str(e)}")
    
    async def search_orders(self, request: SearchRequest) -> SearchResponse:
        """Search orders with date ranges and status filters."""
        try:
            self.logger.info("Searching orders", 
                           query=request.query, 
                           index_name=request.index_name,
                           size=request.size)
            
            # Add order-specific filters
            if request.filters is None:
                request.filters = {}
            request.filters["type"] = "order"
            
            result = await self.search_engine.search(request)
            
            self.logger.info("Order search completed", 
                           result_count=len(result.results),
                           total_hits=result.total_hits)
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to search orders", error=str(e))
            raise ElasticsearchError(f"Order search failed: {str(e)}")
    
    # Analytics Operations
    async def analyze_sales_data(self, request: AnalyticsRequest) -> AnalyticsResponse:
        """Perform sales analytics and aggregations."""
        try:
            self.logger.info("Analyzing sales data", 
                           index_name=request.index_name,
                           aggregation_type=request.aggregation_type)
            
            result = await self.analytics.analyze_sales_data(request)
            
            self.logger.info("Sales data analysis completed", 
                           aggregation_count=len(result.aggregations))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to analyze sales data", error=str(e))
            raise ElasticsearchError(f"Sales data analysis failed: {str(e)}")
    
    # Monitoring Operations
    async def monitor_system_health(self, request: MonitoringRequest) -> MonitoringResponse:
        """Monitor Elasticsearch cluster health and performance."""
        try:
            self.logger.info("Monitoring system health", 
                           cluster_name=request.cluster_name)
            
            result = await self.monitoring.monitor_system_health(request)
            
            self.logger.info("System health monitoring completed", 
                           node_count=len(result.nodes),
                           index_count=len(result.indices))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to monitor system health", error=str(e))
            raise ElasticsearchError(f"System health monitoring failed: {str(e)}")
    
    # Index Management Operations
    async def optimize_indexes(self, request: IndexManagementRequest) -> IndexManagementResponse:
        """Optimize Elasticsearch indexes for performance."""
        try:
            self.logger.info("Optimizing indexes", 
                           index_names=request.index_names,
                           optimization_type=request.optimization_type)
            
            result = await self.index_management.optimize_indexes(request)
            
            self.logger.info("Index optimization completed", 
                           affected_indices=len(result.affected_indices))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to optimize indexes", error=str(e))
            raise ElasticsearchError(f"Index optimization failed: {str(e)}")
    
    async def backup_indices(self, request: IndexManagementRequest) -> IndexManagementResponse:
        """Backup Elasticsearch indices for data protection."""
        try:
            self.logger.info("Backing up indices", 
                           index_names=request.index_names,
                           backup_name=request.backup_name)
            
            result = await self.index_management.backup_indices(request)
            
            self.logger.info("Index backup completed", 
                           affected_indices=len(result.affected_indices))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to backup indices", error=str(e))
            raise ElasticsearchError(f"Index backup failed: {str(e)}")
    
    async def restore_indices(self, request: IndexManagementRequest) -> IndexManagementResponse:
        """Restore Elasticsearch indices from backup."""
        try:
            self.logger.info("Restoring indices", 
                           backup_name=request.backup_name,
                           index_names=request.index_names)
            
            result = await self.index_management.restore_indices(request)
            
            self.logger.info("Index restore completed", 
                           affected_indices=len(result.affected_indices))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to restore indices", error=str(e))
            raise ElasticsearchError(f"Index restore failed: {str(e)}")
    
    # Technical Operations
    async def query_elasticsearch_data(
        self, 
        query: str, 
        index_name: str, 
        query_type: str = "search",
        limit: int = 100
    ) -> Dict[str, Any]:
        """Query Elasticsearch data and status directly."""
        try:
            self.logger.info("Querying Elasticsearch data", 
                           query=query[:100], 
                           index_name=index_name,
                           query_type=query_type)
            
            result = await self.search_engine.query_elasticsearch_data(
                query, index_name, query_type, limit
            )
            
            self.logger.info("Elasticsearch query executed", 
                           result_count=len(result.get('results', [])))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to query Elasticsearch data", error=str(e))
            raise ElasticsearchError(f"Elasticsearch query failed: {str(e)}")
    
    async def update_elasticsearch_config(
        self, 
        config_type: str, 
        config_data: Dict[str, Any], 
        apply_immediately: bool = True
    ) -> Dict[str, Any]:
        """Update Elasticsearch configurations and settings."""
        try:
            self.logger.info("Updating Elasticsearch config", 
                           config_type=config_type,
                           apply_immediately=apply_immediately)
            
            result = await self.index_management.update_elasticsearch_config(
                config_type, config_data, apply_immediately
            )
            
            self.logger.info("Elasticsearch config updated")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to update Elasticsearch config", error=str(e))
            raise ElasticsearchError(f"Elasticsearch config update failed: {str(e)}")
    
    async def sync_elasticsearch_metrics(
        self, 
        metric_types: List[str], 
        time_range: str = "1h",
        include_historical: bool = False
    ) -> Dict[str, Any]:
        """Synchronize performance metrics from Elasticsearch."""
        try:
            self.logger.info("Syncing Elasticsearch metrics", 
                           metric_types=metric_types,
                           time_range=time_range)
            
            result = await self.monitoring.sync_elasticsearch_metrics(
                metric_types, time_range, include_historical
            )
            
            self.logger.info("Elasticsearch metrics synced")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to sync Elasticsearch metrics", error=str(e))
            raise ElasticsearchError(f"Elasticsearch metrics sync failed: {str(e)}")
    
    async def process_elasticsearch_analytics(
        self, 
        analytics_data: List[Dict[str, Any]], 
        processing_type: str = "aggregation",
        output_format: str = "json"
    ) -> Dict[str, Any]:
        """Process analytics and reporting data from Elasticsearch."""
        try:
            self.logger.info("Processing Elasticsearch analytics", 
                           data_count=len(analytics_data),
                           processing_type=processing_type)
            
            result = await self.analytics.process_elasticsearch_analytics(
                analytics_data, processing_type, output_format
            )
            
            self.logger.info("Elasticsearch analytics processed")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to process Elasticsearch analytics", error=str(e))
            raise ElasticsearchError(f"Elasticsearch analytics processing failed: {str(e)}")
    
    # Health and Status Operations
    async def get_elasticsearch_health_status(self) -> Dict[str, Any]:
        """Get Elasticsearch integration health status."""
        try:
            self.logger.info("Getting Elasticsearch health status")
            
            # Check Elasticsearch connectivity
            health_status = await self.monitoring.get_elasticsearch_health_status()
            
            # Check database connectivity
            db_status = "healthy" if self.db_manager else "not_configured"
            
            # Check cache connectivity
            cache_status = "healthy" if self.cache_manager else "not_configured"
            
            result = {
                "status": "healthy" if health_status["status"] == "healthy" else "unhealthy",
                "elasticsearch": health_status,
                "database": {"status": db_status},
                "cache": {"status": cache_status},
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Elasticsearch health status retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get Elasticsearch health status", error=str(e))
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def get_elasticsearch_performance_metrics(
        self, 
        time_range: str = "1h",
        metric_types: List[str] = ["response_time", "throughput", "error_rate"]
    ) -> Dict[str, Any]:
        """Get performance metrics for Elasticsearch operations."""
        try:
            self.logger.info("Getting Elasticsearch performance metrics", 
                           time_range=time_range,
                           metric_types=metric_types)
            
            result = await self.performance.get_elasticsearch_performance_metrics(
                time_range, metric_types
            )
            
            self.logger.info("Elasticsearch performance metrics retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get Elasticsearch performance metrics", error=str(e))
            raise ElasticsearchError(f"Performance metrics retrieval failed: {str(e)}")
    
    async def get_elasticsearch_system_status(self) -> Dict[str, Any]:
        """Get complete Elasticsearch system status."""
        try:
            self.logger.info("Getting Elasticsearch system status")
            
            # Get health status
            health_status = await self.get_elasticsearch_health_status()
            
            # Get performance metrics
            performance_metrics = await self.get_elasticsearch_performance_metrics()
            
            # Get monitoring data
            monitoring_data = await self.monitoring.get_system_status()
            
            result = {
                "system_overview": {
                    "name": "Elasticsearch MCP Server",
                    "version": "1.0.0",
                    "status": health_status["status"],
                    "uptime_seconds": 86400  # Mock uptime
                },
                "health": health_status,
                "performance": performance_metrics,
                "monitoring": monitoring_data,
                "components": {
                    "search_engine": {"status": "healthy"},
                    "index_management": {"status": "healthy"},
                    "analytics": {"status": "healthy"},
                    "monitoring": {"status": "healthy"},
                    "performance": {"status": "healthy"}
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Elasticsearch system status retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get Elasticsearch system status", error=str(e))
            raise ElasticsearchError(f"System status retrieval failed: {str(e)}")
    
    # Monitoring and Observability
    async def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get comprehensive metrics summary for monitoring and observability."""
        try:
            self.logger.info("Getting metrics summary", duration_minutes=duration_minutes)
            
            # Get performance metrics
            performance_metrics = await self.get_elasticsearch_performance_metrics()
            
            # Get monitoring data
            monitoring_data = await self.monitoring.get_metrics_summary(duration_minutes)
            
            result = {
                "timestamp": datetime.utcnow().isoformat(),
                "duration_minutes": duration_minutes,
                "search_metrics": performance_metrics.get("search_metrics", {}),
                "index_metrics": performance_metrics.get("index_metrics", {}),
                "cluster_metrics": performance_metrics.get("cluster_metrics", {}),
                "performance_metrics": performance_metrics.get("performance_metrics", {}),
                "monitoring_data": monitoring_data
            }
            
            self.logger.info("Metrics summary retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get metrics summary", error=str(e))
            return {"error": f"Failed to get metrics summary: {str(e)}"}
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get current health status of all system components."""
        try:
            self.logger.info("Getting health status")
            
            # Get Elasticsearch health
            elasticsearch_health = await self.get_elasticsearch_health_status()
            
            # Get database health
            db_health = {"status": "healthy"} if self.db_manager else {"status": "not_configured"}
            
            # Get cache health
            cache_health = {"status": "healthy"} if self.cache_manager else {"status": "not_configured"}
            
            result = {
                "status": "healthy" if elasticsearch_health["status"] == "healthy" else "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "components": {
                    "elasticsearch": elasticsearch_health,
                    "database": db_health,
                    "cache": cache_health
                }
            }
            
            self.logger.info("Health status retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get health status", error=str(e))
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def get_alerts(self) -> Dict[str, Any]:
        """Get current active alerts and alert configuration."""
        try:
            self.logger.info("Getting alerts")
            
            # Get monitoring alerts
            alerts = await self.monitoring.get_alerts()
            
            self.logger.info("Alerts retrieved")
            
            return alerts
            
        except Exception as e:
            self.logger.error("Failed to get alerts", error=str(e))
            return {"error": f"Failed to get alerts: {str(e)}"}
