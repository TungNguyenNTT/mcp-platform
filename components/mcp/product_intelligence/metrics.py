"""
Performance monitoring and metrics collection for Product Intelligence MCP Server.

This module provides comprehensive metrics collection, performance monitoring,
and alerting capabilities for the product intelligence system.
"""

import asyncio
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field
from enum import Enum

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

logger = structlog.get_logger(__name__)


class MetricType(Enum):
    """Types of metrics supported."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"


@dataclass
class MetricPoint:
    """A single metric data point."""
    name: str
    value: float
    timestamp: datetime
    tags: Dict[str, str] = field(default_factory=dict)
    metric_type: MetricType = MetricType.GAUGE


@dataclass
class AlertThreshold:
    """Alert threshold configuration."""
    metric_name: str
    threshold_value: float
    comparison: str  # "gt", "lt", "eq", "gte", "lte"
    severity: str  # "low", "medium", "high", "critical"
    message: str
    enabled: bool = True


class MetricsCollector:
    """Collects and stores metrics data."""
    
    def __init__(self, max_history: int = 10000):
        self.max_history = max_history
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_history))
        self.counters: Dict[str, float] = defaultdict(float)
        self.gauges: Dict[str, float] = defaultdict(float)
        self.histograms: Dict[str, List[float]] = defaultdict(list)
        self.timers: Dict[str, List[float]] = defaultdict(list)
        self.logger = structlog.get_logger(__name__)
        self._lock = asyncio.Lock()
    
    async def record_metric(
        self, 
        name: str, 
        value: float, 
        metric_type: MetricType = MetricType.GAUGE,
        tags: Optional[Dict[str, str]] = None
    ):
        """Record a metric value."""
        async with self._lock:
            timestamp = datetime.utcnow()
            metric_point = MetricPoint(
                name=name,
                value=value,
                timestamp=timestamp,
                tags=tags or {},
                metric_type=metric_type
            )
            
            self.metrics[name].append(metric_point)
            
            # Update specific metric stores
            if metric_type == MetricType.COUNTER:
                self.counters[name] += value
            elif metric_type == MetricType.GAUGE:
                self.gauges[name] = value
            elif metric_type == MetricType.HISTOGRAM:
                self.histograms[name].append(value)
            elif metric_type == MetricType.TIMER:
                self.timers[name].append(value)
    
    async def increment_counter(self, name: str, value: float = 1.0, tags: Optional[Dict[str, str]] = None):
        """Increment a counter metric."""
        await self.record_metric(name, value, MetricType.COUNTER, tags)
    
    async def set_gauge(self, name: str, value: float, tags: Optional[Dict[str, str]] = None):
        """Set a gauge metric value."""
        await self.record_metric(name, value, MetricType.GAUGE, tags)
    
    async def record_histogram(self, name: str, value: float, tags: Optional[Dict[str, str]] = None):
        """Record a histogram value."""
        await self.record_metric(name, value, MetricType.HISTOGRAM, tags)
    
    async def record_timer(self, name: str, duration_seconds: float, tags: Optional[Dict[str, str]] = None):
        """Record a timer duration."""
        await self.record_metric(name, duration_seconds, MetricType.TIMER, tags)
    
    async def get_metric_summary(self, name: str, time_window: Optional[timedelta] = None) -> Dict[str, Any]:
        """Get summary statistics for a metric."""
        async with self._lock:
            if name not in self.metrics:
                return {}
            
            points = list(self.metrics[name])
            
            if time_window:
                cutoff = datetime.utcnow() - time_window
                points = [p for p in points if p.timestamp >= cutoff]
            
            if not points:
                return {}
            
            values = [p.value for p in points]
            
            return {
                "name": name,
                "count": len(values),
                "min": min(values),
                "max": max(values),
                "mean": sum(values) / len(values),
                "latest": values[-1] if values else None,
                "time_window": str(time_window) if time_window else "all"
            }
    
    async def get_all_metrics(self) -> Dict[str, Any]:
        """Get all current metrics."""
        async with self._lock:
            return {
                "counters": dict(self.counters),
                "gauges": dict(self.gauges),
                "histogram_stats": {
                    name: {
                        "count": len(values),
                        "min": min(values) if values else 0,
                        "max": max(values) if values else 0,
                        "mean": sum(values) / len(values) if values else 0
                    }
                    for name, values in self.histograms.items()
                },
                "timer_stats": {
                    name: {
                        "count": len(values),
                        "min": min(values) if values else 0,
                        "max": max(values) if values else 0,
                        "mean": sum(values) / len(values) if values else 0,
                        "p95": self._percentile(values, 95) if values else 0,
                        "p99": self._percentile(values, 99) if values else 0
                    }
                    for name, values in self.timers.items()
                }
            }
    
    def _percentile(self, values: List[float], percentile: int) -> float:
        """Calculate percentile of values."""
        if not values:
            return 0.0
        sorted_values = sorted(values)
        index = int((percentile / 100) * len(sorted_values))
        return sorted_values[min(index, len(sorted_values) - 1)]


class PerformanceMonitor:
    """Monitors performance and collects business metrics."""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics = metrics_collector
        self.logger = structlog.get_logger(__name__)
        self._active_requests: Dict[str, float] = {}
    
    async def start_request_timer(self, request_id: str) -> None:
        """Start timing a request."""
        self._active_requests[request_id] = time.time()
    
    async def end_request_timer(self, request_id: str, operation: str) -> None:
        """End timing a request and record metrics."""
        if request_id in self._active_requests:
            duration = time.time() - self._active_requests[request_id]
            del self._active_requests[request_id]
            
            await self.metrics.record_timer(f"request_duration", duration, {"operation": operation})
            await self.metrics.increment_counter(f"requests_total", 1, {"operation": operation})
            
            # Record response time buckets
            if duration < 0.1:
                bucket = "fast"
            elif duration < 0.5:
                bucket = "medium"
            elif duration < 1.0:
                bucket = "slow"
            else:
                bucket = "very_slow"
            
            await self.metrics.increment_counter(f"request_duration_bucket", 1, {
                "operation": operation,
                "bucket": bucket
            })
    
    async def record_database_operation(
        self, 
        operation: str, 
        duration: float, 
        success: bool,
        table: Optional[str] = None
    ):
        """Record database operation metrics."""
        tags = {
            "operation": operation,
            "success": str(success),
            "table": table or "unknown"
        }
        
        await self.metrics.record_timer(f"database_operation_duration", duration, tags)
        await self.metrics.increment_counter(f"database_operations_total", 1, tags)
        
        if not success:
            await self.metrics.increment_counter(f"database_errors_total", 1, tags)
    
    async def record_cache_operation(
        self, 
        operation: str, 
        hit: bool, 
        duration: float
    ):
        """Record cache operation metrics."""
        tags = {
            "operation": operation,
            "hit": str(hit)
        }
        
        await self.metrics.record_timer(f"cache_operation_duration", duration, tags)
        await self.metrics.increment_counter(f"cache_operations_total", 1, tags)
        
        if hit:
            await self.metrics.increment_counter(f"cache_hits_total", 1, tags)
        else:
            await self.metrics.increment_counter(f"cache_misses_total", 1, tags)
    
    async def record_business_metric(
        self, 
        metric_name: str, 
        value: float, 
        category: str,
        tags: Optional[Dict[str, str]] = None
    ):
        """Record business-specific metrics."""
        business_tags = {"category": category}
        if tags:
            business_tags.update(tags)
        
        await self.metrics.set_gauge(f"business_{metric_name}", value, business_tags)
    
    async def record_error(self, error_type: str, operation: str, error_message: str):
        """Record error metrics."""
        tags = {
            "error_type": error_type,
            "operation": operation
        }
        
        await self.metrics.increment_counter(f"errors_total", 1, tags)
        self.logger.error("Error recorded", error_type=error_type, operation=operation, message=error_message)


class AlertManager:
    """Manages alerting based on metric thresholds."""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics = metrics_collector
        self.thresholds: List[AlertThreshold] = []
        self.logger = structlog.get_logger(__name__)
        self._alert_history: deque = deque(maxlen=1000)
    
    def add_threshold(self, threshold: AlertThreshold):
        """Add an alert threshold."""
        self.thresholds.append(threshold)
    
    def add_thresholds(self, thresholds: List[AlertThreshold]):
        """Add multiple alert thresholds."""
        self.thresholds.extend(thresholds)
    
    async def check_alerts(self) -> List[Dict[str, Any]]:
        """Check all thresholds and return triggered alerts."""
        triggered_alerts = []
        
        for threshold in self.thresholds:
            if not threshold.enabled:
                continue
            
            try:
                current_value = await self._get_current_metric_value(threshold.metric_name)
                if current_value is None:
                    continue
                
                if self._evaluate_threshold(current_value, threshold):
                    alert = {
                        "metric_name": threshold.metric_name,
                        "current_value": current_value,
                        "threshold_value": threshold.threshold_value,
                        "comparison": threshold.comparison,
                        "severity": threshold.severity,
                        "message": threshold.message,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                    
                    triggered_alerts.append(alert)
                    self._alert_history.append(alert)
                    
                    self.logger.warning("Alert triggered", **alert)
            
            except Exception as e:
                self.logger.error("Error checking alert threshold", 
                                metric=threshold.metric_name, 
                                error=str(e))
        
        return triggered_alerts
    
    async def _get_current_metric_value(self, metric_name: str) -> Optional[float]:
        """Get current value of a metric."""
        # Try to get from gauges first
        if metric_name in self.metrics.gauges:
            return self.metrics.gauges[metric_name]
        
        # Try to get from counters
        if metric_name in self.metrics.counters:
            return self.metrics.counters[metric_name]
        
        # Try to get from recent metric points
        if metric_name in self.metrics.metrics:
            points = list(self.metrics.metrics[metric_name])
            if points:
                return points[-1].value
        
        return None
    
    def _evaluate_threshold(self, current_value: float, threshold: AlertThreshold) -> bool:
        """Evaluate if threshold condition is met."""
        if threshold.comparison == "gt":
            return current_value > threshold.threshold_value
        elif threshold.comparison == "lt":
            return current_value < threshold.threshold_value
        elif threshold.comparison == "eq":
            return current_value == threshold.threshold_value
        elif threshold.comparison == "gte":
            return current_value >= threshold.threshold_value
        elif threshold.comparison == "lte":
            return current_value <= threshold.threshold_value
        else:
            return False
    
    def get_alert_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent alert history."""
        return list(self._alert_history)[-limit:]


