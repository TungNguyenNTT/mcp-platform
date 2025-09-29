"""
Workflow Orchestration Monitoring Service
Handles monitoring, metrics, and observability for workflow orchestration.
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from enum import Enum

import structlog

logger = structlog.get_logger(__name__)


class MetricType(Enum):
    """Types of metrics to track."""
    WORKFLOW_CREATED = "workflow_created"
    WORKFLOW_EXECUTED = "workflow_executed"
    WORKFLOW_UPDATED = "workflow_updated"
    WORKFLOW_DELETED = "workflow_deleted"
    DEPENDENCIES_MANAGED = "dependencies_managed"
    WORKFLOW_MONITORED = "workflow_monitored"
    WORKFLOW_DEBUGGED = "workflow_debugged"
    DATA_QUERIED = "data_queried"
    METRICS_SYNCED = "metrics_synced"
    ANALYTICS_PROCESSED = "analytics_processed"


class MonitoringService:
    """Service for monitoring and metrics collection."""
    
    def __init__(self):
        """Initialize the monitoring service."""
        self.logger = logger.bind(service="monitoring")
        self.metrics: Dict[str, List[Dict[str, Any]]] = {}
        
        self.logger.info("Monitoring Service initialized")
    
    async def track_metric(
        self,
        metric_type: MetricType,
        data: Dict[str, Any],
        timestamp: Optional[datetime] = None
    ) -> None:
        """Track a metric event."""
        try:
            if timestamp is None:
                timestamp = datetime.now(timezone.utc)
            
            metric_data = {
                "type": metric_type.value,
                "data": data,
                "timestamp": timestamp.isoformat()
            }
            
            if metric_type.value not in self.metrics:
                self.metrics[metric_type.value] = []
            
            self.metrics[metric_type.value].append(metric_data)
            
            # Keep only last 1000 metrics per type
            if len(self.metrics[metric_type.value]) > 1000:
                self.metrics[metric_type.value] = self.metrics[metric_type.value][-1000:]
            
            self.logger.debug("Metric tracked", metric_type=metric_type.value, data=data)
            
        except Exception as e:
            self.logger.error("Failed to track metric", error=str(e), metric_type=metric_type.value)
    
    async def get_metrics(
        self,
        metric_type: Optional[MetricType] = None,
        limit: int = 100
    ) -> Dict[str, Any]:
        """Get metrics data."""
        try:
            if metric_type:
                metrics_data = self.metrics.get(metric_type.value, [])
                return {
                    "metric_type": metric_type.value,
                    "count": len(metrics_data),
                    "data": metrics_data[-limit:]
                }
            else:
                result = {}
                for mt in MetricType:
                    metrics_data = self.metrics.get(mt.value, [])
                    result[mt.value] = {
                        "count": len(metrics_data),
                        "data": metrics_data[-limit:]
                    }
                return result
                
        except Exception as e:
            self.logger.error("Failed to get metrics", error=str(e))
            return {}
    
    async def get_metric_summary(self) -> Dict[str, Any]:
        """Get summary of all metrics."""
        try:
            summary = {}
            for metric_type in MetricType:
                metrics_data = self.metrics.get(metric_type.value, [])
                summary[metric_type.value] = {
                    "total_count": len(metrics_data),
                    "last_24h": len([m for m in metrics_data 
                                    if datetime.fromisoformat(m["timestamp"]) > 
                                    datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)])
                }
            
            return summary
            
        except Exception as e:
            self.logger.error("Failed to get metric summary", error=str(e))
            return {}
