"""
Workflow Monitoring Service
Handles workflow monitoring, debugging, and analytics.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional
from uuid import UUID

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import WorkflowMonitoring

logger = structlog.get_logger(__name__)


class WorkflowMonitoringService:
    """Service for workflow monitoring operations."""
    
    def __init__(self, db_manager: Optional[Any] = None, cache_manager: Optional[Any] = None):
        """Initialize the workflow monitoring service."""
        self.logger = logger.bind(service="workflow_monitoring")
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        self.logger.info("Workflow Monitoring Service initialized")
    
    async def get_execution_monitoring(
        self,
        execution_id: str,
        include_metrics: bool = True
    ) -> Dict[str, Any]:
        """Get monitoring data for a workflow execution."""
        try:
            self.logger.info("Getting execution monitoring data", execution_id=execution_id)
            
            # Get execution details
            if self.db_manager:
                execution_data = await self.db_manager.get_workflow_execution_by_id(execution_id)
            else:
                execution_data = None
            
            if not execution_data:
                return {"error": "Execution not found"}
            
            monitoring_data = {
                "execution_id": execution_id,
                "workflow_id": execution_data.get("workflow_id"),
                "status": execution_data.get("execution_status"),
                "started_at": execution_data.get("execution_started_at"),
                "completed_at": execution_data.get("execution_completed_at"),
                "duration_seconds": execution_data.get("execution_duration_seconds"),
                "steps_completed": execution_data.get("steps_completed", 0),
                "total_steps": execution_data.get("total_steps", 0),
                "success_rate": execution_data.get("success_rate", 0.0),
                "error_count": execution_data.get("error_count", 0),
                "warning_count": execution_data.get("warning_count", 0)
            }
            
            if include_metrics:
                # Get performance metrics
                metrics = await self._get_execution_metrics(execution_id)
                monitoring_data["metrics"] = metrics
                
                # Get resource usage
                resource_usage = await self._get_execution_resource_usage(execution_id)
                monitoring_data["resource_usage"] = resource_usage
            
            self.logger.info("Execution monitoring data retrieved successfully", 
                           execution_id=execution_id)
            return monitoring_data
            
        except Exception as e:
            self.logger.error("Failed to get execution monitoring data", 
                            error=str(e), execution_id=execution_id)
            return {"error": str(e)}
    
    async def _get_execution_metrics(self, execution_id: str) -> Dict[str, Any]:
        """Get performance metrics for an execution."""
        try:
            # Get monitoring records
            if self.db_manager:
                monitoring_records = await self.db_manager.get_execution_monitoring_records(execution_id)
            else:
                monitoring_records = []
            
            metrics = {
                "cpu_usage": [],
                "memory_usage": [],
                "disk_usage": [],
                "network_io": [],
                "execution_times": [],
                "error_rates": []
            }
            
            for record in monitoring_records:
                if record.get("monitoring_type") == "performance":
                    data = record.get("monitoring_data", {})
                    timestamp = record.get("monitoring_timestamp")
                    
                    if "cpu_usage" in data:
                        metrics["cpu_usage"].append({
                            "timestamp": timestamp,
                            "value": data["cpu_usage"]
                        })
                    
                    if "memory_usage" in data:
                        metrics["memory_usage"].append({
                            "timestamp": timestamp,
                            "value": data["memory_usage"]
                        })
                    
                    if "disk_usage" in data:
                        metrics["disk_usage"].append({
                            "timestamp": timestamp,
                            "value": data["disk_usage"]
                        })
            
            return metrics
            
        except Exception as e:
            self.logger.error("Failed to get execution metrics", error=str(e))
            return {}
    
    async def _get_execution_resource_usage(self, execution_id: str) -> Dict[str, Any]:
        """Get resource usage for an execution."""
        try:
            # Get resource usage data
            if self.db_manager:
                resource_data = await self.db_manager.get_execution_resource_usage(execution_id)
            else:
                resource_data = {}
            
            return {
                "cpu_peak": resource_data.get("cpu_peak", 0),
                "memory_peak": resource_data.get("memory_peak", 0),
                "disk_peak": resource_data.get("disk_peak", 0),
                "network_io_total": resource_data.get("network_io_total", 0),
                "execution_time_seconds": resource_data.get("execution_time_seconds", 0)
            }
            
        except Exception as e:
            self.logger.error("Failed to get execution resource usage", error=str(e))
            return {}
    
    async def get_execution_alerts(self, execution_id: str) -> List[Dict[str, Any]]:
        """Get alerts for a workflow execution."""
        try:
            self.logger.info("Getting execution alerts", execution_id=execution_id)
            
            alerts = []
            
            # Get execution details
            if self.db_manager:
                execution_data = await self.db_manager.get_workflow_execution_by_id(execution_id)
            else:
                execution_data = {}
            
            if not execution_data:
                return [{"type": "error", "message": "Execution not found", "severity": "high"}]
            
            # Check for performance alerts
            duration = execution_data.get("execution_duration_seconds", 0)
            if duration > 300:  # 5 minutes
                alerts.append({
                    "type": "performance",
                    "message": f"Execution took {duration} seconds, which is longer than expected",
                    "severity": "medium",
                    "metric": "duration",
                    "value": duration,
                    "threshold": 300
                })
            
            # Check for error alerts
            error_count = execution_data.get("error_count", 0)
            if error_count > 0:
                alerts.append({
                    "type": "error",
                    "message": f"Execution had {error_count} errors",
                    "severity": "high",
                    "metric": "error_count",
                    "value": error_count
                })
            
            # Check for success rate alerts
            success_rate = execution_data.get("success_rate", 0)
            if success_rate < 0.8:  # 80%
                alerts.append({
                    "type": "success_rate",
                    "message": f"Success rate is {success_rate:.2%}, below threshold",
                    "severity": "high",
                    "metric": "success_rate",
                    "value": success_rate,
                    "threshold": 0.8
                })
            
            # Check for resource usage alerts
            resource_usage = await self._get_execution_resource_usage(execution_id)
            if resource_usage.get("cpu_peak", 0) > 90:
                alerts.append({
                    "type": "resource",
                    "message": f"CPU usage peaked at {resource_usage['cpu_peak']}%",
                    "severity": "medium",
                    "metric": "cpu_usage",
                    "value": resource_usage["cpu_peak"],
                    "threshold": 90
                })
            
            self.logger.info("Execution alerts retrieved successfully", 
                           execution_id=execution_id, alert_count=len(alerts))
            return alerts
            
        except Exception as e:
            self.logger.error("Failed to get execution alerts", 
                            error=str(e), execution_id=execution_id)
            return [{"type": "error", "message": str(e), "severity": "high"}]
    
    async def get_execution_recommendations(self, execution_id: str) -> List[str]:
        """Get recommendations for improving workflow execution."""
        try:
            self.logger.info("Getting execution recommendations", execution_id=execution_id)
            
            recommendations = []
            
            # Get execution details
            if self.db_manager:
                execution_data = await self.db_manager.get_workflow_execution_by_id(execution_id)
            else:
                execution_data = {}
            
            if not execution_data:
                return ["Execution not found - check execution ID"]
            
            # Analyze execution performance
            duration = execution_data.get("execution_duration_seconds", 0)
            success_rate = execution_data.get("success_rate", 0)
            error_count = execution_data.get("error_count", 0)
            
            # Duration recommendations
            if duration > 600:  # 10 minutes
                recommendations.append("Consider breaking down the workflow into smaller, parallel steps")
            elif duration > 300:  # 5 minutes
                recommendations.append("Workflow execution time is high - consider optimization")
            
            # Success rate recommendations
            if success_rate < 0.9:  # 90%
                recommendations.append("Success rate is low - review error handling and retry logic")
            elif success_rate < 0.95:  # 95%
                recommendations.append("Consider improving error handling to increase success rate")
            
            # Error count recommendations
            if error_count > 5:
                recommendations.append("High error count - investigate and fix root causes")
            elif error_count > 0:
                recommendations.append("Some errors occurred - review error logs for patterns")
            
            # Resource usage recommendations
            resource_usage = await self._get_execution_resource_usage(execution_id)
            if resource_usage.get("memory_peak", 0) > 80:
                recommendations.append("High memory usage - consider memory optimization")
            
            if resource_usage.get("cpu_peak", 0) > 90:
                recommendations.append("High CPU usage - consider load balancing or scaling")
            
            # General recommendations
            if not recommendations:
                recommendations.append("Workflow execution is performing well")
            
            self.logger.info("Execution recommendations generated successfully", 
                           execution_id=execution_id, recommendation_count=len(recommendations))
            return recommendations
            
        except Exception as e:
            self.logger.error("Failed to get execution recommendations", 
                            error=str(e), execution_id=execution_id)
            return [f"Error generating recommendations: {str(e)}"]
    
    async def debug_workflow_issues(
        self,
        workflow_id: UUID,
        execution_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Debug workflow issues and failures."""
        try:
            self.logger.info("Debugging workflow issues", 
                           workflow_id=str(workflow_id), execution_id=execution_id)
            
            debug_info = {
                "workflow_id": str(workflow_id),
                "execution_id": execution_id,
                "debug_timestamp": datetime.now(timezone.utc).isoformat(),
                "issues": [],
                "recommendations": [],
                "metrics": {}
            }
            
            # Get workflow definition
            if self.db_manager:
                workflow_data = await self.db_manager.get_workflow_definition(workflow_id)
            else:
                workflow_data = {}
            
            if not workflow_data:
                debug_info["issues"].append({
                    "type": "workflow_not_found",
                    "severity": "high",
                    "message": "Workflow definition not found"
                })
                return debug_info
            
            # Analyze workflow configuration
            config_issues = await self._analyze_workflow_config(workflow_data)
            debug_info["issues"].extend(config_issues)
            
            # Analyze recent executions
            execution_issues = await self._analyze_recent_executions(workflow_id, execution_id)
            debug_info["issues"].extend(execution_issues)
            
            # Analyze dependencies
            dependency_issues = await self._analyze_dependencies(workflow_id)
            debug_info["issues"].extend(dependency_issues)
            
            # Generate recommendations
            debug_info["recommendations"] = await self._generate_debug_recommendations(debug_info["issues"])
            
            # Get performance metrics
            debug_info["metrics"] = await self._get_workflow_performance_metrics(workflow_id)
            
            self.logger.info("Workflow issues debugged successfully", 
                           workflow_id=str(workflow_id), issue_count=len(debug_info["issues"]))
            return debug_info
            
        except Exception as e:
            self.logger.error("Failed to debug workflow issues", 
                            error=str(e), workflow_id=str(workflow_id))
            return {
                "workflow_id": str(workflow_id),
                "execution_id": execution_id,
                "error": str(e),
                "issues": [{"type": "debug_error", "severity": "high", "message": str(e)}],
                "recommendations": [],
                "metrics": {}
            }
    
    async def _analyze_workflow_config(self, workflow_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze workflow configuration for issues."""
        issues = []
        
        try:
            config = workflow_data.get("workflow_config", {})
            
            # Check for missing required fields
            if not config.get("steps"):
                issues.append({
                    "type": "missing_steps",
                    "severity": "high",
                    "message": "Workflow configuration missing steps definition"
                })
            
            # Check for timeout configuration
            if not config.get("timeout_seconds"):
                issues.append({
                    "type": "missing_timeout",
                    "severity": "medium",
                    "message": "Workflow missing timeout configuration"
                })
            
            # Check for retry policy
            if not config.get("retry_policy"):
                issues.append({
                    "type": "missing_retry_policy",
                    "severity": "medium",
                    "message": "Workflow missing retry policy configuration"
                })
            
        except Exception as e:
            issues.append({
                "type": "config_analysis_error",
                "severity": "medium",
                "message": f"Error analyzing workflow configuration: {str(e)}"
            })
        
        return issues
    
    async def _analyze_recent_executions(
        self,
        workflow_id: UUID,
        execution_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Analyze recent executions for issues."""
        issues = []
        
        try:
            # Get recent executions
            if self.db_manager:
                if execution_id:
                    executions = [await self.db_manager.get_workflow_execution_by_id(execution_id)]
                else:
                    executions = await self.db_manager.get_recent_workflow_executions(workflow_id, limit=10)
            else:
                executions = []
            
            if not executions:
                return issues
            
            # Analyze execution patterns
            failed_executions = [e for e in executions if e.get("execution_status") == "failed"]
            if len(failed_executions) > len(executions) * 0.3:  # More than 30% failure rate
                issues.append({
                    "type": "high_failure_rate",
                    "severity": "high",
                    "message": f"High failure rate: {len(failed_executions)}/{len(executions)} executions failed"
                })
            
            # Check for timeout issues
            timeout_executions = [e for e in executions if e.get("execution_status") == "timeout"]
            if timeout_executions:
                issues.append({
                    "type": "timeout_issues",
                    "severity": "medium",
                    "message": f"{len(timeout_executions)} executions timed out"
                })
            
            # Check for performance issues
            long_executions = [e for e in executions if e.get("execution_duration_seconds", 0) > 300]
            if long_executions:
                issues.append({
                    "type": "performance_issues",
                    "severity": "medium",
                    "message": f"{len(long_executions)} executions took longer than 5 minutes"
                })
            
        except Exception as e:
            issues.append({
                "type": "execution_analysis_error",
                "severity": "medium",
                "message": f"Error analyzing executions: {str(e)}"
            })
        
        return issues
    
    async def _analyze_dependencies(self, workflow_id: UUID) -> List[Dict[str, Any]]:
        """Analyze workflow dependencies for issues."""
        issues = []
        
        try:
            # Get dependencies
            if self.db_manager:
                dependencies = await self.db_manager.get_workflow_dependencies(workflow_id)
            else:
                dependencies = []
            
            # Check for circular dependencies
            # This would require more sophisticated analysis
            if len(dependencies) > 10:
                issues.append({
                    "type": "complex_dependencies",
                    "severity": "low",
                    "message": f"Workflow has {len(dependencies)} dependencies, consider simplification"
                })
            
            # Check for inactive dependencies
            inactive_deps = [d for d in dependencies if not d.get("is_active", True)]
            if inactive_deps:
                issues.append({
                    "type": "inactive_dependencies",
                    "severity": "medium",
                    "message": f"{len(inactive_deps)} dependencies are inactive"
                })
            
        except Exception as e:
            issues.append({
                "type": "dependency_analysis_error",
                "severity": "medium",
                "message": f"Error analyzing dependencies: {str(e)}"
            })
        
        return issues
    
    async def _generate_debug_recommendations(self, issues: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on identified issues."""
        recommendations = []
        
        issue_types = [issue["type"] for issue in issues]
        
        if "missing_steps" in issue_types:
            recommendations.append("Define workflow steps in the configuration")
        
        if "missing_timeout" in issue_types:
            recommendations.append("Configure appropriate timeout values for workflow execution")
        
        if "missing_retry_policy" in issue_types:
            recommendations.append("Implement retry policy for better error handling")
        
        if "high_failure_rate" in issue_types:
            recommendations.append("Investigate and fix root causes of execution failures")
        
        if "timeout_issues" in issue_types:
            recommendations.append("Increase timeout values or optimize workflow performance")
        
        if "performance_issues" in issue_types:
            recommendations.append("Optimize workflow steps and consider parallel execution")
        
        if "complex_dependencies" in issue_types:
            recommendations.append("Simplify workflow dependencies to reduce complexity")
        
        if "inactive_dependencies" in issue_types:
            recommendations.append("Review and clean up inactive dependencies")
        
        if not recommendations:
            recommendations.append("No specific recommendations - workflow appears to be well configured")
        
        return recommendations
    
    async def _get_workflow_performance_metrics(self, workflow_id: UUID) -> Dict[str, Any]:
        """Get performance metrics for a workflow."""
        try:
            # Get recent executions
            if self.db_manager:
                executions = await self.db_manager.get_recent_workflow_executions(workflow_id, limit=100)
            else:
                executions = []
            
            if not executions:
                return {}
            
            # Calculate metrics
            total_executions = len(executions)
            successful_executions = len([e for e in executions if e.get("execution_status") == "completed"])
            failed_executions = len([e for e in executions if e.get("execution_status") == "failed"])
            
            durations = [e.get("execution_duration_seconds", 0) for e in executions if e.get("execution_duration_seconds")]
            avg_duration = sum(durations) / len(durations) if durations else 0
            max_duration = max(durations) if durations else 0
            min_duration = min(durations) if durations else 0
            
            return {
                "total_executions": total_executions,
                "successful_executions": successful_executions,
                "failed_executions": failed_executions,
                "success_rate": successful_executions / total_executions if total_executions > 0 else 0,
                "average_duration_seconds": avg_duration,
                "max_duration_seconds": max_duration,
                "min_duration_seconds": min_duration
            }
            
        except Exception as e:
            self.logger.error("Failed to get workflow performance metrics", error=str(e))
            return {}
    
    async def sync_execution_metrics(
        self,
        workflow_id: UUID,
        execution_id: str
    ) -> int:
        """Sync execution metrics to analytics database."""
        try:
            self.logger.info("Syncing execution metrics", 
                           workflow_id=str(workflow_id), execution_id=execution_id)
            
            # Get execution data
            if self.db_manager:
                execution_data = await self.db_manager.get_workflow_execution_by_id(execution_id)
            else:
                execution_data = {}
            
            if not execution_data:
                return 0
            
            # Prepare analytics data
            analytics_data = {
                "event_date": datetime.now().date(),
                "event_time": datetime.now(),
                "workflow_id": str(workflow_id),
                "workflow_name": execution_data.get("workflow_name", "unknown"),
                "workflow_type": execution_data.get("workflow_type", "unknown"),
                "execution_id": execution_id,
                "execution_status": execution_data.get("execution_status", "unknown"),
                "execution_duration_seconds": execution_data.get("execution_duration_seconds", 0),
                "steps_completed": execution_data.get("steps_completed", 0),
                "total_steps": execution_data.get("total_steps", 0),
                "success_rate": execution_data.get("success_rate", 0.0),
                "error_count": execution_data.get("error_count", 0),
                "warning_count": execution_data.get("warning_count", 0),
                "country": "unknown",
                "region": "unknown",
                "environment": "production"
            }
            
            # Sync to analytics database
            if self.db_manager:
                synced_count = await self.db_manager.sync_workflow_analytics(analytics_data)
            else:
                synced_count = 1  # Mock sync
            
            self.logger.info("Execution metrics synced successfully", 
                           synced_count=synced_count)
            return synced_count
            
        except Exception as e:
            self.logger.error("Failed to sync execution metrics", 
                            error=str(e), workflow_id=str(workflow_id))
            return 0
    
    async def get_execution_performance_analytics(self, time_period: str) -> Dict[str, Any]:
        """Get execution performance analytics."""
        try:
            self.logger.info("Getting execution performance analytics", time_period=time_period)
            
            # Calculate time range
            end_date = datetime.now()
            if time_period == "1d":
                start_date = end_date - timedelta(days=1)
            elif time_period == "7d":
                start_date = end_date - timedelta(days=7)
            elif time_period == "30d":
                start_date = end_date - timedelta(days=30)
            else:
                start_date = end_date - timedelta(days=30)
            
            # Get analytics data
            if self.db_manager:
                analytics_data = await self.db_manager.get_workflow_execution_analytics(
                    start_date, end_date
                )
            else:
                analytics_data = []
            
            # Process analytics
            total_executions = len(analytics_data)
            successful_executions = len([d for d in analytics_data if d.get("execution_status") == "completed"])
            failed_executions = len([d for d in analytics_data if d.get("execution_status") == "failed"])
            
            durations = [d.get("execution_duration_seconds", 0) for d in analytics_data]
            avg_duration = sum(durations) / len(durations) if durations else 0
            
            return {
                "time_period": time_period,
                "total_executions": total_executions,
                "successful_executions": successful_executions,
                "failed_executions": failed_executions,
                "success_rate": successful_executions / total_executions if total_executions > 0 else 0,
                "average_duration_seconds": avg_duration,
                "analytics_data": analytics_data
            }
            
        except Exception as e:
            self.logger.error("Failed to get execution performance analytics", error=str(e))
            return {"error": str(e)}
    
    async def get_dependency_analysis_analytics(self, time_period: str) -> Dict[str, Any]:
        """Get dependency analysis analytics."""
        try:
            self.logger.info("Getting dependency analysis analytics", time_period=time_period)
            
            # Mock implementation - would query dependency analytics
            return {
                "time_period": time_period,
                "total_dependencies": 0,
                "resolved_dependencies": 0,
                "failed_dependencies": 0,
                "average_resolution_time": 0.0,
                "analytics_data": []
            }
            
        except Exception as e:
            self.logger.error("Failed to get dependency analysis analytics", error=str(e))
            return {"error": str(e)}
    
    async def get_schedule_performance_analytics(self, time_period: str) -> Dict[str, Any]:
        """Get schedule performance analytics."""
        try:
            self.logger.info("Getting schedule performance analytics", time_period=time_period)
            
            # Mock implementation - would query schedule analytics
            return {
                "time_period": time_period,
                "total_schedules": 0,
                "active_schedules": 0,
                "execution_count": 0,
                "success_count": 0,
                "failure_count": 0,
                "analytics_data": []
            }
            
        except Exception as e:
            self.logger.error("Failed to get schedule performance analytics", error=str(e))
            return {"error": str(e)}
    
    async def get_error_analysis_analytics(self, time_period: str) -> Dict[str, Any]:
        """Get error analysis analytics."""
        try:
            self.logger.info("Getting error analysis analytics", time_period=time_period)
            
            # Mock implementation - would query error analytics
            return {
                "time_period": time_period,
                "total_errors": 0,
                "error_types": {},
                "error_trends": [],
                "analytics_data": []
            }
            
        except Exception as e:
            self.logger.error("Failed to get error analysis analytics", error=str(e))
            return {"error": str(e)}
    
    async def generate_analytics_summary(
        self,
        analytics_data: Dict[str, Any],
        analytics_type: str
    ) -> Dict[str, Any]:
        """Generate summary from analytics data."""
        try:
            summary = {
                "analytics_type": analytics_type,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "summary": {}
            }
            
            if analytics_type == "execution_performance":
                summary["summary"] = {
                    "total_executions": analytics_data.get("total_executions", 0),
                    "success_rate": analytics_data.get("success_rate", 0.0),
                    "average_duration": analytics_data.get("average_duration_seconds", 0)
                }
            elif analytics_type == "dependency_analysis":
                summary["summary"] = {
                    "total_dependencies": analytics_data.get("total_dependencies", 0),
                    "resolved_dependencies": analytics_data.get("resolved_dependencies", 0)
                }
            elif analytics_type == "schedule_performance":
                summary["summary"] = {
                    "total_schedules": analytics_data.get("total_schedules", 0),
                    "execution_count": analytics_data.get("execution_count", 0)
                }
            elif analytics_type == "error_analysis":
                summary["summary"] = {
                    "total_errors": analytics_data.get("total_errors", 0),
                    "error_types": analytics_data.get("error_types", {})
                }
            
            return summary
            
        except Exception as e:
            self.logger.error("Failed to generate analytics summary", error=str(e))
            return {"error": str(e)}
