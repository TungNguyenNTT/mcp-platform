"""
Monitoring and observability components for Product Intelligence service.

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
    """Health check status levels."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    CRITICAL = "critical"


class AlertThreshold:
    """Configuration for alert thresholds."""
    
    def __init__(
        self,
        metric_name: str,
        threshold_value: float,
        comparison_operator: str = ">",
        severity: AlertSeverity = AlertSeverity.WARNING,
        duration_seconds: int = 60,
        enabled: bool = True,
    ):
        self.metric_name = metric_name
        self.threshold_value = threshold_value
        self.comparison_operator = comparison_operator  # ">", "<", ">=", "<=", "==", "!="
        self.severity = severity
        self.duration_seconds = duration_seconds
        self.enabled = enabled
        self.last_triggered: Optional[datetime] = None
        self.trigger_count = 0


class Metric:
    """Represents a single metric measurement."""
    
    def __init__(
        self,
        name: str,
        value: float,
        metric_type: MetricType,
        labels: Optional[Dict[str, str]] = None,
        timestamp: Optional[datetime] = None,
    ):
        self.name = name
        self.value = value
        self.metric_type = metric_type
        self.labels = labels or {}
        self.timestamp = timestamp or datetime.now(timezone.utc)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metric to dictionary for serialization."""
        return {
            "name": self.name,
            "value": self.value,
            "type": self.metric_type.value,
            "labels": self.labels,
            "timestamp": self.timestamp.isoformat(),
        }


class Alert:
    """Represents an active alert."""
    
    def __init__(
        self,
        alert_id: str,
        metric_name: str,
        threshold: AlertThreshold,
        current_value: float,
        message: str,
        severity: AlertSeverity,
        timestamp: Optional[datetime] = None,
    ):
        self.alert_id = alert_id
        self.metric_name = metric_name
        self.threshold = threshold
        self.current_value = current_value
        self.message = message
        self.severity = severity
        self.timestamp = timestamp or datetime.now(timezone.utc)
        self.acknowledged = False
        self.resolved = False
        self.resolved_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert alert to dictionary for serialization."""
        return {
            "alert_id": self.alert_id,
            "metric_name": self.metric_name,
            "threshold": {
                "value": self.threshold.threshold_value,
                "operator": self.threshold.comparison_operator,
                "severity": self.threshold.severity.value,
            },
            "current_value": self.current_value,
            "message": self.message,
            "severity": self.severity.value,
            "timestamp": self.timestamp.isoformat(),
            "acknowledged": self.acknowledged,
            "resolved": self.resolved,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }


