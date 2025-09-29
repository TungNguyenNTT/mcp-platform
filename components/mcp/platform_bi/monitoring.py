"""
Platform BI Monitoring and Metrics

This module provides comprehensive monitoring, alerting, and observability
for the Platform BI MCP server.
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Callable
from enum import Enum
from dataclasses import dataclass, field
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


class AlertSeverity(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class MetricType(Enum):
    """Metric types."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


@dataclass
class Alert:
    """Alert data structure."""
    id: str
    title: str
    description: str
    severity: AlertSeverity
    timestamp: datetime
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Metric:
    """Metric data structure."""
    name: str
    value: float
    metric_type: MetricType
    timestamp: datetime
    labels: Dict[str, str] = field(default_factory=dict)
    help_text: str = ""


class MetricsCollector:
    """Metrics collector for Platform BI."""
    
    def __init__(self):
        """Initialize metrics collector."""
        self.metrics: Dict[str, Metric] = {}
        self.counters: Dict[str, float] = defaultdict(float)
        self.gauges: Dict[str, float] = defaultdict(float)
        self.histograms: Dict[str, List[float]] = defaultdict(list)
        self.summaries: Dict[str, List[float]] = defaultdict(list)
        self.logger = logging.getLogger(__name__)
    
    def increment_counter(self, name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Increment a counter metric."""
        key = self._get_metric_key(name, labels)
        self.counters[key] += value
        self._record_metric(name, self.counters[key], MetricType.COUNTER, labels)
    
    def set_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Set a gauge metric."""
        key = self._get_metric_key(name, labels)
        self.gauges[key] = value
        self._record_metric(name, value, MetricType.GAUGE, labels)
    
    def observe_histogram(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Observe a histogram metric."""
        key = self._get_metric_key(name, labels)
        self.histograms[key].append(value)
        self._record_metric(name, value, MetricType.HISTOGRAM, labels)
    
    def observe_summary(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Observe a summary metric."""
        key = self._get_metric_key(name, labels)
        self.summaries[key].append(value)
        self._record_metric(name, value, MetricType.SUMMARY, labels)
    
    def _get_metric_key(self, name: str, labels: Optional[Dict[str, str]]) -> str:
        """Get metric key with labels."""
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def _record_metric(self, name: str, value: float, metric_type: MetricType, labels: Optional[Dict[str, str]]):
        """Record a metric."""
        metric = Metric(
            name=name,
            value=value,
            metric_type=metric_type,
            timestamp=datetime.utcnow(),
            labels=labels or {}
        )
        self.metrics[name] = metric
    
    def get_metric(self, name: str, labels: Optional[Dict[str, str]] = None) -> Optional[Metric]:
        """Get a specific metric."""
        key = self._get_metric_key(name, labels)
        return self.metrics.get(name)
    
    def get_all_metrics(self) -> Dict[str, Metric]:
        """Get all metrics."""
        return self.metrics.copy()
    
    def get_counter_value(self, name: str, labels: Optional[Dict[str, str]] = None) -> float:
        """Get counter value."""
        key = self._get_metric_key(name, labels)
        return self.counters.get(key, 0.0)
    
    def get_gauge_value(self, name: str, labels: Optional[Dict[str, str]] = None) -> float:
        """Get gauge value."""
        key = self._get_metric_key(name, labels)
        return self.gauges.get(key, 0.0)
    
    def get_histogram_stats(self, name: str, labels: Optional[Dict[str, str]] = None) -> Dict[str, float]:
        """Get histogram statistics."""
        key = self._get_metric_key(name, labels)
        values = self.histograms.get(key, [])
        
        if not values:
            return {"count": 0, "sum": 0, "avg": 0, "min": 0, "max": 0}
        
        return {
            "count": len(values),
            "sum": sum(values),
            "avg": sum(values) / len(values),
            "min": min(values),
            "max": max(values)
        }
    
    def get_summary_stats(self, name: str, labels: Optional[Dict[str, str]] = None) -> Dict[str, float]:
        """Get summary statistics."""
        key = self._get_metric_key(name, labels)
        values = self.summaries.get(key, [])
        
        if not values:
            return {"count": 0, "sum": 0, "avg": 0, "min": 0, "max": 0}
        
        sorted_values = sorted(values)
        count = len(sorted_values)
        
        return {
            "count": count,
            "sum": sum(values),
            "avg": sum(values) / count,
            "min": sorted_values[0],
            "max": sorted_values[-1],
            "p50": sorted_values[int(count * 0.5)] if count > 0 else 0,
            "p95": sorted_values[int(count * 0.95)] if count > 0 else 0,
            "p99": sorted_values[int(count * 0.99)] if count > 0 else 0
        }
    
    def reset_metrics(self):
        """Reset all metrics."""
        self.metrics.clear()
        self.counters.clear()
        self.gauges.clear()
        self.histograms.clear()
        self.summaries.clear()


class AlertManager:
    """Alert manager for Platform BI."""
    
    def __init__(self):
        """Initialize alert manager."""
        self.alerts: Dict[str, Alert] = {}
        self.alert_rules: Dict[str, Callable] = {}
        self.alert_handlers: List[Callable] = []
        self.logger = logging.getLogger(__name__)
    
    def register_alert_rule(self, name: str, rule_func: Callable):
        """Register an alert rule."""
        self.alert_rules[name] = rule_func
        self.logger.info(f"Registered alert rule: {name}")
    
    def register_alert_handler(self, handler: Callable):
        """Register an alert handler."""
        self.alert_handlers.append(handler)
        self.logger.info("Registered alert handler")
    
    async def check_alerts(self, metrics: MetricsCollector):
        """Check all alert rules."""
        for rule_name, rule_func in self.alert_rules.items():
            try:
                alert = await rule_func(metrics)
                if alert:
                    await self._handle_alert(alert)
            except Exception as e:
                self.logger.error(f"Alert rule {rule_name} failed: {e}")
    
    async def _handle_alert(self, alert: Alert):
        """Handle a new alert."""
        self.alerts[alert.id] = alert
        
        # Call all registered handlers
        for handler in self.alert_handlers:
            try:
                await handler(alert)
            except Exception as e:
                self.logger.error(f"Alert handler failed: {e}")
        
        self.logger.warning(f"Alert triggered: {alert.title} - {alert.description}")
    
    def resolve_alert(self, alert_id: str):
        """Resolve an alert."""
        if alert_id in self.alerts:
            self.alerts[alert_id].resolved = True
            self.alerts[alert_id].resolved_at = datetime.utcnow()
            self.logger.info(f"Alert resolved: {alert_id}")
    
    def get_active_alerts(self) -> List[Alert]:
        """Get all active alerts."""
        return [alert for alert in self.alerts.values() if not alert.resolved]
    
    def get_alert(self, alert_id: str) -> Optional[Alert]:
        """Get a specific alert."""
        return self.alerts.get(alert_id)
    
    def get_alerts_by_severity(self, severity: AlertSeverity) -> List[Alert]:
        """Get alerts by severity."""
        return [alert for alert in self.alerts.values() if alert.severity == severity]


class PerformanceMonitor:
    """Performance monitor for Platform BI."""
    
    def __init__(self, metrics_collector: MetricsCollector):
        """Initialize performance monitor."""
        self.metrics = metrics_collector
        self.response_times: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.error_counts: Dict[str, int] = defaultdict(int)
        self.request_counts: Dict[str, int] = defaultdict(int)
        self.logger = logging.getLogger(__name__)
    
    def record_request(self, endpoint: str, response_time: float, status_code: int):
        """Record a request."""
        self.request_counts[endpoint] += 1
        self.response_times[endpoint].append(response_time)
        
        # Record metrics
        self.metrics.increment_counter("http_requests_total", labels={"endpoint": endpoint, "status": str(status_code)})
        self.metrics.observe_histogram("http_request_duration_seconds", response_time, labels={"endpoint": endpoint})
        
        if status_code >= 400:
            self.error_counts[endpoint] += 1
            self.metrics.increment_counter("http_errors_total", labels={"endpoint": endpoint, "status": str(status_code)})
    
    def get_endpoint_stats(self, endpoint: str) -> Dict[str, Any]:
        """Get statistics for an endpoint."""
        response_times = list(self.response_times[endpoint])
        request_count = self.request_counts[endpoint]
        error_count = self.error_counts[endpoint]
        
        if not response_times:
            return {
                "endpoint": endpoint,
                "request_count": request_count,
                "error_count": error_count,
                "error_rate": 0.0,
                "avg_response_time": 0.0,
                "p95_response_time": 0.0,
                "p99_response_time": 0.0
            }
        
        sorted_times = sorted(response_times)
        count = len(sorted_times)
        
        return {
            "endpoint": endpoint,
            "request_count": request_count,
            "error_count": error_count,
            "error_rate": (error_count / request_count * 100) if request_count > 0 else 0.0,
            "avg_response_time": sum(response_times) / count,
            "p95_response_time": sorted_times[int(count * 0.95)] if count > 0 else 0.0,
            "p99_response_time": sorted_times[int(count * 0.99)] if count > 0 else 0.0
        }
    
    def get_all_endpoint_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get statistics for all endpoints."""
        return {endpoint: self.get_endpoint_stats(endpoint) for endpoint in self.request_counts.keys()}


class BusinessMetricsCollector:
    """Business metrics collector for Platform BI."""
    
    def __init__(self, metrics_collector: MetricsCollector):
        """Initialize business metrics collector."""
        self.metrics = metrics_collector
        self.logger = logging.getLogger(__name__)
    
    def record_sales_metric(self, metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Record a sales metric."""
        self.metrics.set_gauge(f"sales_{metric_name}", value, labels)
        self.logger.debug(f"Recorded sales metric: {metric_name} = {value}")
    
    def record_revenue_metric(self, metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Record a revenue metric."""
        self.metrics.set_gauge(f"revenue_{metric_name}", value, labels)
        self.logger.debug(f"Recorded revenue metric: {metric_name} = {value}")
    
    def record_customer_metric(self, metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Record a customer metric."""
        self.metrics.set_gauge(f"customer_{metric_name}", value, labels)
        self.logger.debug(f"Recorded customer metric: {metric_name} = {value}")
    
    def record_roi_metric(self, metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Record an ROI metric."""
        self.metrics.set_gauge(f"roi_{metric_name}", value, labels)
        self.logger.debug(f"Recorded ROI metric: {metric_name} = {value}")
    
    def increment_business_counter(self, counter_name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Increment a business counter."""
        self.metrics.increment_counter(f"business_{counter_name}", value, labels)
        self.logger.debug(f"Incremented business counter: {counter_name} by {value}")


class MonitoringService:
    """Main monitoring service for Platform BI."""
    
    def __init__(self):
        """Initialize monitoring service."""
        self.metrics = MetricsCollector()
        self.alert_manager = AlertManager()
        self.performance_monitor = PerformanceMonitor(self.metrics)
        self.business_metrics = BusinessMetricsCollector(self.metrics)
        self.logger = logging.getLogger(__name__)
        
        # Register default alert rules
        self._register_default_alert_rules()
    
    def _register_default_alert_rules(self):
        """Register default alert rules."""
        
        async def high_response_time_alert(metrics: MetricsCollector) -> Optional[Alert]:
            """Alert for high response times."""
            response_time_stats = metrics.get_histogram_stats("http_request_duration_seconds")
            if response_time_stats["p95"] > 0.2:  # 200ms
                return Alert(
                    id=f"high_response_time_{int(time.time())}",
                    title="High Response Time",
                    description=f"P95 response time is {response_time_stats['p95']:.3f}s (threshold: 0.2s)",
                    severity=AlertSeverity.WARNING,
                    timestamp=datetime.utcnow(),
                    metadata={"p95_response_time": response_time_stats["p95"]}
                )
            return None
        
        async def high_error_rate_alert(metrics: MetricsCollector) -> Optional[Alert]:
            """Alert for high error rates."""
            error_count = metrics.get_counter_value("http_errors_total")
            total_requests = metrics.get_counter_value("http_requests_total")
            
            if total_requests > 0:
                error_rate = (error_count / total_requests) * 100
                if error_rate > 5.0:  # 5%
                    return Alert(
                        id=f"high_error_rate_{int(time.time())}",
                        title="High Error Rate",
                        description=f"Error rate is {error_rate:.2f}% (threshold: 5%)",
                        severity=AlertSeverity.CRITICAL,
                        timestamp=datetime.utcnow(),
                        metadata={"error_rate": error_rate, "error_count": error_count}
                    )
            return None
        
        async def low_revenue_alert(metrics: MetricsCollector) -> Optional[Alert]:
            """Alert for low revenue."""
            revenue = metrics.get_gauge_value("revenue_total_revenue")
            if revenue > 0 and revenue < 10000:  # $10,000 threshold
                return Alert(
                    id=f"low_revenue_{int(time.time())}",
                    title="Low Revenue",
                    description=f"Total revenue is ${revenue:,.2f} (threshold: $10,000)",
                    severity=AlertSeverity.WARNING,
                    timestamp=datetime.utcnow(),
                    metadata={"revenue": revenue}
                )
            return None
        
        # Register alert rules
        self.alert_manager.register_alert_rule("high_response_time", high_response_time_alert)
        self.alert_manager.register_alert_rule("high_error_rate", high_error_rate_alert)
        self.alert_manager.register_alert_rule("low_revenue", low_revenue_alert)
    
    async def start_monitoring(self, interval: int = 60):
        """Start monitoring loop."""
        self.logger.info("Starting monitoring service")
        
        while True:
            try:
                # Check alerts
                await self.alert_manager.check_alerts(self.metrics)
                
                # Update system metrics
                self._update_system_metrics()
                
                # Log monitoring status
                self.logger.debug("Monitoring check completed")
                
                await asyncio.sleep(interval)
                
            except Exception as e:
                self.logger.error(f"Monitoring error: {e}")
                await asyncio.sleep(interval)
    
    def _update_system_metrics(self):
        """Update system metrics."""
        import psutil
        
        # CPU usage
        cpu_percent = psutil.cpu_percent()
        self.metrics.set_gauge("system_cpu_usage_percent", cpu_percent)
        
        # Memory usage
        memory = psutil.virtual_memory()
        self.metrics.set_gauge("system_memory_usage_percent", memory.percent)
        
        # Disk usage
        disk = psutil.disk_usage('/')
        self.metrics.set_gauge("system_disk_usage_percent", (disk.used / disk.total) * 100)
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get overall health status."""
        active_alerts = self.alert_manager.get_active_alerts()
        critical_alerts = [alert for alert in active_alerts if alert.severity == AlertSeverity.CRITICAL]
        
        # Determine overall status
        if critical_alerts:
            status = "critical"
        elif active_alerts:
            status = "warning"
        else:
            status = "healthy"
        
        return {
            "status": status,
            "timestamp": datetime.utcnow().isoformat(),
            "active_alerts": len(active_alerts),
            "critical_alerts": len(critical_alerts),
            "metrics_count": len(self.metrics.get_all_metrics()),
            "endpoints_monitored": len(self.performance_monitor.request_counts)
        }
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get metrics summary."""
        all_metrics = self.metrics.get_all_metrics()
        
        # Group metrics by type
        counters = {name: metric for name, metric in all_metrics.items() if metric.metric_type == MetricType.COUNTER}
        gauges = {name: metric for name, metric in all_metrics.items() if metric.metric_type == MetricType.GAUGE}
        histograms = {name: metric for name, metric in all_metrics.items() if metric.metric_type == MetricType.HISTOGRAM}
        
        return {
            "total_metrics": len(all_metrics),
            "counters": len(counters),
            "gauges": len(gauges),
            "histograms": len(histograms),
            "recent_metrics": list(all_metrics.values())[-10:],  # Last 10 metrics
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        endpoint_stats = self.performance_monitor.get_all_endpoint_stats()
        
        # Calculate overall performance
        total_requests = sum(stats["request_count"] for stats in endpoint_stats.values())
        total_errors = sum(stats["error_count"] for stats in endpoint_stats.values())
        overall_error_rate = (total_errors / total_requests * 100) if total_requests > 0 else 0
        
        # Calculate average response time
        all_response_times = []
        for stats in endpoint_stats.values():
            endpoint = stats["endpoint"]
            response_times = list(self.performance_monitor.response_times[endpoint])
            all_response_times.extend(response_times)
        
        avg_response_time = sum(all_response_times) / len(all_response_times) if all_response_times else 0
        
        return {
            "total_requests": total_requests,
            "total_errors": total_errors,
            "overall_error_rate": overall_error_rate,
            "avg_response_time": avg_response_time,
            "endpoints": endpoint_stats,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_business_metrics_summary(self) -> Dict[str, Any]:
        """Get business metrics summary."""
        all_metrics = self.metrics.get_all_metrics()
        business_metrics = {name: metric for name, metric in all_metrics.items() if name.startswith(("sales_", "revenue_", "customer_", "roi_", "business_"))}
        
        return {
            "business_metrics_count": len(business_metrics),
            "metrics": business_metrics,
            "timestamp": datetime.utcnow().isoformat()
        }


# Global monitoring instance
_monitoring: Optional[MonitoringService] = None


async def init_monitoring() -> MonitoringService:
    """Initialize the global monitoring service."""
    global _monitoring
    
    if _monitoring is None:
        try:
            # Create monitoring service
            _monitoring = MonitoringService()
            
            # Initialize alert rules
            _monitoring._register_default_alert_rules()
            
            logger.info("✅ Monitoring service initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize monitoring service: {e}")
            raise
    
    return _monitoring


def get_monitoring() -> Optional[MonitoringService]:
    """Get the global monitoring service instance."""
    return _monitoring
