"""
Elasticsearch MCP Server
Provides comprehensive Elasticsearch integration tools for search, analytics, and data indexing.
"""

import asyncio
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from contextlib import asynccontextmanager

from fastmcp import FastMCP
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import structlog

# Import business logic components
from components.mcp.elasticsearch.core import ElasticsearchService
from components.mcp.elasticsearch.database import DatabaseManager, DatabaseConfig
from components.mcp.elasticsearch.cache import CacheManager, CacheConfig
from components.mcp.elasticsearch.models import (
    SearchRequest,
    SearchResponse,
    IndexManagementRequest,
    IndexManagementResponse,
    AnalyticsRequest,
    AnalyticsResponse,
    MonitoringRequest,
    MonitoringResponse,
    DataSyncRequest,
    DataSyncResponse,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


class ElasticsearchMCPServer:
    """Elasticsearch MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Elasticsearch MCP Server", db_manager: Optional[DatabaseManager] = None, cache_manager: Optional[CacheManager] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        self.service = ElasticsearchService(db_manager, cache_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for Elasticsearch operations."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def search_products(
            query: str = Field(..., description="Search query for products"),
            index_name: str = Field("products", description="Elasticsearch index name"),
            filters: Optional[Dict[str, Any]] = Field(None, description="Additional filters to apply"),
            sort_by: Optional[str] = Field(None, description="Field to sort by"),
            size: int = Field(20, description="Number of results to return"),
            from_: int = Field(0, description="Starting offset for pagination")
        ) -> Dict[str, Any]:
            """
            Search products with advanced filters and sorting using Elasticsearch.
            
            Returns comprehensive search results including:
            - Product matches with relevance scores
            - Faceted search results and aggregations
            - Search performance metrics
            - Pagination information
            """
            try:
                logger.info("Searching products", query=query, index_name=index_name, size=size)
                
                request = SearchRequest(
                    query=query,
                    index_name=index_name,
                    filters=filters,
                    sort_by=sort_by,
                    size=size,
                    from_=from_
                )
                
                result = await self.service.search_products(request)
                logger.info("Product search completed successfully", result_count=len(result.results))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to search products", query=query, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to search products: {str(e)}")
        
        @self.mcp.tool()
        async def search_customers(
            query: str = Field(..., description="Search query for customers"),
            index_name: str = Field("customers", description="Elasticsearch index name"),
            filters: Optional[Dict[str, Any]] = Field(None, description="Additional filters to apply"),
            sort_by: Optional[str] = Field(None, description="Field to sort by"),
            size: int = Field(20, description="Number of results to return"),
            from_: int = Field(0, description="Starting offset for pagination")
        ) -> Dict[str, Any]:
            """
            Search customer data with complex queries using Elasticsearch.
            
            Returns customer search results including:
            - Customer matches with relevance scores
            - Customer segment analysis
            - Search performance metrics
            - Pagination information
            """
            try:
                logger.info("Searching customers", query=query, index_name=index_name, size=size)
                
                request = SearchRequest(
                    query=query,
                    index_name=index_name,
                    filters=filters,
                    sort_by=sort_by,
                    size=size,
                    from_=from_
                )
                
                result = await self.service.search_customers(request)
                logger.info("Customer search completed successfully", result_count=len(result.results))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to search customers", query=query, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to search customers: {str(e)}")
        
        @self.mcp.tool()
        async def search_orders(
            query: str = Field(..., description="Search query for orders"),
            index_name: str = Field("orders", description="Elasticsearch index name"),
            date_range: Optional[Dict[str, str]] = Field(None, description="Date range filter"),
            status_filters: Optional[List[str]] = Field(None, description="Order status filters"),
            size: int = Field(20, description="Number of results to return"),
            from_: int = Field(0, description="Starting offset for pagination")
        ) -> Dict[str, Any]:
            """
            Search orders with date ranges and status filters using Elasticsearch.
            
            Returns order search results including:
            - Order matches with relevance scores
            - Order status and date analysis
            - Search performance metrics
            - Pagination information
            """
            try:
                logger.info("Searching orders", query=query, index_name=index_name, size=size)
                
                filters = {}
                if date_range:
                    filters["date_range"] = date_range
                if status_filters:
                    filters["status"] = status_filters
                
                request = SearchRequest(
                    query=query,
                    index_name=index_name,
                    filters=filters,
                    size=size,
                    from_=from_
                )
                
                result = await self.service.search_orders(request)
                logger.info("Order search completed successfully", result_count=len(result.results))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to search orders", query=query, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to search orders: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_sales_data(
            index_name: str = Field("orders", description="Elasticsearch index name"),
            aggregation_type: str = Field("date_histogram", description="Type of aggregation"),
            time_period: str = Field("1d", description="Time period for aggregation"),
            group_by: Optional[List[str]] = Field(None, description="Fields to group by"),
            metrics: List[str] = Field(["sum", "avg", "count"], description="Metrics to calculate")
        ) -> Dict[str, Any]:
            """
            Perform sales analytics and aggregations using Elasticsearch.
            
            Returns analytics results including:
            - Aggregated sales data
            - Time-series analysis
            - Performance metrics
            - Data insights
            """
            try:
                logger.info("Analyzing sales data", index_name=index_name, aggregation_type=aggregation_type)
                
                request = AnalyticsRequest(
                    index_name=index_name,
                    aggregation_type=aggregation_type,
                    time_period=time_period,
                    group_by=group_by,
                    metrics=metrics
                )
                
                result = await self.service.analyze_sales_data(request)
                logger.info("Sales data analysis completed successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to analyze sales data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze sales data: {str(e)}")
        
        @self.mcp.tool()
        async def monitor_system_health(
            cluster_name: Optional[str] = Field(None, description="Elasticsearch cluster name"),
            include_node_stats: bool = Field(True, description="Include individual node statistics"),
            include_index_stats: bool = Field(True, description="Include index statistics")
        ) -> Dict[str, Any]:
            """
            Monitor Elasticsearch cluster health and performance.
            
            Returns health monitoring data including:
            - Cluster health status
            - Node performance metrics
            - Index statistics and health
            - Performance recommendations
            """
            try:
                logger.info("Monitoring system health", cluster_name=cluster_name)
                
                request = MonitoringRequest(
                    cluster_name=cluster_name,
                    include_node_stats=include_node_stats,
                    include_index_stats=include_index_stats
                )
                
                result = await self.service.monitor_system_health(request)
                logger.info("System health monitoring completed successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to monitor system health", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to monitor system health: {str(e)}")
        
        @self.mcp.tool()
        async def optimize_indexes(
            index_names: Optional[List[str]] = Field(None, description="Specific indexes to optimize"),
            optimization_type: str = Field("force_merge", description="Type of optimization"),
            max_num_segments: int = Field(1, description="Maximum number of segments after merge")
        ) -> Dict[str, Any]:
            """
            Optimize Elasticsearch indexes for performance.
            
            Returns optimization results including:
            - Optimization status and progress
            - Performance improvements
            - Index statistics before/after
            - Recommendations
            """
            try:
                logger.info("Optimizing indexes", index_names=index_names, optimization_type=optimization_type)
                
                request = IndexManagementRequest(
                    index_names=index_names,
                    operation="optimize",
                    optimization_type=optimization_type,
                    max_num_segments=max_num_segments
                )
                
                result = await self.service.optimize_indexes(request)
                logger.info("Index optimization completed successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to optimize indexes", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to optimize indexes: {str(e)}")
        
        @self.mcp.tool()
        async def backup_indices(
            index_names: List[str] = Field(..., description="Indexes to backup"),
            backup_name: str = Field(..., description="Name for the backup"),
            backup_type: str = Field("snapshot", description="Type of backup"),
            include_settings: bool = Field(True, description="Include index settings in backup")
        ) -> Dict[str, Any]:
            """
            Backup Elasticsearch indices for data protection.
            
            Returns backup results including:
            - Backup status and progress
            - Backup location and metadata
            - Backup size and duration
            - Verification results
            """
            try:
                logger.info("Backing up indices", index_names=index_names, backup_name=backup_name)
                
                request = IndexManagementRequest(
                    index_names=index_names,
                    operation="backup",
                    backup_name=backup_name,
                    backup_type=backup_type,
                    include_settings=include_settings
                )
                
                result = await self.service.backup_indices(request)
                logger.info("Index backup completed successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to backup indices", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to backup indices: {str(e)}")
        
        @self.mcp.tool()
        async def restore_indices(
            backup_name: str = Field(..., description="Name of the backup to restore"),
            index_names: Optional[List[str]] = Field(None, description="Specific indexes to restore"),
            restore_type: str = Field("snapshot", description="Type of restore operation"),
            overwrite_existing: bool = Field(False, description="Overwrite existing indexes")
        ) -> Dict[str, Any]:
            """
            Restore Elasticsearch indices from backup.
            
            Returns restore results including:
            - Restore status and progress
            - Restored index information
            - Restore duration and verification
            - Error handling information
            """
            try:
                logger.info("Restoring indices", backup_name=backup_name, index_names=index_names)
                
                request = IndexManagementRequest(
                    index_names=index_names,
                    operation="restore",
                    backup_name=backup_name,
                    restore_type=restore_type,
                    overwrite_existing=overwrite_existing
                )
                
                result = await self.service.restore_indices(request)
                logger.info("Index restore completed successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to restore indices", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to restore indices: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_elasticsearch_data(
            query: str = Field(..., description="Elasticsearch query to execute"),
            index_name: str = Field(..., description="Index to query"),
            query_type: str = Field("search", description="Type of query: search, count, explain"),
            limit: int = Field(100, description="Maximum number of results")
        ) -> Dict[str, Any]:
            """
            Query Elasticsearch data and status directly.
            
            Returns query results with:
            - Query execution metadata
            - Result data
            - Performance metrics
            - Error information if any
            """
            try:
                logger.info("Querying Elasticsearch data", query=query[:100], index_name=index_name)
                result = await self.service.query_elasticsearch_data(query, index_name, query_type, limit)
                logger.info("Elasticsearch query executed successfully", result_count=len(result.get('results', [])))
                return result
                
            except Exception as e:
                logger.error("Failed to query Elasticsearch data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to query Elasticsearch data: {str(e)}")
        
        @self.mcp.tool()
        async def update_elasticsearch_config(
            config_type: str = Field(..., description="Type of configuration to update"),
            config_data: Dict[str, Any] = Field(..., description="Configuration data"),
            apply_immediately: bool = Field(True, description="Apply configuration immediately")
        ) -> Dict[str, Any]:
            """
            Update Elasticsearch configurations and settings.
            
            Returns update confirmation with:
            - Update status
            - Configuration changes
            - Timestamp information
            - Validation results
            """
            try:
                logger.info("Updating Elasticsearch config", config_type=config_type, apply_immediately=apply_immediately)
                result = await self.service.update_elasticsearch_config(config_type, config_data, apply_immediately)
                logger.info("Elasticsearch config updated successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to update Elasticsearch config", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update Elasticsearch config: {str(e)}")
        
        @self.mcp.tool()
        async def sync_elasticsearch_metrics(
            metric_types: List[str] = Field(["cluster", "node", "index"], description="Types of metrics to sync"),
            time_range: str = Field("1h", description="Time range for metrics"),
            include_historical: bool = Field(False, description="Include historical metrics")
        ) -> Dict[str, Any]:
            """
            Synchronize performance metrics from Elasticsearch.
            
            Returns sync results with:
            - Sync status and progress
            - Metrics data collected
            - Sync duration and performance
            - Error details if any
            """
            try:
                logger.info("Syncing Elasticsearch metrics", metric_types=metric_types, time_range=time_range)
                result = await self.service.sync_elasticsearch_metrics(metric_types, time_range, include_historical)
                logger.info("Elasticsearch metrics synced successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to sync Elasticsearch metrics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync Elasticsearch metrics: {str(e)}")
        
        @self.mcp.tool()
        async def process_elasticsearch_analytics(
            analytics_data: List[Dict[str, Any]] = Field(..., description="Analytics data to process"),
            processing_type: str = Field("aggregation", description="Type of processing"),
            output_format: str = Field("json", description="Output format for results")
        ) -> Dict[str, Any]:
            """
            Process analytics and reporting data from Elasticsearch.
            
            Returns processing results with:
            - Processing status
            - Processed data
            - Processing metrics
            - Error details if any
            """
            try:
                logger.info("Processing Elasticsearch analytics", data_count=len(analytics_data), processing_type=processing_type)
                result = await self.service.process_elasticsearch_analytics(analytics_data, processing_type, output_format)
                logger.info("Elasticsearch analytics processed successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to process Elasticsearch analytics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to process Elasticsearch analytics: {str(e)}")
        
        @self.mcp.tool()
        async def get_elasticsearch_health_status() -> Dict[str, Any]:
            """
            Get Elasticsearch integration health status.
            
            Returns health status including:
            - Connection status
            - Cluster health
            - Service availability
            - Performance metrics
            """
            try:
                logger.info("Getting Elasticsearch health status")
                result = await self.service.get_elasticsearch_health_status()
                logger.info("Elasticsearch health status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get Elasticsearch health status", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get Elasticsearch health status: {str(e)}")
        
        @self.mcp.tool()
        async def get_elasticsearch_performance_metrics(
            time_range: str = Field("1h", description="Time range for metrics"),
            metric_types: List[str] = Field(["response_time", "throughput", "error_rate"], description="Types of metrics")
        ) -> Dict[str, Any]:
            """
            Get performance metrics for Elasticsearch operations.
            
            Returns performance metrics including:
            - Response time statistics
            - Throughput metrics
            - Error rates and patterns
            - Resource utilization
            """
            try:
                logger.info("Getting Elasticsearch performance metrics", time_range=time_range, metric_types=metric_types)
                result = await self.service.get_elasticsearch_performance_metrics(time_range, metric_types)
                logger.info("Elasticsearch performance metrics retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get Elasticsearch performance metrics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get Elasticsearch performance metrics: {str(e)}")
        
        @self.mcp.tool()
        async def get_elasticsearch_system_status() -> Dict[str, Any]:
            """
            Get complete Elasticsearch system status.
            
            Returns system status including:
            - Overall system health
            - Component status
            - Performance metrics
            - Configuration status
            """
            try:
                logger.info("Getting Elasticsearch system status")
                result = await self.service.get_elasticsearch_system_status()
                logger.info("Elasticsearch system status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get Elasticsearch system status", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get Elasticsearch system status: {str(e)}")
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and observability tools."""
        
        @self.mcp.tool()
        async def get_metrics_summary(duration_minutes: int = 60) -> Dict[str, Any]:
            """
            Get comprehensive metrics summary for monitoring and observability.
            
            Args:
                duration_minutes: Time period for metrics summary (default: 60 minutes)
                
            Returns:
                Metrics summary including response times, error rates, and business metrics
            """
            try:
                logger.info("Getting metrics summary", duration_minutes=duration_minutes)
                result = await self.service.get_metrics_summary(duration_minutes)
                logger.info("Metrics summary retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get metrics summary", error=str(e))
                return {"error": f"Failed to get metrics summary: {str(e)}"}
        
        @self.mcp.tool()
        async def get_performance_recommendations() -> Dict[str, Any]:
            """
            Get performance optimization recommendations based on current metrics.
            
            Returns:
                Performance recommendations for database, caching, and response time optimization
            """
            try:
                logger.info("Getting performance recommendations")
                
                recommendations = []
                
                # Check database performance
                if self.db_manager:
                    try:
                        db_stats = await self.db_manager.get_query_stats()
                        
                        if db_stats["avg_execution_time"] > 0.5:
                            recommendations.append({
                                "area": "Database",
                                "issue": "Slow query execution",
                                "current_value": f"{db_stats['avg_execution_time']:.3f}s",
                                "recommendation": "Consider adding database indexes or optimizing queries",
                                "priority": "high"
                            })
                        
                        if db_stats["cache_hit_rate"] < 80:
                            recommendations.append({
                                "area": "Caching",
                                "issue": "Low cache hit rate",
                                "current_value": f"{db_stats['cache_hit_rate']:.1f}%",
                                "recommendation": "Increase cache TTL or improve cache key strategy",
                                "priority": "medium"
                            })
                        
                        if db_stats["slow_queries"] > 0:
                            recommendations.append({
                                "area": "Database",
                                "issue": "Slow queries detected",
                                "current_value": f"{db_stats['slow_queries']} queries > 1s",
                                "recommendation": "Review and optimize slow queries",
                                "priority": "high"
                            })
                    except Exception as e:
                        recommendations.append({
                            "area": "Database",
                            "issue": "Unable to get database stats",
                            "current_value": "Unknown",
                            "recommendation": f"Check database connection: {str(e)}",
                            "priority": "medium"
                        })
                
                # Check cache performance
                if self.cache_manager:
                    try:
                        cache_stats = await self.cache_manager.get_stats()
                        
                        if cache_stats["hit_rate"] < 70:
                            recommendations.append({
                                "area": "Redis Cache",
                                "issue": "Low cache hit rate",
                                "current_value": f"{cache_stats['hit_rate']:.1f}%",
                                "recommendation": "Review cache invalidation strategy and TTL settings",
                                "priority": "medium"
                            })
                        
                        if cache_stats["errors"] > 0:
                            recommendations.append({
                                "area": "Redis Cache",
                                "issue": "Cache errors detected",
                                "current_value": f"{cache_stats['errors']} errors",
                                "recommendation": "Check Redis connection and configuration",
                                "priority": "high"
                            })
                    except Exception as e:
                        recommendations.append({
                            "area": "Redis Cache",
                            "issue": "Unable to get cache stats",
                            "current_value": "Unknown",
                            "recommendation": f"Check Redis connection: {str(e)}",
                            "priority": "medium"
                        })
                
                # Elasticsearch-specific recommendations
                recommendations.extend([
                    {
                        "area": "Elasticsearch",
                        "issue": "Index optimization",
                        "current_value": "Monitor via metrics",
                        "recommendation": "Regular index optimization and force merge operations",
                        "priority": "medium"
                    },
                    {
                        "area": "Elasticsearch",
                        "issue": "Query performance",
                        "current_value": "Monitor via metrics",
                        "recommendation": "Optimize search queries and use appropriate analyzers",
                        "priority": "high"
                    },
                    {
                        "area": "Elasticsearch",
                        "issue": "Cluster health",
                        "current_value": "Monitor via health checks",
                        "recommendation": "Monitor cluster health and node status regularly",
                        "priority": "high"
                    }
                ])
                
                result = {
                    "recommendations": recommendations,
                    "total_recommendations": len(recommendations),
                    "high_priority": len([r for r in recommendations if r["priority"] == "high"]),
                    "medium_priority": len([r for r in recommendations if r["priority"] == "medium"]),
                    "low_priority": len([r for r in recommendations if r["priority"] == "low"]),
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("Performance recommendations retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get performance recommendations", error=str(e))
                return {"error": f"Failed to get performance recommendations: {str(e)}"}
        
        @self.mcp.tool()
        async def get_health_status() -> Dict[str, Any]:
            """
            Get current health status of all system components.
            
            Returns:
                Health status including database, cache, and service health
            """
            try:
                logger.info("Getting health status")
                result = await self.service.get_health_status()
                logger.info("Health status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get health status", error=str(e))
                return {"error": f"Failed to get health status: {str(e)}"}
        
        @self.mcp.tool()
        async def get_alerts() -> Dict[str, Any]:
            """
            Get current active alerts and alert configuration.
            
            Returns:
                Active alerts and alert thresholds configuration
            """
            try:
                logger.info("Getting alerts")
                result = await self.service.get_alerts()
                logger.info("Alerts retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get alerts", error=str(e))
                return {"error": f"Failed to get alerts: {str(e)}"}
        
        @self.mcp.tool()
        async def get_system_status() -> Dict[str, Any]:
            """
            Get comprehensive system status including metrics, health, and alerts.
            
            Returns:
                Complete system status for monitoring dashboards
            """
            try:
                logger.info("Getting system status")
                
                # Get health status
                health_status = await self.service.get_health_status()
                
                # Get metrics summary
                metrics_summary = await self.service.get_metrics_summary(60)
                
                result = {
                    "system_overview": {
                        "name": "Elasticsearch MCP Server",
                        "version": "1.0.0",
                        "uptime_seconds": 86400,  # Mock uptime
                        "status": health_status.get("status", "unknown")
                    },
                    "components": health_status.get("components", {}),
                    "metrics": metrics_summary,
                    "elasticsearch_info": {
                        "cluster_status": health_status.get("elasticsearch", {}).get("cluster_status", "unknown"),
                        "active_indices": health_status.get("elasticsearch", {}).get("active_indices", 0),
                        "total_documents": health_status.get("elasticsearch", {}).get("total_documents", 0)
                    },
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("System status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get system status", error=str(e))
                return {"error": f"Failed to get system status: {str(e)}"}

    # Add instance methods for testing compatibility
    async def get_health_status(self) -> Dict[str, Any]:
        """Get current health status of all system components."""
        try:
            logger.info("Getting health status")
            result = await self.service.get_health_status()
            logger.info("Health status retrieved successfully")
            return result
        except Exception as e:
            logger.error("Failed to get health status", error=str(e))
            return {"error": f"Failed to get health status: {str(e)}"}

    async def get_alerts(self) -> Dict[str, Any]:
        """Get current active alerts and alert configuration."""
        try:
            logger.info("Getting alerts")
            result = await self.service.get_alerts()
            logger.info("Alerts retrieved successfully")
            return result
        except Exception as e:
            logger.error("Failed to get alerts", error=str(e))
            return {"error": f"Failed to get alerts: {str(e)}"}

    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status including metrics, health, and alerts."""
        try:
            logger.info("Getting system status")
            result = await self.service.get_system_status()
            logger.info("System status retrieved successfully")
            return result
        except Exception as e:
            logger.error("Failed to get system status", error=str(e))
            return {"error": f"Failed to get system status: {str(e)}"}

    async def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get metrics summary for the specified duration."""
        try:
            logger.info("Getting metrics summary", duration_minutes=duration_minutes)
            result = await self.service.get_metrics_summary(duration_minutes)
            logger.info("Metrics summary retrieved successfully")
            return result
        except Exception as e:
            logger.error("Failed to get metrics summary", error=str(e))
            return {"error": f"Failed to get metrics summary: {str(e)}"}


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Initialize database manager (optional - can be None for mock mode)
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    # Initialize cache manager (optional - can be None for mock mode)
    cache_config = CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    server = ElasticsearchMCPServer(db_manager=db_manager, cache_manager=cache_manager)
    # FastMCP creates its own FastAPI app
    return server.mcp.http_app()


def main():
    """Main entry point for the MCP server."""
    import uvicorn
    
    app = create_app()
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )


if __name__ == "__main__":
    main()