class MetricsService:
    """High-level metrics service for product intelligence operations."""
    
    def __init__(self, metrics_collector: MetricsCollector, performance_monitor: PerformanceMonitor):
        self.metrics = metrics_collector
        self.performance = performance_monitor
        self.logger = structlog.get_logger(__name__)
    
    async def record_product_operation(
        self, 
        operation: str, 
        product_id: str, 
        duration: float, 
        success: bool
    ):
        """Record product-related operation metrics."""
        tags = {
            "operation": operation,
            "product_id": product_id,
            "success": str(success)
        }
        
        await self.metrics.record_timer(f"product_operation_duration", duration, tags)
        await self.metrics.increment_counter(f"product_operations_total", 1, tags)
        
        if success:
            await self.metrics.increment_counter(f"product_operations_success", 1, tags)
        else:
            await self.metrics.increment_counter(f"product_operations_failed", 1, tags)
    
    async def record_analytics_operation(
        self, 
        operation: str, 
        duration: float, 
        data_points: int
    ):
        """Record analytics operation metrics."""
        tags = {"operation": operation}
        
        await self.metrics.record_timer(f"analytics_operation_duration", duration, tags)
        await self.metrics.increment_counter(f"analytics_operations_total", 1, tags)
        await self.metrics.record_histogram(f"analytics_data_points", data_points, tags)
    
    async def record_prediction_operation(
        self, 
        model_name: str, 
        duration: float, 
        accuracy: float,
        success: bool
    ):
        """Record ML prediction operation metrics."""
        tags = {
            "model": model_name,
            "success": str(success)
        }
        
        await self.metrics.record_timer(f"prediction_duration", duration, tags)
        await self.metrics.record_histogram(f"prediction_accuracy", accuracy, tags)
        await self.metrics.increment_counter(f"predictions_total", 1, tags)
        
        if success:
            await self.metrics.increment_counter(f"predictions_success", 1, tags)
        else:
            await self.metrics.increment_counter(f"predictions_failed", 1, tags)
    
    async def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary."""
        all_metrics = await self.metrics.get_all_metrics()
        
        # Calculate key performance indicators
        kpis = {}
        
        # Request performance
        if "request_duration" in all_metrics["timer_stats"]:
            req_stats = all_metrics["timer_stats"]["request_duration"]
            kpis["avg_response_time"] = req_stats["mean"]
            kpis["p95_response_time"] = req_stats["p95"]
            kpis["p99_response_time"] = req_stats["p99"]
        
        # Error rates
        total_requests = all_metrics["counters"].get("requests_total", 0)
        total_errors = all_metrics["counters"].get("errors_total", 0)
        kpis["error_rate"] = (total_errors / total_requests * 100) if total_requests > 0 else 0
        
        # Cache performance
        cache_hits = all_metrics["counters"].get("cache_hits_total", 0)
        cache_misses = all_metrics["counters"].get("cache_misses_total", 0)
        total_cache_ops = cache_hits + cache_misses
        kpis["cache_hit_rate"] = (cache_hits / total_cache_ops * 100) if total_cache_ops > 0 else 0
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "kpis": kpis,
            "metrics": all_metrics
        }


# Global instances
_metrics_collector: Optional[MetricsCollector] = None
_performance_monitor: Optional[PerformanceMonitor] = None
_alert_manager: Optional[AlertManager] = None
_metrics_service: Optional[MetricsService] = None


async def get_metrics_service() -> MetricsService:
    """Get the global metrics service instance."""
    global _metrics_collector, _performance_monitor, _alert_manager, _metrics_service
    
    if _metrics_service is None:
        _metrics_collector = MetricsCollector()
        _performance_monitor = PerformanceMonitor(_metrics_collector)
        _alert_manager = AlertManager(_metrics_collector)
        _metrics_service = MetricsService(_metrics_collector, _performance_monitor)
        
        # Set up default alert thresholds
        await _setup_default_alerts(_alert_manager)
    
    return _metrics_service


async def _setup_default_alerts(alert_manager: AlertManager):
    """Set up default alert thresholds."""
    default_thresholds = [
        AlertThreshold(
            metric_name="request_duration",
            threshold_value=1.0,
            comparison="gt",
            severity="medium",
            message="High response time detected"
        ),
        AlertThreshold(
            metric_name="error_rate",
            threshold_value=5.0,
            comparison="gt",
            severity="high",
            message="High error rate detected"
        ),
        AlertThreshold(
            metric_name="cache_hit_rate",
            threshold_value=80.0,
            comparison="lt",
            severity="low",
            message="Low cache hit rate"
        ),
        AlertThreshold(
            metric_name="database_operation_duration",
            threshold_value=2.0,
            comparison="gt",
            severity="medium",
            message="Slow database operation detected"
        )
    ]
    
    alert_manager.add_thresholds(default_thresholds)
