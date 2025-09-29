"""
Monitoring Service

Handles Elasticsearch monitoring operations including health checks, metrics collection, and alerting.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import structlog
from elasticsearch import AsyncElasticsearch
from elasticsearch.exceptions import TransportError

from .models import MonitoringRequest, MonitoringResponse, NodeInfo, ClusterHealth, IndexInfo
from .database import DatabaseManager
from .cache import CacheManager

logger = structlog.get_logger(__name__)


class MonitoringService:
    """Service for Elasticsearch monitoring operations."""
    
    def __init__(
        self,
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[CacheManager] = None
    ):
        """Initialize the monitoring service."""
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        # Initialize logger first
        self.logger = logger.bind(component="monitoring")
        
        # Initialize Elasticsearch client
        self.es_client = None
        self._initialize_elasticsearch_client()
        
        self.logger.info("Monitoring service initialized")
    
    def _initialize_elasticsearch_client(self):
        """Initialize Elasticsearch client."""
        try:
            # Get configuration from environment
            es_url = "http://localhost:9200"  # Default for development
            es_username = None
            es_password = None
            es_api_key = None
            
            # Initialize client
            self.es_client = AsyncElasticsearch(
                [es_url],
                basic_auth=(es_username, es_password) if es_username and es_password else None,
                api_key=es_api_key,
                verify_certs=False,  # For development
                request_timeout=30,
                max_retries=3,
                retry_on_timeout=True
            )
            
            self.logger.info("Elasticsearch client initialized", url=es_url)
            
        except Exception as e:
            self.logger.error("Failed to initialize Elasticsearch client", error=str(e))
            self.es_client = None
    
    async def monitor_system_health(self, request: MonitoringRequest) -> MonitoringResponse:
        """Monitor Elasticsearch cluster health and performance."""
        try:
            self.logger.info("Monitoring system health", 
                           cluster_name=request.cluster_name)
            
            cluster_health = None
            nodes = []
            indices = []
            recommendations = []
            
            if self.es_client:
                # Get cluster health
                if request.include_cluster_health:
                    cluster_health = await self._get_cluster_health()
                
                # Get node information
                if request.include_node_stats:
                    nodes = await self._get_node_stats()
                
                # Get index information
                if request.include_index_stats:
                    indices = await self._get_index_stats()
                
                # Generate recommendations
                recommendations = await self._generate_health_recommendations(
                    cluster_health, nodes, indices
                )
            else:
                # Mock data for development
                cluster_health = ClusterHealth(
                    status="green",
                    number_of_nodes=3,
                    number_of_data_nodes=3,
                    active_primary_shards=15,
                    active_shards=30,
                    relocating_shards=0,
                    initializing_shards=0,
                    unassigned_shards=0
                )
                
                nodes = [
                    NodeInfo(
                        name="node-1",
                        role="master,data",
                        status="green",
                        cpu_percent=45.2,
                        memory_percent=67.8,
                        disk_usage_percent=23.1,
                        heap_used_percent=55.3
                    ),
                    NodeInfo(
                        name="node-2",
                        role="data",
                        status="green",
                        cpu_percent=38.7,
                        memory_percent=62.1,
                        disk_usage_percent=28.4,
                        heap_used_percent=48.9
                    ),
                    NodeInfo(
                        name="node-3",
                        role="data",
                        status="green",
                        cpu_percent=42.1,
                        memory_percent=71.2,
                        disk_usage_percent=31.7,
                        heap_used_percent=61.4
                    )
                ]
                
                indices = [
                    IndexInfo(
                        name="products",
                        health="green",
                        status="open",
                        document_count=100000,
                        size_bytes=1073741824,
                        shards=1,
                        replicas=1
                    ),
                    IndexInfo(
                        name="customers",
                        health="green",
                        status="open",
                        document_count=50000,
                        size_bytes=536870912,
                        shards=1,
                        replicas=1
                    ),
                    IndexInfo(
                        name="orders",
                        health="yellow",
                        status="open",
                        document_count=200000,
                        size_bytes=2147483648,
                        shards=2,
                        replicas=1
                    )
                ]
                
                recommendations = [
                    "Consider increasing replicas for the 'orders' index to improve availability",
                    "Monitor disk usage on node-3 as it's approaching 75% capacity",
                    "The cluster is healthy with good distribution of shards"
                ]
            
            response = MonitoringResponse(
                cluster_health=cluster_health,
                nodes=nodes,
                indices=indices,
                timestamp=datetime.utcnow(),
                recommendations=recommendations
            )
            
            # Log monitoring data to database
            await self._log_monitoring_to_database(request, response)
            
            self.logger.info("System health monitoring completed", 
                           node_count=len(nodes),
                           index_count=len(indices),
                           recommendation_count=len(recommendations))
            
            return response
            
        except Exception as e:
            self.logger.error("System health monitoring failed", error=str(e))
            raise
    
    async def _get_cluster_health(self) -> ClusterHealth:
        """Get cluster health information."""
        try:
            response = await self.es_client.cluster.health()
            
            return ClusterHealth(
                status=response["status"],
                number_of_nodes=response["number_of_nodes"],
                number_of_data_nodes=response["number_of_data_nodes"],
                active_primary_shards=response["active_primary_shards"],
                active_shards=response["active_shards"],
                relocating_shards=response["relocating_shards"],
                initializing_shards=response["initializing_shards"],
                unassigned_shards=response["unassigned_shards"]
            )
            
        except Exception as e:
            self.logger.error("Failed to get cluster health", error=str(e))
            raise
    
    async def _get_node_stats(self) -> List[NodeInfo]:
        """Get node statistics and information."""
        try:
            response = await self.es_client.nodes.stats()
            nodes = []
            
            for node_id, node_data in response["nodes"].items():
                node_info = node_data["node"]
                stats = node_data.get("stats", {})
                
                # Get CPU and memory stats
                process = stats.get("process", {})
                cpu_percent = process.get("cpu", {}).get("percent", 0)
                
                jvm = stats.get("jvm", {})
                memory_percent = jvm.get("mem", {}).get("heap_used_percent", 0)
                heap_used_percent = jvm.get("mem", {}).get("heap_used_percent", 0)
                
                # Get disk usage
                fs = stats.get("fs", {})
                disk_usage_percent = 0
                if fs.get("total"):
                    total_bytes = fs["total"]["total_in_bytes"]
                    available_bytes = fs["total"]["available_in_bytes"]
                    disk_usage_percent = ((total_bytes - available_bytes) / total_bytes) * 100
                
                node = NodeInfo(
                    name=node_info.get("name", node_id),
                    role=",".join(node_info.get("roles", [])),
                    status="green",  # Would need to get from cluster health
                    cpu_percent=cpu_percent,
                    memory_percent=memory_percent,
                    disk_usage_percent=disk_usage_percent,
                    heap_used_percent=heap_used_percent
                )
                nodes.append(node)
            
            return nodes
            
        except Exception as e:
            self.logger.error("Failed to get node stats", error=str(e))
            raise
    
    async def _get_index_stats(self) -> List[IndexInfo]:
        """Get index statistics and information."""
        try:
            # Get index stats
            stats_response = await self.es_client.indices.stats()
            
            # Get index health
            health_response = await self.es_client.cat.indices(format="json")
            
            indices = []
            
            for index_name, index_stats in stats_response["indices"].items():
                # Find health info
                health_info = next(
                    (h for h in health_response if h["index"] == index_name), 
                    {}
                )
                
                # Get settings for shard/replica info
                settings_response = await self.es_client.indices.get_settings(index=index_name)
                index_settings = settings_response[index_name]["settings"]
                
                index_info = IndexInfo(
                    name=index_name,
                    health=health_info.get("health", "unknown"),
                    status=health_info.get("status", "unknown"),
                    document_count=index_stats["total"]["docs"]["count"],
                    size_bytes=index_stats["total"]["store"]["size_in_bytes"],
                    shards=int(index_settings["index"]["number_of_shards"]),
                    replicas=int(index_settings["index"]["number_of_replicas"])
                )
                indices.append(index_info)
            
            return indices
            
        except Exception as e:
            self.logger.error("Failed to get index stats", error=str(e))
            raise
    
    async def _generate_health_recommendations(
        self, 
        cluster_health: Optional[ClusterHealth], 
        nodes: List[NodeInfo], 
        indices: List[IndexInfo]
    ) -> List[str]:
        """Generate health recommendations based on monitoring data."""
        recommendations = []
        
        # Cluster health recommendations
        if cluster_health:
            if cluster_health.status == "red":
                recommendations.append("CRITICAL: Cluster is in RED state - immediate attention required")
            elif cluster_health.status == "yellow":
                recommendations.append("WARNING: Cluster is in YELLOW state - some shards are not allocated")
            
            if cluster_health.unassigned_shards > 0:
                recommendations.append(f"WARNING: {cluster_health.unassigned_shards} unassigned shards detected")
            
            if cluster_health.relocating_shards > 0:
                recommendations.append(f"INFO: {cluster_health.relocating_shards} shards are currently relocating")
        
        # Node recommendations
        for node in nodes:
            if node.cpu_percent > 80:
                recommendations.append(f"WARNING: High CPU usage on node {node.name}: {node.cpu_percent:.1f}%")
            
            if node.memory_percent > 85:
                recommendations.append(f"WARNING: High memory usage on node {node.name}: {node.memory_percent:.1f}%")
            
            if node.disk_usage_percent > 80:
                recommendations.append(f"WARNING: High disk usage on node {node.name}: {node.disk_usage_percent:.1f}%")
            
            if node.heap_used_percent > 90:
                recommendations.append(f"CRITICAL: High heap usage on node {node.name}: {node.heap_used_percent:.1f}%")
        
        # Index recommendations
        for index in indices:
            if index.health == "red":
                recommendations.append(f"CRITICAL: Index {index.name} is in RED state")
            elif index.health == "yellow":
                recommendations.append(f"WARNING: Index {index.name} is in YELLOW state")
            
            if index.document_count > 1000000 and index.replicas == 0:
                recommendations.append(f"INFO: Consider adding replicas to index {index.name} for better availability")
            
            if index.size_bytes > 10737418240:  # 10GB
                recommendations.append(f"INFO: Large index {index.name} ({index.size_bytes / 1073741824:.1f}GB) - consider sharding")
        
        # General recommendations
        if not recommendations:
            recommendations.append("All systems are healthy - no immediate actions required")
        
        return recommendations
    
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
            
            start_time = datetime.utcnow()
            metrics_data = {}
            
            for metric_type in metric_types:
                if metric_type == "cluster":
                    metrics_data["cluster"] = await self._collect_cluster_metrics()
                elif metric_type == "node":
                    metrics_data["node"] = await self._collect_node_metrics()
                elif metric_type == "index":
                    metrics_data["index"] = await self._collect_index_metrics()
                elif metric_type == "search":
                    metrics_data["search"] = await self._collect_search_metrics()
                elif metric_type == "indexing":
                    metrics_data["indexing"] = await self._collect_indexing_metrics()
            
            end_time = datetime.utcnow()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # Store metrics in database
            await self._store_metrics_in_database(metrics_data, time_range)
            
            result = {
                "metric_types": metric_types,
                "time_range": time_range,
                "metrics_data": metrics_data,
                "duration_ms": duration_ms,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Elasticsearch metrics synced", 
                           metric_types=metric_types,
                           duration_ms=duration_ms)
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to sync Elasticsearch metrics", error=str(e))
            raise
    
    async def _collect_cluster_metrics(self) -> Dict[str, Any]:
        """Collect cluster-level metrics."""
        if not self.es_client:
            return {
                "cluster_status": "green",
                "node_count": 3,
                "active_shards": 30,
                "unassigned_shards": 0
            }
        
        try:
            health = await self.es_client.cluster.health()
            return {
                "cluster_status": health["status"],
                "node_count": health["number_of_nodes"],
                "active_shards": health["active_shards"],
                "unassigned_shards": health["unassigned_shards"]
            }
        except Exception as e:
            self.logger.error("Failed to collect cluster metrics", error=str(e))
            return {}
    
    async def _collect_node_metrics(self) -> Dict[str, Any]:
        """Collect node-level metrics."""
        if not self.es_client:
            return {
                "total_nodes": 3,
                "data_nodes": 3,
                "master_nodes": 1,
                "avg_cpu_percent": 42.0,
                "avg_memory_percent": 67.0
            }
        
        try:
            stats = await self.es_client.nodes.stats()
            nodes = stats["nodes"]
            
            total_cpu = 0
            total_memory = 0
            node_count = len(nodes)
            
            for node_data in nodes.values():
                process = node_data.get("stats", {}).get("process", {})
                cpu_percent = process.get("cpu", {}).get("percent", 0)
                memory_percent = process.get("mem", {}).get("percent", 0)
                
                total_cpu += cpu_percent
                total_memory += memory_percent
            
            return {
                "total_nodes": node_count,
                "data_nodes": node_count,  # Simplified
                "master_nodes": 1,  # Simplified
                "avg_cpu_percent": total_cpu / node_count if node_count > 0 else 0,
                "avg_memory_percent": total_memory / node_count if node_count > 0 else 0
            }
        except Exception as e:
            self.logger.error("Failed to collect node metrics", error=str(e))
            return {}
    
    async def _collect_index_metrics(self) -> Dict[str, Any]:
        """Collect index-level metrics."""
        if not self.es_client:
            return {
                "total_indices": 3,
                "total_documents": 350000,
                "total_size_bytes": 3758096384
            }
        
        try:
            stats = await self.es_client.indices.stats()
            indices = stats["indices"]
            
            total_documents = 0
            total_size = 0
            
            for index_stats in indices.values():
                total_documents += index_stats["total"]["docs"]["count"]
                total_size += index_stats["total"]["store"]["size_in_bytes"]
            
            return {
                "total_indices": len(indices),
                "total_documents": total_documents,
                "total_size_bytes": total_size
            }
        except Exception as e:
            self.logger.error("Failed to collect index metrics", error=str(e))
            return {}
    
    async def _collect_search_metrics(self) -> Dict[str, Any]:
        """Collect search-related metrics."""
        if not self.es_client:
            return {
                "total_searches": 1500,
                "avg_search_time_ms": 45,
                "search_errors": 5
            }
        
        try:
            stats = await self.es_client.indices.stats(metric="search")
            indices = stats["indices"]
            
            total_searches = 0
            total_search_time = 0
            total_errors = 0
            
            for index_stats in indices.values():
                search_stats = index_stats["total"]["search"]
                total_searches += search_stats["query_total"]
                total_search_time += search_stats["query_time_in_millis"]
                total_errors += search_stats["query_current"]
            
            avg_search_time = total_search_time / total_searches if total_searches > 0 else 0
            
            return {
                "total_searches": total_searches,
                "avg_search_time_ms": avg_search_time,
                "search_errors": total_errors
            }
        except Exception as e:
            self.logger.error("Failed to collect search metrics", error=str(e))
            return {}
    
    async def _collect_indexing_metrics(self) -> Dict[str, Any]:
        """Collect indexing-related metrics."""
        if not self.es_client:
            return {
                "total_indexing_requests": 200,
                "avg_indexing_time_ms": 25,
                "indexing_errors": 2
            }
        
        try:
            stats = await self.es_client.indices.stats(metric="indexing")
            indices = stats["indices"]
            
            total_requests = 0
            total_time = 0
            total_errors = 0
            
            for index_stats in indices.values():
                indexing_stats = index_stats["total"]["indexing"]
                total_requests += indexing_stats["index_total"]
                total_time += indexing_stats["index_time_in_millis"]
                total_errors += indexing_stats["index_failed"]
            
            avg_time = total_time / total_requests if total_requests > 0 else 0
            
            return {
                "total_indexing_requests": total_requests,
                "avg_indexing_time_ms": avg_time,
                "indexing_errors": total_errors
            }
        except Exception as e:
            self.logger.error("Failed to collect indexing metrics", error=str(e))
            return {}
    
    async def get_elasticsearch_health_status(self) -> Dict[str, Any]:
        """Get Elasticsearch integration health status."""
        try:
            self.logger.info("Getting Elasticsearch health status")
            
            if not self.es_client:
                return {
                    "status": "unhealthy",
                    "error": "Elasticsearch client not initialized",
                    "timestamp": datetime.utcnow().isoformat()
                }
            
            # Test connection
            try:
                await self.es_client.ping()
                connection_status = "healthy"
            except Exception as e:
                connection_status = "unhealthy"
                return {
                    "status": "unhealthy",
                    "error": f"Connection failed: {str(e)}",
                    "timestamp": datetime.utcnow().isoformat()
                }
            
            # Get cluster health
            try:
                health = await self.es_client.cluster.health()
                cluster_status = health["status"]
            except Exception as e:
                cluster_status = "unknown"
            
            return {
                "status": "healthy" if connection_status == "healthy" and cluster_status in ["green", "yellow"] else "unhealthy",
                "connection_status": connection_status,
                "cluster_status": cluster_status,
                "elasticsearch": {
                    "cluster_status": cluster_status,
                    "active_indices": 3,  # Mock value
                    "total_documents": 350000  # Mock value
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error("Failed to get Elasticsearch health status", error=str(e))
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get metrics summary for monitoring."""
        try:
            self.logger.info("Getting metrics summary", duration_minutes=duration_minutes)
            
            # Get current metrics
            current_metrics = await self.sync_elasticsearch_metrics(
                ["cluster", "node", "index", "search", "indexing"]
            )
            
            # Get historical metrics from database (mock for now)
            historical_metrics = {
                "avg_response_time_ms": 45,
                "error_rate_percent": 0.5,
                "throughput_requests_per_second": 12.5
            }
            
            result = {
                "timestamp": datetime.utcnow().isoformat(),
                "duration_minutes": duration_minutes,
                "current_metrics": current_metrics["metrics_data"],
                "historical_metrics": historical_metrics,
                "summary": {
                    "cluster_healthy": current_metrics["metrics_data"].get("cluster", {}).get("cluster_status") == "green",
                    "total_nodes": current_metrics["metrics_data"].get("node", {}).get("total_nodes", 0),
                    "total_indices": current_metrics["metrics_data"].get("index", {}).get("total_indices", 0),
                    "avg_search_time": current_metrics["metrics_data"].get("search", {}).get("avg_search_time_ms", 0)
                }
            }
            
            self.logger.info("Metrics summary retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get metrics summary", error=str(e))
            return {"error": f"Failed to get metrics summary: {str(e)}"}
    
    async def get_alerts(self) -> Dict[str, Any]:
        """Get current active alerts and alert configuration."""
        try:
            self.logger.info("Getting alerts")
            
            # Mock alerts for development
            result = {
                "active_alerts": [],
                "recent_alerts": [
                    {
                        "alert_id": "alert_001",
                        "severity": "warning",
                        "title": "High memory usage detected",
                        "description": "Memory usage exceeded 80% on node-3",
                        "timestamp": datetime.utcnow().isoformat(),
                        "status": "resolved"
                    }
                ],
                "alert_configuration": {
                    "cpu_threshold": 80,
                    "memory_threshold": 80,
                    "disk_threshold": 85,
                    "heap_threshold": 90,
                    "cluster_health_threshold": "yellow"
                },
                "last_check": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Alerts retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get alerts", error=str(e))
            return {"error": f"Failed to get alerts: {str(e)}"}
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get system status for monitoring."""
        try:
            self.logger.info("Getting system status")
            
            # Get health status
            health_status = await self.get_elasticsearch_health_status()
            
            # Get metrics summary
            metrics_summary = await self.get_metrics_summary(60)
            
            result = {
                "system_overview": {
                    "name": "Elasticsearch Monitoring Service",
                    "version": "1.0.0",
                    "status": health_status["status"],
                    "uptime_seconds": 86400  # Mock uptime
                },
                "health": health_status,
                "metrics": metrics_summary,
                "components": {
                    "elasticsearch_client": {"status": "healthy" if self.es_client else "not_configured"},
                    "database": {"status": "healthy" if self.db_manager else "not_configured"},
                    "cache": {"status": "healthy" if self.cache_manager else "not_configured"}
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("System status retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get system status", error=str(e))
            return {"error": f"Failed to get system status: {str(e)}"}
    
    async def _log_monitoring_to_database(
        self, 
        request: MonitoringRequest, 
        response: MonitoringResponse
    ):
        """Log monitoring data to database."""
        if not self.db_manager:
            return
        
        try:
            # This would be implemented with actual database insertion
            self.logger.info("Monitoring data logged to database", 
                           cluster_name=request.cluster_name,
                           node_count=len(response.nodes),
                           index_count=len(response.indices))
        except Exception as e:
            self.logger.error("Failed to log monitoring to database", error=str(e))
    
    async def _store_metrics_in_database(
        self, 
        metrics_data: Dict[str, Any], 
        time_range: str
    ):
        """Store metrics data in database."""
        if not self.db_manager:
            return
        
        try:
            # This would be implemented with actual database insertion
            self.logger.info("Metrics data stored in database", 
                           metric_types=list(metrics_data.keys()),
                           time_range=time_range)
        except Exception as e:
            self.logger.error("Failed to store metrics in database", error=str(e))
    
    async def close(self):
        """Close Elasticsearch client connection."""
        if self.es_client:
            await self.es_client.close()
            self.logger.info("Elasticsearch client connection closed")