class HealthCheck:
    """Represents a health check result."""
    
    def __init__(
        self,
        name: str,
        status: HealthStatus,
        message: str = "",
        details: Optional[Dict[str, Any]] = None,
        timestamp: Optional[datetime] = None,
    ):
        self.name = name
        self.status = status
        self.message = message
        self.details = details or {}
        self.timestamp = timestamp or datetime.now(timezone.utc)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert health check to dictionary for serialization."""
        return {
            "name": self.name,
            "status": self.status.value,
            "message": self.message,
            "details": self.details,
            "timestamp": self.timestamp.isoformat(),
        }


class MetricsCollector:
    """Collects and stores metrics with time-series data."""
    
    def __init__(self, retention_hours: int = 24):
        self.retention_hours = retention_hours
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.logger = logger.bind(component="metrics_collector")
        self._cleanup_task = None
        self._start_cleanup_task()
    
    def record_metric(self, metric: Metric):
        """Record a metric measurement."""
        self.metrics[metric.name].append(metric)
        self.logger.debug(
            "Metric recorded",
            name=metric.name,
            value=metric.value,
            type=metric.metric_type.value,
            labels=metric.labels,
        )
    
    def get_metric_summary(self, metric_name: str, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get summary statistics for a metric over a time period."""
        if metric_name not in self.metrics:
            return {"error": "Metric not found"}
        
        cutoff_time = datetime.utcnow() - timedelta(minutes=duration_minutes)
        recent_metrics = [
            m for m in self.metrics[metric_name]
            if m.timestamp >= cutoff_time
        ]
        
        if not recent_metrics:
            return {"error": "No data in time range"}
        
        values = [m.value for m in recent_metrics]
        
        return {
            "metric_name": metric_name,
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "avg": sum(values) / len(values),
            "latest": values[-1],
            "time_range_minutes": duration_minutes,
        }
    
    def get_all_metrics(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get all metrics as dictionaries."""
        result = {}
        for name, metric_deque in self.metrics.items():
            result[name] = [metric.to_dict() for metric in metric_deque]
        return result
    
    def _start_cleanup_task(self):
        """Start background task to clean up old metrics."""
        try:
            self._cleanup_task = asyncio.create_task(self._cleanup_old_metrics())
        except RuntimeError:
            # No event loop running, will start later
            self._cleanup_task = None
    
    def ensure_cleanup_task(self):
        """Ensure cleanup task is running if event loop is available."""
        if self._cleanup_task is None:
            try:
                self._cleanup_task = asyncio.create_task(self._cleanup_old_metrics())
            except RuntimeError:
                # Still no event loop
                pass
    
    async def _cleanup_old_metrics(self):
        """Remove metrics older than retention period."""
        while True:
            try:
                cutoff_time = datetime.now(timezone.utc) - timedelta(hours=self.retention_hours)
                
                for metric_name, metric_deque in self.metrics.items():
                    # Remove old metrics
                    while metric_deque and metric_deque[0].timestamp < cutoff_time:
                        metric_deque.popleft()
                
                await asyncio.sleep(3600)  # Run every hour
            except Exception as e:
                self.logger.error("Error in metrics cleanup", error=str(e))
                await asyncio.sleep(60)


class AlertManager:
    """Manages alerting based on metric thresholds."""
    
    def __init__(self):
        self.thresholds: Dict[str, AlertThreshold] = {}
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_handlers: List[Callable[[Alert], None]] = []
        self.logger = logger.bind(component="alert_manager")
    
    def add_threshold(self, threshold: AlertThreshold):
        """Add an alert threshold."""
        self.thresholds[threshold.metric_name] = threshold
        self.logger.info(
            "Alert threshold added",
            metric=threshold.metric_name,
            threshold=threshold.threshold_value,
            operator=threshold.comparison_operator,
            severity=threshold.severity.value,
        )
    
    def add_alert_handler(self, handler: Callable[[Alert], None]):
        """Add an alert handler function."""
        self.alert_handlers.append(handler)
    
    def check_metric(self, metric: Metric):
        """Check if a metric triggers any alerts."""
        if metric.name not in self.thresholds:
            return
        
        threshold = self.thresholds[metric.name]
        if not threshold.enabled:
            return
        
        # Check if threshold is met
        if self._evaluate_threshold(metric.value, threshold):
            self._trigger_alert(metric, threshold)
        else:
            self._resolve_alert(metric.name)
    
    def _evaluate_threshold(self, value: float, threshold: AlertThreshold) -> bool:
        """Evaluate if a value meets the threshold condition."""
        operator = threshold.comparison_operator
        threshold_value = threshold.threshold_value
        
        if operator == ">":
            return value > threshold_value
        elif operator == "<":
            return value < threshold_value
        elif operator == ">=":
            return value >= threshold_value
        elif operator == "<=":
            return value <= threshold_value
        elif operator == "==":
            return value == threshold_value
        elif operator == "!=":
            return value != threshold_value
        else:
            self.logger.warning("Unknown comparison operator", operator=operator)
            return False
    
    def _trigger_alert(self, metric: Metric, threshold: AlertThreshold):
        """Trigger an alert for a metric."""
        alert_id = f"{metric.name}_{threshold.threshold_value}_{int(time.time())}"
        
        # Check if alert is already active
        if alert_id in self.active_alerts:
            return
        
        alert = Alert(
            alert_id=alert_id,
            metric_name=metric.name,
            threshold=threshold,
            current_value=metric.value,
            message=f"Metric {metric.name} is {threshold.comparison_operator} {threshold.threshold_value} (current: {metric.value})",
            severity=threshold.severity,
        )
        
        self.active_alerts[alert_id] = alert
        threshold.last_triggered = datetime.utcnow()
        threshold.trigger_count += 1
        
        self.logger.warning(
            "Alert triggered",
            alert_id=alert_id,
            metric=metric.name,
            value=metric.value,
            threshold=threshold.threshold_value,
            severity=threshold.severity.value,
        )
        
        # Notify alert handlers
        for handler in self.alert_handlers:
            try:
                handler(alert)
            except Exception as e:
                self.logger.error("Error in alert handler", error=str(e))
    
    def _resolve_alert(self, metric_name: str):
        """Resolve alerts for a metric."""
        alerts_to_resolve = [
            alert for alert in self.active_alerts.values()
            if alert.metric_name == metric_name and not alert.resolved
        ]
        
        for alert in alerts_to_resolve:
            alert.resolved = True
            alert.resolved_at = datetime.utcnow()
            
            self.logger.info(
                "Alert resolved",
                alert_id=alert.alert_id,
                metric=metric_name,
            )
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get all active alerts."""
        return [alert.to_dict() for alert in self.active_alerts.values() if not alert.resolved]
    
    def acknowledge_alert(self, alert_id: str):
        """Acknowledge an alert."""
        if alert_id in self.active_alerts:
            self.active_alerts[alert_id].acknowledged = True
            self.logger.info("Alert acknowledged", alert_id=alert_id)


class HealthChecker:
    """Performs health checks on various system components."""
    
    def __init__(self):
        self.health_checks: Dict[str, Callable[[], HealthCheck]] = {}
        self.logger = logger.bind(component="health_checker")
    
    def add_health_check(self, name: str, check_func: Callable[[], HealthCheck]):
        """Add a health check function."""
        self.health_checks[name] = check_func
        self.logger.info("Health check added", name=name)
    
    async def run_all_checks(self) -> Dict[str, HealthCheck]:
        """Run all health checks and return results."""
        results = {}
        
        for name, check_func in self.health_checks.items():
            try:
                health_check = check_func()
                results[name] = health_check
                
                self.logger.debug(
                    "Health check completed",
                    name=name,
                    status=health_check.status.value,
                    message=health_check.message,
                )
            except Exception as e:
                health_check = HealthCheck(
                    name=name,
                    status=HealthStatus.UNHEALTHY,
                    message=f"Health check failed: {str(e)}",
                    details={"error": str(e)},
                )
                results[name] = health_check
                
                self.logger.error(
                    "Health check failed",
                    name=name,
                    error=str(e),
                )
        
        return results
    
    def get_overall_health(self, health_checks: Dict[str, HealthCheck]) -> HealthStatus:
        """Determine overall health status from individual checks."""
        if not health_checks:
            return HealthStatus.UNHEALTHY
        
        statuses = [check.status for check in health_checks.values()]
        
        if HealthStatus.CRITICAL in statuses:
            return HealthStatus.CRITICAL
        elif HealthStatus.UNHEALTHY in statuses:
            return HealthStatus.UNHEALTHY
        elif HealthStatus.DEGRADED in statuses:
            return HealthStatus.DEGRADED
        else:
            return HealthStatus.HEALTHY


class MonitoringService:
    """Central monitoring service that coordinates all monitoring components."""
    
    def __init__(self, retention_hours: int = 24):
        self.metrics_collector = MetricsCollector(retention_hours)
        self.alert_manager = AlertManager()
        self.health_checker = HealthChecker()
        self.logger = logger.bind(component="monitoring_service")
        
        # Set up default alert thresholds
        self._setup_default_thresholds()
        
        # Set up default health checks
        self._setup_default_health_checks()
        
        # Start monitoring tasks
        self._monitoring_tasks = []
        self._start_monitoring_tasks()
    
    def _setup_default_thresholds(self):
        """Set up default alert thresholds."""
        # Response time thresholds
        self.alert_manager.add_threshold(AlertThreshold(
            metric_name="response_time_seconds",
            threshold_value=5.0,
            comparison_operator=">",
            severity=AlertSeverity.WARNING,
            duration_seconds=60,
        ))
        
        # Error rate thresholds
        self.alert_manager.add_threshold(AlertThreshold(
            metric_name="error_rate_percent",
            threshold_value=5.0,
            comparison_operator=">",
            severity=AlertSeverity.ERROR,
            duration_seconds=300,
        ))
        
        # Cache hit rate thresholds
        self.alert_manager.add_threshold(AlertThreshold(
            metric_name="cache_hit_rate_percent",
            threshold_value=80.0,
            comparison_operator="<",
            severity=AlertSeverity.WARNING,
            duration_seconds=300,
        ))
        
        # Database connection thresholds
        self.alert_manager.add_threshold(AlertThreshold(
            metric_name="database_connection_errors",
            threshold_value=10.0,
            comparison_operator=">",
            severity=AlertSeverity.CRITICAL,
            duration_seconds=60,
        ))
    
    def _setup_default_health_checks(self):
        """Set up default health checks."""
        def database_health_check():
            # This would check actual database connectivity
            return HealthCheck(
                name="database",
                status=HealthStatus.HEALTHY,
                message="Database connection is healthy",
            )
        
        def cache_health_check():
            # This would check actual cache connectivity
            return HealthCheck(
                name="cache",
                status=HealthStatus.HEALTHY,
                message="Cache connection is healthy",
            )
        
        def service_health_check():
            # This would check service-specific health
            return HealthCheck(
                name="service",
                status=HealthStatus.HEALTHY,
                message="Service is running normally",
            )
        
        self.health_checker.add_health_check("database", database_health_check)
        self.health_checker.add_health_check("cache", cache_health_check)
        self.health_checker.add_health_check("service", service_health_check)
    
    def _start_monitoring_tasks(self):
        """Start background monitoring tasks."""
        try:
            self._monitoring_tasks = [
                asyncio.create_task(self._monitor_metrics()),
                asyncio.create_task(self._monitor_health())
            ]
        except RuntimeError:
            # No event loop running, will start later
            self._monitoring_tasks = []
    
    def ensure_monitoring_tasks(self):
        """Ensure monitoring tasks are running if event loop is available."""
        if not self._monitoring_tasks:
            try:
                self._monitoring_tasks = [
                    asyncio.create_task(self._monitor_metrics()),
                    asyncio.create_task(self._monitor_health())
                ]
            except RuntimeError:
                # Still no event loop
                pass
    
    async def _monitor_metrics(self):
        """Background task to monitor metrics and trigger alerts."""
        while True:
            try:
                # This would typically check metrics from the collector
                # and trigger alerts as needed
                await asyncio.sleep(30)  # Check every 30 seconds
            except Exception as e:
                self.logger.error("Error in metrics monitoring", error=str(e))
                await asyncio.sleep(60)
    
    async def _monitor_health(self):
        """Background task to monitor system health."""
        while True:
            try:
                health_checks = await self.health_checker.run_all_checks()
                overall_health = self.health_checker.get_overall_health(health_checks)
                
                if overall_health != HealthStatus.HEALTHY:
                    self.logger.warning(
                        "System health degraded",
                        overall_status=overall_health.value,
                        checks=len(health_checks),
                    )
                
                await asyncio.sleep(60)  # Check every minute
            except Exception as e:
                self.logger.error("Error in health monitoring", error=str(e))
                await asyncio.sleep(60)
    
    def record_metric(
        self,
        name: str,
        value: float,
        metric_type: MetricType = MetricType.GAUGE,
        labels: Optional[Dict[str, str]] = None,
    ):
        """Record a metric measurement."""
        metric = Metric(name, value, metric_type, labels)
        self.metrics_collector.record_metric(metric)
        self.alert_manager.check_metric(metric)
    
    def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get summary of all metrics."""
        all_metrics = self.metrics_collector.get_all_metrics()
        summary = {}
        
        for metric_name in all_metrics:
            summary[metric_name] = self.metrics_collector.get_metric_summary(
                metric_name, duration_minutes
            )
        
        return summary
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get current health status."""
        health_checks = asyncio.create_task(self.health_checker.run_all_checks())
        health_checks = asyncio.run(health_checks)
        overall_health = self.health_checker.get_overall_health(health_checks)
        
        return {
            "overall_status": overall_health.value,
            "checks": {name: check.to_dict() for name, check in health_checks.items()},
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    def get_alerts(self) -> Dict[str, Any]:
        """Get current alerts."""
        return {
            "active_alerts": self.alert_manager.get_active_alerts(),
            "thresholds": {
                name: {
                    "threshold_value": threshold.threshold_value,
                    "comparison_operator": threshold.comparison_operator,
                    "severity": threshold.severity.value,
                    "enabled": threshold.enabled,
                    "last_triggered": threshold.last_triggered.isoformat() if threshold.last_triggered else None,
                    "trigger_count": threshold.trigger_count,
                }
                for name, threshold in self.alert_manager.thresholds.items()
            },
        }
    
    def add_alert_handler(self, handler: Callable[[Alert], None]):
        """Add an alert handler."""
        self.alert_manager.add_alert_handler(handler)
    
    def add_health_check(self, name: str, check_func: Callable[[], HealthCheck]):
        """Add a health check."""
        self.health_checker.add_health_check(name, check_func)
