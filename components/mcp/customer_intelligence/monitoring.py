"""
Customer Intelligence Monitoring Service
Handles metrics collection, health checks, and monitoring for customer intelligence operations.
"""

import asyncio
import logging
import time
from datetime import datetime, timezone, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import structlog

logger = structlog.get_logger(__name__)


class MetricType(Enum):
    """Metric type enumeration."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


class Metric:
    """Metric data model."""
    
    def __init__(self, name: str, value: float, metric_type: MetricType, labels: Optional[Dict[str, str]] = None, timestamp: Optional[datetime] = None):
        """Initialize metric."""
        self.name = name
        self.value = value
        self.metric_type = metric_type
        self.labels = labels or {}
        self.timestamp = timestamp or datetime.now(timezone.utc)
        self.id = str(uuid4())


class MetricsCollector:
    """Metrics collector for customer intelligence operations."""
    
    def __init__(self, retention_hours: int = 24):
        """Initialize the metrics collector."""
        self.logger = logger.bind(service="metrics_collector")
        self.retention_hours = retention_hours
        self.metrics: List[Metric] = []
        self._cleanup_task = None
        self._initialized = False
    
    def _start_cleanup_task(self):
        """Start the cleanup task for old metrics."""
        if not self._initialized:
            try:
                loop = asyncio.get_running_loop()
                if self._cleanup_task is None or self._cleanup_task.done():
                    self._cleanup_task = asyncio.create_task(self._cleanup_old_metrics())
                self._initialized = True
            except RuntimeError:
                # No event loop running, skip cleanup task initialization
                self.logger.debug("No event loop running, skipping cleanup task initialization")
    
    async def _cleanup_old_metrics(self):
        """Clean up old metrics to prevent memory leaks."""
        while True:
            try:
                await asyncio.sleep(3600)  # Run every hour
                
                cutoff_time = datetime.now(timezone.utc) - timedelta(hours=self.retention_hours)
                initial_count = len(self.metrics)
                
                self.metrics = [m for m in self.metrics if m.timestamp > cutoff_time]
                
                removed_count = initial_count - len(self.metrics)
                if removed_count > 0:
                    self.logger.debug("Cleaned up old metrics", removed_count=removed_count, remaining_count=len(self.metrics))
                
            except Exception as e:
                self.logger.error("Failed to cleanup old metrics", error=str(e))
    
    def record_metric(self, name: str, value: float, metric_type: MetricType, labels: Optional[Dict[str, str]] = None):
        """Record a metric."""
        try:
            metric = Metric(name, value, metric_type, labels)
            self.metrics.append(metric)
            
            self.logger.debug("Metric recorded", name=name, value=value, metric_type=metric_type.value, labels=labels)
            
        except Exception as e:
            self.logger.error("Failed to record metric", name=name, error=str(e))
    
    def get_metrics(self, name: Optional[str] = None, metric_type: Optional[MetricType] = None, 
                   start_time: Optional[datetime] = None, end_time: Optional[datetime] = None) -> List[Metric]:
        """Get metrics with optional filtering."""
        try:
            filtered_metrics = self.metrics
            
            if name:
                filtered_metrics = [m for m in filtered_metrics if m.name == name]
            
            if metric_type:
                filtered_metrics = [m for m in filtered_metrics if m.metric_type == metric_type]
            
            if start_time:
                filtered_metrics = [m for m in filtered_metrics if m.timestamp >= start_time]
            
            if end_time:
                filtered_metrics = [m for m in filtered_metrics if m.timestamp <= end_time]
            
            return filtered_metrics
            
        except Exception as e:
            self.logger.error("Failed to get metrics", error=str(e))
            return []
    
    def get_metric_summary(self, name: str, start_time: Optional[datetime] = None, end_time: Optional[datetime] = None) -> Dict[str, Any]:
        """Get metric summary statistics."""
        try:
            metrics = self.get_metrics(name=name, start_time=start_time, end_time=end_time)
            
            if not metrics:
                return {"count": 0, "total": 0, "average": 0, "min": 0, "max": 0}
            
            values = [m.value for m in metrics]
            
            return {
                "count": len(values),
                "total": sum(values),
                "average": sum(values) / len(values),
                "min": min(values),
                "max": max(values),
                "latest": values[-1] if values else 0
            }
            
        except Exception as e:
            self.logger.error("Failed to get metric summary", name=name, error=str(e))
            return {"count": 0, "total": 0, "average": 0, "min": 0, "max": 0}
    
    def ensure_cleanup_task(self):
        """Ensure cleanup task is running."""
        self._start_cleanup_task()


class MonitoringService:
    """Monitoring service for customer intelligence operations."""
    
    def __init__(self, retention_hours: int = 24):
        """Initialize the monitoring service."""
        self.logger = logger.bind(service="monitoring_service")
        self.metrics_collector = MetricsCollector(retention_hours)
        self.health_checks = {}
        self.alerts = []
        self._monitoring_tasks = []
    
    def record_metric(self, name: str, value: float, metric_type: MetricType, labels: Optional[Dict[str, str]] = None):
        """Record a metric."""
        self.metrics_collector.record_metric(name, value, metric_type, labels)
    
    def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get metrics summary for the specified duration."""
        try:
            end_time = datetime.now(timezone.utc)
            start_time = end_time - timedelta(minutes=duration_minutes)
            
            # Get response time metrics
            response_time_metrics = self.metrics_collector.get_metric_summary(
                "response_time_seconds", start_time, end_time
            )
            
            # Get operation success metrics
            success_metrics = self.metrics_collector.get_metric_summary(
                "operation_success_total", start_time, end_time
            )
            
            # Get operation error metrics
            error_metrics = self.metrics_collector.get_metric_summary(
                "operation_error_total", start_time, end_time
            )
            
            # Calculate error rate
            total_operations = success_metrics["total"] + error_metrics["total"]
            error_rate = (error_metrics["total"] / total_operations * 100) if total_operations > 0 else 0
            
            summary = {
                "duration_minutes": duration_minutes,
                "time_range": {
                    "start": start_time.isoformat(),
                    "end": end_time.isoformat()
                },
                "response_times": {
                    "average_seconds": response_time_metrics["average"],
                    "p95_seconds": self._calculate_percentile(
                        self.metrics_collector.get_metrics("response_time_seconds", start_time=start_time, end_time=end_time),
                        95
                    ),
                    "p99_seconds": self._calculate_percentile(
                        self.metrics_collector.get_metrics("response_time_seconds", start_time=start_time, end_time=end_time),
                        99
                    )
                },
                "operations": {
                    "total": total_operations,
                    "successful": success_metrics["total"],
                    "failed": error_metrics["total"],
                    "error_rate_percent": error_rate
                },
                "business_metrics": {
                    "customer_profiles_created": self.metrics_collector.get_metric_summary(
                        "customer_profiles_created_total", start_time, end_time
                    )["total"],
                    "sentiment_analyses_performed": self.metrics_collector.get_metric_summary(
                        "sentiment_analyses_performed_total", start_time, end_time
                    )["total"],
                    "behavior_predictions_generated": self.metrics_collector.get_metric_summary(
                        "behavior_predictions_generated_total", start_time, end_time
                    )["total"]
                }
            }
            
            self.logger.info("Metrics summary generated", duration_minutes=duration_minutes)
            return summary
            
        except Exception as e:
            self.logger.error("Failed to get metrics summary", error=str(e))
            return {"error": f"Failed to get metrics summary: {str(e)}"}
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get current health status of all components."""
        try:
            health_status = {
                "overall_status": "healthy",
                "status_code": 200,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "components": {
                    "database": self._check_database_health(),
                    "cache": self._check_cache_health(),
                    "ml_models": self._check_ml_models_health(),
                    "api_endpoints": self._check_api_health()
                },
                "dependencies": {
                    "postgresql": "healthy",
                    "clickhouse": "healthy",
                    "redis": "healthy"
                },
                "recent_issues": self._get_recent_issues(),
                "uptime_seconds": self._get_uptime_seconds()
            }
            
            # Determine overall status
            component_statuses = [comp["status"] for comp in health_status["components"].values()]
            if "unhealthy" in component_statuses:
                health_status["overall_status"] = "unhealthy"
                health_status["status_code"] = 503
            elif "degraded" in component_statuses:
                health_status["overall_status"] = "degraded"
                health_status["status_code"] = 200
            
            self.logger.info("Health status retrieved", overall_status=health_status["overall_status"])
            return health_status
            
        except Exception as e:
            self.logger.error("Failed to get health status", error=str(e))
            return {"overall_status": "unknown", "error": str(e)}
    
    def get_alerts(self) -> Dict[str, Any]:
        """Get current alerts and alert configuration."""
        try:
            alerts = {
                "active_alerts": self._get_active_alerts(),
                "recent_alerts": self._get_recent_alerts(),
                "alert_configuration": self._get_alert_configuration(),
                "last_check": datetime.now(timezone.utc).isoformat()
            }
            
            self.logger.info("Alerts retrieved", active_count=len(alerts["active_alerts"]))
            return alerts
            
        except Exception as e:
            self.logger.error("Failed to get alerts", error=str(e))
            return {"error": f"Failed to get alerts: {str(e)}"}
    
    def ensure_monitoring_tasks(self):
        """Ensure monitoring tasks are running."""
        if not self._monitoring_tasks:
            self._start_monitoring_tasks()
    
    def _start_monitoring_tasks(self):
        """Start background monitoring tasks."""
        try:
            # Start health check task
            health_check_task = asyncio.create_task(self._periodic_health_checks())
            self._monitoring_tasks.append(health_check_task)
            
            # Start alert check task
            alert_check_task = asyncio.create_task(self._periodic_alert_checks())
            self._monitoring_tasks.append(alert_check_task)
            
            self.logger.info("Monitoring tasks started", task_count=len(self._monitoring_tasks))
            
        except Exception as e:
            self.logger.error("Failed to start monitoring tasks", error=str(e))
    
    async def _periodic_health_checks(self):
        """Periodic health check task."""
        while True:
            try:
                await asyncio.sleep(60)  # Check every minute
                
                # Perform health checks
                health_status = self.get_health_status()
                
                # Record health metrics
                self.record_metric(
                    "health_check_total",
                    1,
                    MetricType.COUNTER,
                    {"status": health_status["overall_status"]}
                )
                
            except Exception as e:
                self.logger.error("Health check task failed", error=str(e))
    
    async def _periodic_alert_checks(self):
        """Periodic alert check task."""
        while True:
            try:
                await asyncio.sleep(30)  # Check every 30 seconds
                
                # Check for alert conditions
                self._check_alert_conditions()
                
            except Exception as e:
                self.logger.error("Alert check task failed", error=str(e))
    
    def _calculate_percentile(self, metrics: List[Metric], percentile: int) -> float:
        """Calculate percentile value from metrics."""
        if not metrics:
            return 0.0
        
        values = sorted([m.value for m in metrics])
        index = int(len(values) * percentile / 100)
        return values[min(index, len(values) - 1)]
    
    def _check_database_health(self) -> Dict[str, Any]:
        """Check database health."""
        # TODO: Implement actual database health check
        return {
            "status": "healthy",
            "response_time_ms": 25,
            "last_check": datetime.now(timezone.utc).isoformat()
        }
    
    def _check_cache_health(self) -> Dict[str, Any]:
        """Check cache health."""
        # TODO: Implement actual cache health check
        return {
            "status": "healthy",
            "hit_rate_percent": 85.2,
            "last_check": datetime.now(timezone.utc).isoformat()
        }
    
    def _check_ml_models_health(self) -> Dict[str, Any]:
        """Check ML models health."""
        # TODO: Implement actual ML models health check
        return {
            "status": "healthy",
            "model_count": 3,
            "last_training": datetime.now(timezone.utc).isoformat()
        }
    
    def _check_api_health(self) -> Dict[str, Any]:
        """Check API health."""
        # TODO: Implement actual API health check
        return {
            "status": "healthy",
            "endpoints_available": 8,
            "last_check": datetime.now(timezone.utc).isoformat()
        }
    
    def _get_recent_issues(self) -> List[Dict[str, Any]]:
        """Get recent issues."""
        # TODO: Implement actual issue tracking
        return []
    
    def _get_uptime_seconds(self) -> int:
        """Get uptime in seconds."""
        # TODO: Implement actual uptime tracking
        return 86400  # Mock 24 hours
    
    def _get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get active alerts."""
        # TODO: Implement actual alert tracking
        return []
    
    def _get_recent_alerts(self) -> List[Dict[str, Any]]:
        """Get recent alerts."""
        # TODO: Implement actual alert tracking
        return []
    
    def _get_alert_configuration(self) -> Dict[str, Any]:
        """Get alert configuration."""
        return {
            "response_time_threshold_ms": 200,
            "error_rate_threshold_percent": 5,
            "cpu_threshold_percent": 80,
            "memory_threshold_percent": 80
        }
    
    def _check_alert_conditions(self):
        """Check for alert conditions."""
        # TODO: Implement actual alert condition checking
        pass
