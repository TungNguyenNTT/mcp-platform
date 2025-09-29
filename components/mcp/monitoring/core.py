"""
Shared Monitoring and observability components for MCP Servers.

This module provides comprehensive monitoring, alerting, and observability
features including metrics collection, health checks, and alerting thresholds.
"""

import asyncio
import logging
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Union

import structlog

logger = structlog.get_logger(__name__)


class AlertSeverity(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class MetricType(Enum):
    """Types of metrics that can be collected."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


class HealthStatus(Enum):
    """Health status levels."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class Alert:
    """Alert representation."""
    
    def __init__(
        self,
        id: str,
        title: str,
        message: str,
        severity: AlertSeverity,
        source: str,
        timestamp: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Initialize alert."""
        self.id = id
        self.title = title
        self.message = message
        self.severity = severity
        self.source = source
        self.timestamp = timestamp or datetime.now(timezone.utc)
        self.metadata = metadata or {}
        self.acknowledged = False
        self.resolved = False


class MonitoringService:
    """Comprehensive monitoring and observability service."""
    
    def __init__(self, service_name: str = "mcp_service"):
        """Initialize monitoring service."""
        self.service_name = service_name
        self.logger = logger.bind(service=service_name)
        self.metrics: Dict[str, Any] = defaultdict(list)
        self.alerts: List[Alert] = []
        self.health_checks: Dict[str, Callable] = {}
        self.alert_thresholds: Dict[str, Dict[str, float]] = {}
        self.start_time = datetime.now(timezone.utc)
        
        # Initialize default thresholds
        self._setup_default_thresholds()
        
        self.logger.info("Monitoring service initialized", service=service_name)
    
    def _setup_default_thresholds(self):
        """Setup default alert thresholds."""
        self.alert_thresholds = {
            "response_time": {
                "warning": 100.0,  # 100ms
                "error": 500.0,    # 500ms
                "critical": 1000.0 # 1s
            },
            "error_rate": {
                "warning": 0.01,   # 1%
                "error": 0.05,     # 5%
                "critical": 0.10   # 10%
            },
            "memory_usage": {
                "warning": 0.70,   # 70%
                "error": 0.85,     # 85%
                "critical": 0.95   # 95%
            },
            "cpu_usage": {
                "warning": 0.70,   # 70%
                "error": 0.85,     # 85%
                "critical": 0.95   # 95%
            }
        }
    
    def record_metric(
        self,
        name: str,
        value: float,
        metric_type: MetricType = MetricType.GAUGE,
        labels: Optional[Dict[str, str]] = None,
        timestamp: Optional[datetime] = None
    ):
        """Record a metric value."""
        metric_data = {
            "name": name,
            "value": value,
            "type": metric_type.value,
            "labels": labels or {},
            "timestamp": timestamp or datetime.now(timezone.utc)
        }
        
        self.metrics[name].append(metric_data)
        
        # Check for threshold violations
        self._check_thresholds(name, value)
        
        self.logger.debug("Metric recorded", 
                         name=name, value=value, type=metric_type.value)
    
    def _check_thresholds(self, metric_name: str, value: float):
        """Check if metric value exceeds alert thresholds."""
        if metric_name not in self.alert_thresholds:
            return
        
        thresholds = self.alert_thresholds[metric_name]
        
        # Determine severity
        severity = None
        if value >= thresholds.get("critical", float('inf')):
            severity = AlertSeverity.CRITICAL
        elif value >= thresholds.get("error", float('inf')):
            severity = AlertSeverity.ERROR
        elif value >= thresholds.get("warning", float('inf')):
            severity = AlertSeverity.WARNING
        
        if severity:
            self.create_alert(
                id=f"{metric_name}_threshold_{int(time.time())}",
                title=f"{metric_name.title()} Threshold Exceeded",
                message=f"{metric_name} value {value} exceeds {severity.value} threshold",
                severity=severity,
                source=self.service_name,
                metadata={"metric_name": metric_name, "value": value, "threshold": thresholds}
            )
    
    def create_alert(
        self,
        id: str,
        title: str,
        message: str,
        severity: AlertSeverity,
        source: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Alert:
        """Create a new alert."""
        alert = Alert(
            id=id,
            title=title,
            message=message,
            severity=severity,
            source=source,
            metadata=metadata or {}
        )
        
        self.alerts.append(alert)
        
        self.logger.warning("Alert created",
                           alert_id=id, title=title, severity=severity.value)
        
        return alert
    
    def acknowledge_alert(self, alert_id: str) -> bool:
        """Acknowledge an alert."""
        for alert in self.alerts:
            if alert.id == alert_id and not alert.acknowledged:
                alert.acknowledged = True
                self.logger.info("Alert acknowledged", alert_id=alert_id)
                return True
        return False
    
    def resolve_alert(self, alert_id: str) -> bool:
        """Resolve an alert."""
        for alert in self.alerts:
            if alert.id == alert_id and not alert.resolved:
                alert.resolved = True
                self.logger.info("Alert resolved", alert_id=alert_id)
                return True
        return False
    
    def register_health_check(self, name: str, check_function: Callable):
        """Register a health check function."""
        self.health_checks[name] = check_function
        self.logger.info("Health check registered", name=name)
    
    async def run_health_checks(self) -> Dict[str, HealthStatus]:
        """Run all registered health checks."""
        results = {}
        
        for name, check_function in self.health_checks.items():
            try:
                if asyncio.iscoroutinefunction(check_function):
                    result = await check_function()
                else:
                    result = check_function()
                
                results[name] = HealthStatus.HEALTHY if result else HealthStatus.UNHEALTHY
                
            except Exception as e:
                self.logger.error("Health check failed", name=name, error=str(e))
                results[name] = HealthStatus.UNHEALTHY
        
        return results
    
    def get_health_status(self) -> HealthStatus:
        """Get overall health status."""
        if not self.alerts:
            return HealthStatus.HEALTHY
        
        # Check for critical alerts
        critical_alerts = [a for a in self.alerts if a.severity == AlertSeverity.CRITICAL and not a.resolved]
        if critical_alerts:
            return HealthStatus.UNHEALTHY
        
        # Check for error alerts
        error_alerts = [a for a in self.alerts if a.severity == AlertSeverity.ERROR and not a.resolved]
        if error_alerts:
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of all metrics."""
        summary = {}
        
        for metric_name, metric_data in self.metrics.items():
            if not metric_data:
                continue
            
            values = [m["value"] for m in metric_data]
            
            summary[metric_name] = {
                "count": len(values),
                "min": min(values),
                "max": max(values),
                "avg": sum(values) / len(values),
                "latest": values[-1] if values else None,
                "type": metric_data[0]["type"] if metric_data else None
            }
        
        return summary
    
    def get_active_alerts(self) -> List[Alert]:
        """Get all active (non-resolved) alerts."""
        return [alert for alert in self.alerts if not alert.resolved]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status."""
        uptime = (datetime.now(timezone.utc) - self.start_time).total_seconds()
        
        return {
            "service_name": self.service_name,
            "status": self.get_health_status().value,
            "uptime_seconds": uptime,
            "uptime_human": str(timedelta(seconds=int(uptime))),
            "metrics_count": len(self.metrics),
            "active_alerts": len(self.get_active_alerts()),
            "total_alerts": len(self.alerts),
            "health_checks": len(self.health_checks),
            "metrics_summary": self.get_metrics_summary(),
            "active_alerts_details": [
                {
                    "id": alert.id,
                    "title": alert.title,
                    "severity": alert.severity.value,
                    "timestamp": alert.timestamp.isoformat(),
                    "acknowledged": alert.acknowledged
                }
                for alert in self.get_active_alerts()
            ]
        }
    
    def cleanup_old_metrics(self, max_age_hours: int = 24):
        """Clean up old metrics to prevent memory leaks."""
        cutoff_time = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
        
        for metric_name in list(self.metrics.keys()):
            self.metrics[metric_name] = [
                m for m in self.metrics[metric_name]
                if m["timestamp"] > cutoff_time
            ]
            
            # Remove empty metric lists
            if not self.metrics[metric_name]:
                del self.metrics[metric_name]
        
        self.logger.info("Old metrics cleaned up", max_age_hours=max_age_hours)
    
    def set_alert_threshold(self, metric_name: str, severity: str, value: float):
        """Set alert threshold for a metric."""
        if metric_name not in self.alert_thresholds:
            self.alert_thresholds[metric_name] = {}
        
        self.alert_thresholds[metric_name][severity] = value
        
        self.logger.info("Alert threshold set",
                        metric=metric_name, severity=severity, value=value)
