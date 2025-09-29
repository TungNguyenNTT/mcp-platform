"""
Performance Service

Handles Elasticsearch performance monitoring, optimization, and metrics collection.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import structlog

from .models import PerformanceRecommendation
from .database import DatabaseManager
from .cache import CacheManager

logger = structlog.get_logger(__name__)


class PerformanceService:
    """Service for Elasticsearch performance monitoring and optimization."""
    
    def __init__(
        self,
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[CacheManager] = None
    ):
        """Initialize the performance service."""
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        self.logger = logger.bind(component="performance")
        self.logger.info("Performance service initialized")
    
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
            
            # Mock performance metrics for development
            result = {
                "time_range": time_range,
                "metric_types": metric_types,
                "search_metrics": {
                    "avg_response_time_ms": 45,
                    "p95_response_time_ms": 120,
                    "p99_response_time_ms": 250,
                    "total_requests": 1500,
                    "error_rate_percent": 0.5,
                    "cache_hit_rate_percent": 85.2
                },
                "index_metrics": {
                    "avg_indexing_time_ms": 25,
                    "indexing_throughput_docs_per_second": 1000,
                    "indexing_error_rate_percent": 0.2,
                    "total_documents_indexed": 50000
                },
                "cluster_metrics": {
                    "cluster_health_score": 95.5,
                    "active_shards": 30,
                    "unassigned_shards": 0,
                    "relocating_shards": 1,
                    "avg_cpu_usage_percent": 42.3,
                    "avg_memory_usage_percent": 67.8
                },
                "performance_metrics": {
                    "throughput_requests_per_second": 12.5,
                    "concurrent_connections": 25,
                    "queue_depth": 3,
                    "gc_pause_time_ms": 15.2
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Elasticsearch performance metrics retrieved")
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get Elasticsearch performance metrics", error=str(e))
            raise
    
    async def analyze_performance_bottlenecks(self) -> List[PerformanceRecommendation]:
        """Analyze performance bottlenecks and generate recommendations."""
        try:
            self.logger.info("Analyzing performance bottlenecks")
            
            recommendations = []
            
            # Get current performance metrics
            metrics = await self.get_elasticsearch_performance_metrics()
            
            # Analyze search performance
            search_metrics = metrics.get("search_metrics", {})
            if search_metrics.get("avg_response_time_ms", 0) > 100:
                recommendations.append(PerformanceRecommendation(
                    area="Search Performance",
                    issue="High average response time",
                    current_value=f"{search_metrics.get('avg_response_time_ms', 0)}ms",
                    recommendation="Consider optimizing search queries, adding more replicas, or increasing heap size",
                    priority="high",
                    expected_impact="Reduce response time by 30-50%"
                ))
            
            if search_metrics.get("cache_hit_rate_percent", 100) < 80:
                recommendations.append(PerformanceRecommendation(
                    area="Caching",
                    issue="Low cache hit rate",
                    current_value=f"{search_metrics.get('cache_hit_rate_percent', 0)}%",
                    recommendation="Increase cache size, optimize cache key strategy, or extend TTL",
                    priority="medium",
                    expected_impact="Improve response time by 20-40%"
                ))
            
            # Analyze indexing performance
            index_metrics = metrics.get("index_metrics", {})
            if index_metrics.get("avg_indexing_time_ms", 0) > 50:
                recommendations.append(PerformanceRecommendation(
                    area="Indexing Performance",
                    issue="Slow indexing operations",
                    current_value=f"{index_metrics.get('avg_indexing_time_ms', 0)}ms",
                    recommendation="Optimize mapping, increase refresh interval, or add more nodes",
                    priority="medium",
                    expected_impact="Improve indexing throughput by 25-40%"
                ))
            
            # Analyze cluster health
            cluster_metrics = metrics.get("cluster_metrics", {})
            if cluster_metrics.get("unassigned_shards", 0) > 0:
                recommendations.append(PerformanceRecommendation(
                    area="Cluster Health",
                    issue="Unassigned shards detected",
                    current_value=f"{cluster_metrics.get('unassigned_shards', 0)} shards",
                    recommendation="Check node availability, disk space, or shard allocation settings",
                    priority="high",
                    expected_impact="Restore cluster health and data availability"
                ))
            
            if cluster_metrics.get("avg_cpu_usage_percent", 0) > 80:
                recommendations.append(PerformanceRecommendation(
                    area="Resource Usage",
                    issue="High CPU usage",
                    current_value=f"{cluster_metrics.get('avg_cpu_usage_percent', 0)}%",
                    recommendation="Add more nodes, optimize queries, or increase hardware resources",
                    priority="high",
                    expected_impact="Reduce CPU pressure and improve stability"
                ))
            
            if cluster_metrics.get("avg_memory_usage_percent", 0) > 85:
                recommendations.append(PerformanceRecommendation(
                    area="Resource Usage",
                    issue="High memory usage",
                    current_value=f"{cluster_metrics.get('avg_memory_usage_percent', 0)}%",
                    recommendation="Increase heap size, optimize field data cache, or add more nodes",
                    priority="high",
                    expected_impact="Prevent out-of-memory errors and improve performance"
                ))
            
            # General recommendations
            if not recommendations:
                recommendations.append(PerformanceRecommendation(
                    area="General",
                    issue="No critical issues detected",
                    current_value="All metrics within normal ranges",
                    recommendation="Continue monitoring and consider proactive optimizations",
                    priority="low",
                    expected_impact="Maintain current performance levels"
                ))
            
            self.logger.info("Performance bottlenecks analyzed", 
                           recommendation_count=len(recommendations))
            
            return recommendations
            
        except Exception as e:
            self.logger.error("Failed to analyze performance bottlenecks", error=str(e))
            raise
    
    async def optimize_query_performance(self, query: str, index_name: str) -> Dict[str, Any]:
        """Analyze and optimize query performance."""
        try:
            self.logger.info("Optimizing query performance", 
                           query=query[:100], 
                           index_name=index_name)
            
            # Mock query optimization for development
            optimizations = []
            
            # Analyze query structure
            if "match_all" in query:
                optimizations.append({
                    "type": "query_structure",
                    "issue": "Using match_all query",
                    "recommendation": "Consider adding specific filters to reduce result set",
                    "impact": "high"
                })
            
            if "size" not in query or json.loads(query).get("size", 10) > 100:
                optimizations.append({
                    "type": "pagination",
                    "issue": "Large result set requested",
                    "recommendation": "Use pagination with smaller page sizes",
                    "impact": "medium"
                })
            
            if "sort" in query:
                optimizations.append({
                    "type": "sorting",
                    "issue": "Sorting on non-indexed field",
                    "recommendation": "Ensure sort fields are indexed or use doc values",
                    "impact": "high"
                })
            
            result = {
                "query": query,
                "index_name": index_name,
                "optimizations": optimizations,
                "estimated_improvement": "20-40% faster execution",
                "recommended_actions": [
                    "Add specific filters to reduce result set",
                    "Use pagination for large result sets",
                    "Ensure sort fields are properly indexed"
                ],
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Query performance optimized", 
                           optimization_count=len(optimizations))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to optimize query performance", error=str(e))
            raise
    
    async def get_index_performance_analysis(self, index_name: str) -> Dict[str, Any]:
        """Get detailed performance analysis for a specific index."""
        try:
            self.logger.info("Getting index performance analysis", index_name=index_name)
            
            # Mock index performance analysis for development
            result = {
                "index_name": index_name,
                "performance_score": 85.5,
                "metrics": {
                    "search_performance": {
                        "avg_query_time_ms": 35,
                        "p95_query_time_ms": 95,
                        "query_volume_per_hour": 500,
                        "cache_hit_rate_percent": 88.2
                    },
                    "indexing_performance": {
                        "avg_indexing_time_ms": 20,
                        "indexing_throughput_docs_per_second": 1200,
                        "indexing_errors_per_hour": 2,
                        "refresh_interval_ms": 1000
                    },
                    "storage_performance": {
                        "index_size_bytes": 1073741824,
                        "document_count": 100000,
                        "avg_document_size_bytes": 1024,
                        "compression_ratio": 0.75
                    }
                },
                "recommendations": [
                    {
                        "type": "search_optimization",
                        "priority": "medium",
                        "description": "Consider adding more replicas to improve search performance",
                        "expected_improvement": "15-25% faster searches"
                    },
                    {
                        "type": "indexing_optimization",
                        "priority": "low",
                        "description": "Current indexing performance is good, monitor for degradation",
                        "expected_improvement": "Maintain current performance"
                    }
                ],
                "health_indicators": {
                    "overall_health": "good",
                    "search_health": "good",
                    "indexing_health": "excellent",
                    "storage_health": "good"
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Index performance analysis completed", 
                           index_name=index_name,
                           performance_score=result["performance_score"])
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get index performance analysis", error=str(e))
            raise
    
    async def generate_performance_report(
        self, 
        time_range: str = "24h",
        include_recommendations: bool = True
    ) -> Dict[str, Any]:
        """Generate comprehensive performance report."""
        try:
            self.logger.info("Generating performance report", 
                           time_range=time_range,
                           include_recommendations=include_recommendations)
            
            # Get performance metrics
            metrics = await self.get_elasticsearch_performance_metrics(time_range)
            
            # Get performance recommendations
            recommendations = []
            if include_recommendations:
                recommendations = await self.analyze_performance_bottlenecks()
            
            # Calculate performance score
            performance_score = self._calculate_performance_score(metrics)
            
            result = {
                "report_id": str(uuid4()),
                "time_range": time_range,
                "generated_at": datetime.utcnow().isoformat(),
                "performance_score": performance_score,
                "summary": {
                    "overall_status": "good" if performance_score > 80 else "needs_attention",
                    "critical_issues": len([r for r in recommendations if r.priority == "high"]),
                    "warnings": len([r for r in recommendations if r.priority == "medium"]),
                    "total_recommendations": len(recommendations)
                },
                "metrics": metrics,
                "recommendations": [r.model_dump() for r in recommendations] if recommendations else [],
                "trends": {
                    "response_time_trend": "stable",
                    "throughput_trend": "increasing",
                    "error_rate_trend": "decreasing"
                },
                "next_review_date": (datetime.utcnow() + timedelta(days=7)).isoformat()
            }
            
            self.logger.info("Performance report generated", 
                           report_id=result["report_id"],
                           performance_score=performance_score)
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to generate performance report", error=str(e))
            raise
    
    def _calculate_performance_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate overall performance score based on metrics."""
        try:
            score = 100.0
            
            # Search performance factors
            search_metrics = metrics.get("search_metrics", {})
            avg_response_time = search_metrics.get("avg_response_time_ms", 0)
            if avg_response_time > 100:
                score -= min(20, (avg_response_time - 100) / 10)
            
            error_rate = search_metrics.get("error_rate_percent", 0)
            if error_rate > 1:
                score -= min(15, error_rate * 5)
            
            cache_hit_rate = search_metrics.get("cache_hit_rate_percent", 100)
            if cache_hit_rate < 80:
                score -= min(10, (80 - cache_hit_rate) / 2)
            
            # Cluster health factors
            cluster_metrics = metrics.get("cluster_metrics", {})
            unassigned_shards = cluster_metrics.get("unassigned_shards", 0)
            if unassigned_shards > 0:
                score -= min(25, unassigned_shards * 5)
            
            cpu_usage = cluster_metrics.get("avg_cpu_usage_percent", 0)
            if cpu_usage > 80:
                score -= min(15, (cpu_usage - 80) / 2)
            
            memory_usage = cluster_metrics.get("avg_memory_usage_percent", 0)
            if memory_usage > 85:
                score -= min(20, (memory_usage - 85) / 2)
            
            return max(0, min(100, score))
            
        except Exception as e:
            self.logger.error("Failed to calculate performance score", error=str(e))
            return 50.0  # Default score if calculation fails
