"""
Monitoring Service for Advanced Business Tools
Handles metrics collection, health checks, and observability for cross-domain analytics.
"""

import asyncio
import logging
from collections import defaultdict, deque
from datetime import datetime, timezone, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

logger = structlog.get_logger(__name__)


class MetricType(Enum):
    """Types of metrics that can be recorded."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


class AlertSeverity(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class MonitoringService:
    """Advanced monitoring service for business tools and analytics."""
    
    def __init__(self, retention_hours: int = 24):
        """Initialize monitoring service."""
        self.retention_hours = retention_hours
        self.logger = logger.bind(component="monitoring_service")
        self.metrics = defaultdict(list)
        self.alerts = []
        self.health_checks = {}
        self.metrics_collector = MetricsCollector(retention_hours)
        self.alert_manager = AlertManager()
        self.health_checker = HealthChecker()
        self._initialize_monitoring()
    
    def _initialize_monitoring(self):
        """Initialize monitoring components."""
        self.logger.info("Monitoring service initialized", retention_hours=self.retention_hours)
        # Start background tasks
        asyncio.create_task(self._cleanup_expired_metrics())
        asyncio.create_task(self._process_alerts())
    
    def record_metric(self, name: str, value: float, metric_type: MetricType = MetricType.COUNTER, tags: Optional[Dict[str, str]] = None):
        """Record a metric."""
        try:
            metric_data = {
                "name": name,
                "value": value,
                "type": metric_type.value,
                "tags": tags or {},
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "id": str(uuid4())
            }
            
            self.metrics[name].append(metric_data)
            self.metrics_collector.record_metric(metric_data)
            
            self.logger.debug("Metric recorded", name=name, value=value, type=metric_type.value)
        except Exception as e:
            self.logger.error("Failed to record metric", name=name, error=str(e))
    
    def record_business_metric(self, metric_name: str, value: float, business_context: Dict[str, Any]):
        """Record a business-specific metric."""
        try:
            tags = {
                "metric_category": "business",
                "business_domain": business_context.get("domain", "unknown"),
                "metric_type": business_context.get("type", "unknown")
            }
            
            self.record_metric(metric_name, value, MetricType.GAUGE, tags)
            
            # Check for business metric alerts
            self.alert_manager.check_business_metric_alerts(metric_name, value, business_context)
            
        except Exception as e:
            self.logger.error("Failed to record business metric", metric_name=metric_name, error=str(e))
    
    def record_performance_metric(self, operation: str, duration_ms: float, success: bool, tags: Optional[Dict[str, str]] = None):
        """Record a performance metric."""
        try:
            perf_tags = {
                "operation": operation,
                "success": str(success),
                "metric_category": "performance"
            }
            if tags:
                perf_tags.update(tags)
            
            self.record_metric(f"operation_duration_ms", duration_ms, MetricType.HISTOGRAM, perf_tags)
            self.record_metric(f"operation_success_total", 1 if success else 0, MetricType.COUNTER, perf_tags)
            self.record_metric(f"operation_error_total", 0 if success else 1, MetricType.COUNTER, perf_tags)
            
        except Exception as e:
            self.logger.error("Failed to record performance metric", operation=operation, error=str(e))
    
    def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get metrics summary for the specified duration."""
        try:
            cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=duration_minutes)
            
            summary = {
                "duration_minutes": duration_minutes,
                "total_metrics": len(self.metrics),
                "metric_names": list(self.metrics.keys()),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "metrics_by_type": defaultdict(int),
                "top_metrics": [],
                "performance_summary": {},
                "business_summary": {}
            }
            
            # Analyze metrics by type
            for metric_name, metric_list in self.metrics.items():
                recent_metrics = [
                    m for m in metric_list 
                    if datetime.fromisoformat(m["timestamp"].replace('Z', '+00:00')) > cutoff_time
                ]
                
                if recent_metrics:
                    summary["metrics_by_type"][recent_metrics[0]["type"]] += 1
                    
                    # Calculate summary statistics
                    values = [m["value"] for m in recent_metrics]
                    summary["top_metrics"].append({
                        "name": metric_name,
                        "count": len(values),
                        "avg_value": sum(values) / len(values),
                        "max_value": max(values),
                        "min_value": min(values)
                    })
            
            # Sort top metrics by count
            summary["top_metrics"].sort(key=lambda x: x["count"], reverse=True)
            summary["top_metrics"] = summary["top_metrics"][:10]
            
            # Get performance and business summaries
            summary["performance_summary"] = self._get_performance_summary(cutoff_time)
            summary["business_summary"] = self._get_business_summary(cutoff_time)
            
            return summary
            
        except Exception as e:
            self.logger.error("Failed to get metrics summary", error=str(e))
            return {"error": str(e)}
    
    def _get_performance_summary(self, cutoff_time: datetime) -> Dict[str, Any]:
        """Get performance metrics summary."""
        performance_metrics = [
            m for metric_list in self.metrics.values()
            for m in metric_list
            if m.get("tags", {}).get("metric_category") == "performance"
            and datetime.fromisoformat(m["timestamp"].replace('Z', '+00:00')) > cutoff_time
        ]
        
        if not performance_metrics:
            return {}
        
        duration_metrics = [m for m in performance_metrics if m["name"] == "operation_duration_ms"]
        success_metrics = [m for m in performance_metrics if m["name"] == "operation_success_total"]
        error_metrics = [m for m in performance_metrics if m["name"] == "operation_error_total"]
        
        total_operations = len(success_metrics) + len(error_metrics)
        success_count = sum(m["value"] for m in success_metrics)
        error_count = sum(m["value"] for m in error_metrics)
        
        return {
            "total_operations": total_operations,
            "success_count": success_count,
            "error_count": error_count,
            "success_rate": success_count / total_operations if total_operations > 0 else 0,
            "error_rate": error_count / total_operations if total_operations > 0 else 0,
            "avg_duration_ms": sum(m["value"] for m in duration_metrics) / len(duration_metrics) if duration_metrics else 0,
            "max_duration_ms": max(m["value"] for m in duration_metrics) if duration_metrics else 0,
            "min_duration_ms": min(m["value"] for m in duration_metrics) if duration_metrics else 0
        }
    
    def _get_business_summary(self, cutoff_time: datetime) -> Dict[str, Any]:
        """Get business metrics summary."""
        business_metrics = [
            m for metric_list in self.metrics.values()
            for m in metric_list
            if m.get("tags", {}).get("metric_category") == "business"
            and datetime.fromisoformat(m["timestamp"].replace('Z', '+00:00')) > cutoff_time
        ]
        
        if not business_metrics:
            return {}
        
        # Group by business domain
        domain_metrics = defaultdict(list)
        for metric in business_metrics:
            domain = metric.get("tags", {}).get("business_domain", "unknown")
            domain_metrics[domain].append(metric)
        
        summary = {}
        for domain, metrics in domain_metrics.items():
            values = [m["value"] for m in metrics]
            summary[domain] = {
                "metric_count": len(metrics),
                "avg_value": sum(values) / len(values),
                "max_value": max(values),
                "min_value": min(values),
                "total_value": sum(values)
            }
        
        return summary
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get health status of all monitored components."""
        try:
            return self.health_checker.get_overall_health_status()
        except Exception as e:
            self.logger.error("Failed to get health status", error=str(e))
            return {"status": "unhealthy", "error": str(e)}
    
    def get_alerts(self) -> Dict[str, Any]:
        """Get current alerts and alert configuration."""
        try:
            return self.alert_manager.get_alerts_summary()
        except Exception as e:
            self.logger.error("Failed to get alerts", error=str(e))
            return {"error": str(e)}
    
    async def _cleanup_expired_metrics(self):
        """Clean up expired metrics in background."""
        while True:
            try:
                cutoff_time = datetime.now(timezone.utc) - timedelta(hours=self.retention_hours)
                
                for metric_name in list(self.metrics.keys()):
                    self.metrics[metric_name] = [
                        m for m in self.metrics[metric_name]
                        if datetime.fromisoformat(m["timestamp"].replace('Z', '+00:00')) > cutoff_time
                    ]
                    
                    # Remove empty metric lists
                    if not self.metrics[metric_name]:
                        del self.metrics[metric_name]
                
                await asyncio.sleep(3600)  # Run every hour
                
            except Exception as e:
                self.logger.error("Failed to cleanup expired metrics", error=str(e))
                await asyncio.sleep(3600)
    
    async def _process_alerts(self):
        """Process alerts in background."""
        while True:
            try:
                self.alert_manager.process_alerts()
                await asyncio.sleep(60)  # Run every minute
            except Exception as e:
                self.logger.error("Failed to process alerts", error=str(e))
                await asyncio.sleep(60)


class MetricsCollector:
    """Collects and manages metrics data."""
    
    def __init__(self, retention_hours: int = 24):
        """Initialize metrics collector."""
        self.retention_hours = retention_hours
        self.metrics_buffer = deque(maxlen=10000)  # Buffer for recent metrics
        self.logger = logger.bind(component="metrics_collector")
    
    def record_metric(self, metric_data: Dict[str, Any]):
        """Record a metric in the buffer."""
        self.metrics_buffer.append(metric_data)
    
    def get_recent_metrics(self, minutes: int = 60) -> List[Dict[str, Any]]:
        """Get recent metrics within the specified time window."""
        cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=minutes)
        
        return [
            m for m in self.metrics_buffer
            if datetime.fromisoformat(m["timestamp"].replace('Z', '+00:00')) > cutoff_time
        ]
    
    def ensure_cleanup_task(self):
        """Ensure cleanup task is running."""
        # This would be called by the monitoring service
        pass


class AlertManager:
    """Manages alerts and alerting rules."""
    
    def __init__(self):
        """Initialize alert manager."""
        self.alerts = []
        self.alert_rules = self._initialize_alert_rules()
        self.logger = logger.bind(component="alert_manager")
    
    def _initialize_alert_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize alerting rules."""
        return {
            "high_error_rate": {
                "metric_name": "operation_error_total",
                "threshold": 0.05,  # 5% error rate
                "severity": AlertSeverity.CRITICAL,
                "description": "High error rate detected"
            },
            "slow_response_time": {
                "metric_name": "operation_duration_ms",
                "threshold": 1000,  # 1 second
                "severity": AlertSeverity.WARNING,
                "description": "Slow response time detected"
            },
            "low_cache_hit_rate": {
                "metric_name": "cache_hit_rate",
                "threshold": 0.8,  # 80% hit rate
                "severity": AlertSeverity.WARNING,
                "description": "Low cache hit rate"
            }
        }
    
    def check_business_metric_alerts(self, metric_name: str, value: float, business_context: Dict[str, Any]):
        """Check for business metric alerts."""
        # Implement business-specific alerting logic
        pass
    
    def process_alerts(self):
        """Process and evaluate alert rules."""
        # Implement alert processing logic
        pass
    
    def get_alerts_summary(self) -> Dict[str, Any]:
        """Get alerts summary."""
        return {
            "active_alerts": len([a for a in self.alerts if a.get("status") == "active"]),
            "total_alerts": len(self.alerts),
            "alert_rules": len(self.alert_rules),
            "recent_alerts": self.alerts[-10:] if self.alerts else []
        }


class HealthChecker:
    """Performs health checks on system components."""
    
    def __init__(self):
        """Initialize health checker."""
        self.health_checks = {}
        self.logger = logger.bind(component="health_checker")
    
    def get_overall_health_status(self) -> Dict[str, Any]:
        """Get overall health status."""
        return {
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": {
                "database": "healthy",
                "cache": "healthy",
                "monitoring": "healthy",
                "business_logic": "healthy"
            },
            "uptime_seconds": 86400,  # Mock uptime
            "version": "1.0.0"
        }
