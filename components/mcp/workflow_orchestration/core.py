"""
Workflow Orchestration Business Logic Service
Implements core business logic for workflow orchestration, dependency management, and monitoring.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    WorkflowDefinition,
    WorkflowExecution,
    WorkflowDependency,
    WorkflowSchedule,
    WorkflowMonitoring,
    WorkflowTemplate,
    WorkflowVariable,
    WorkflowNotification,
    WorkflowCreateRequest,
    WorkflowExecuteRequest,
    WorkflowDependencyRequest,
    WorkflowScheduleRequest,
    WorkflowQueryRequest,
    WorkflowUpdateRequest,
    WorkflowResponse,
    WorkflowExecutionResponse,
    WorkflowAnalyticsResponse,
    WorkflowMonitoringResponse,
    DatabaseQueryResult,
    SyncResult,
)
from .temporal_integration import TemporalWorkflowManager
from .kestra_integration import KestraWorkflowManager
from .workflow_management import WorkflowManager
from .dependency_management import DependencyManager
from .workflow_monitoring import WorkflowMonitoringService
from ..database import DatabaseManager, DatabaseConfig
from ..cache import CacheManager, CacheConfig
from .monitoring import MonitoringService, MetricType
from .resilience import (
    ResilienceManager,
    ErrorHandler,
    RetryConfig,
    CircuitBreakerConfig,
    WorkflowOrchestrationError,
    ValidationError,
    WorkflowNotFoundError,
    DatabaseError,
    CacheError,
    WorkflowExecutionError,
    DependencyResolutionError,
)

logger = structlog.get_logger(__name__)


class WorkflowOrchestrationService:
    """Core service for workflow orchestration operations."""
    
    def __init__(
        self,
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[CacheManager] = None,
        temporal_manager: Optional[TemporalWorkflowManager] = None,
        kestra_manager: Optional[KestraWorkflowManager] = None
    ):
        """Initialize the workflow orchestration service."""
        self.logger = logger.bind(service="workflow_orchestration")
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        # Initialize managers
        self.temporal_manager = temporal_manager or TemporalWorkflowManager()
        self.kestra_manager = kestra_manager or KestraWorkflowManager()
        self.workflow_manager = WorkflowManager(db_manager, cache_manager)
        self.dependency_manager = DependencyManager(db_manager, cache_manager)
        self.monitoring_service = WorkflowMonitoringService(db_manager, cache_manager)
        
        # Initialize resilience components
        self.resilience_manager = ResilienceManager()
        self.error_handler = ErrorHandler()
        
        # Initialize monitoring
        self.monitoring = MonitoringService()
        
        self.logger.info("Workflow Orchestration Service initialized")
    
    # Workflow Management Methods
    
    async def create_workflow(
        self,
        workflow_name: str,
        workflow_type: str,
        workflow_description: Optional[str] = None,
        workflow_config: Dict[str, Any] = None,
        temporal_workflow_id: Optional[str] = None,
        kestra_flow_id: Optional[str] = None,
        workflow_data: Dict[str, Any] = None,
        created_by: UUID = None
    ) -> WorkflowResponse:
        """
        Create a new workflow definition.
        
        Args:
            workflow_name: Name of the workflow
            workflow_type: Type of workflow
            workflow_description: Optional description
            workflow_config: Workflow configuration
            temporal_workflow_id: Optional Temporal workflow ID
            kestra_flow_id: Optional Kestra flow ID
            workflow_data: Additional workflow data
            created_by: User ID who created the workflow
            
        Returns:
            WorkflowResponse with creation result
        """
        try:
            self.logger.info("Creating workflow", workflow_name=workflow_name, workflow_type=workflow_type)
            
            # Validate inputs
            if not workflow_name or not workflow_type:
                raise ValidationError("Workflow name and type are required")
            
            # Create workflow definition
            workflow_def = WorkflowDefinition(
                id=uuid4(),
                workflow_name=workflow_name,
                workflow_type=workflow_type,
                workflow_description=workflow_description,
                workflow_config=workflow_config or {},
                temporal_workflow_id=temporal_workflow_id,
                kestra_flow_id=kestra_flow_id,
                workflow_status="draft",
                is_active=True,
                created_by=created_by or uuid4(),
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
                workflow_data=workflow_data or {}
            )
            
            # Save to database
            result = await self.workflow_manager.create_workflow(workflow_def)
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.WORKFLOW_CREATED,
                {"workflow_type": workflow_type, "workflow_id": str(workflow_def.id)}
            )
            
            self.logger.info("Workflow created successfully", workflow_id=str(workflow_def.id))
            
            return WorkflowResponse(
                success=True,
                message="Workflow created successfully",
                data={"workflow_id": str(workflow_def.id), "workflow_name": workflow_name}
            )
            
        except Exception as e:
            self.logger.error("Failed to create workflow", error=str(e), workflow_name=workflow_name)
            return WorkflowResponse(
                success=False,
                message=f"Failed to create workflow: {str(e)}",
                error={"error_type": type(e).__name__, "error_message": str(e)}
            )
    
    async def execute_workflow(
        self,
        workflow_id: UUID,
        execution_data: Dict[str, Any] = None,
        priority: int = 0,
        timeout_seconds: Optional[int] = None,
        retry_policy: Dict[str, Any] = None,
        created_by: UUID = None
    ) -> WorkflowExecutionResponse:
        """
        Execute a workflow with the given parameters.
        
        Args:
            workflow_id: ID of the workflow to execute
            execution_data: Data for workflow execution
            priority: Execution priority
            timeout_seconds: Optional timeout
            retry_policy: Retry policy configuration
            created_by: User ID who initiated execution
            
        Returns:
            WorkflowExecutionResponse with execution details
        """
        try:
            self.logger.info("Executing workflow", workflow_id=str(workflow_id))
            
            # Get workflow definition
            workflow_def = await self.workflow_manager.get_workflow(workflow_id)
            if not workflow_def:
                raise WorkflowNotFoundError(f"Workflow {workflow_id} not found")
            
            # Check dependencies
            dependencies_resolved = await self.dependency_manager.check_dependencies(workflow_id)
            if not dependencies_resolved:
                raise DependencyResolutionError("Workflow dependencies not resolved")
            
            # Create execution record
            execution_id = f"exec_{uuid4().hex[:12]}"
            execution = WorkflowExecution(
                id=uuid4(),
                workflow_id=workflow_id,
                execution_id=execution_id,
                execution_status="pending",
                execution_started_at=datetime.now(timezone.utc),
                created_by=created_by or uuid4(),
                execution_data=execution_data or {},
                priority=priority,
                timeout_seconds=timeout_seconds,
                retry_policy=retry_policy or {}
            )
            
            # Save execution record
            await self.workflow_manager.create_execution(execution)
            
            # Execute workflow based on type
            if workflow_def.temporal_workflow_id:
                result = await self.temporal_manager.execute_workflow(
                    workflow_def.temporal_workflow_id,
                    execution_data or {},
                    execution_id
                )
            elif workflow_def.kestra_flow_id:
                result = await self.kestra_manager.execute_workflow(
                    workflow_def.kestra_flow_id,
                    execution_data or {},
                    execution_id
                )
            else:
                # Execute using internal workflow engine
                result = await self.workflow_manager.execute_workflow_internal(
                    workflow_def,
                    execution_data or {},
                    execution_id
                )
            
            # Update execution with results
            execution.execution_status = "completed" if result.get("success") else "failed"
            execution.execution_completed_at = datetime.now(timezone.utc)
            execution.execution_duration_seconds = int(
                (execution.execution_completed_at - execution.execution_started_at).total_seconds()
            )
            execution.execution_results = result
            
            await self.workflow_manager.update_execution(execution)
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.WORKFLOW_EXECUTED,
                {
                    "workflow_id": str(workflow_id),
                    "execution_id": execution_id,
                    "status": execution.execution_status,
                    "duration": execution.execution_duration_seconds
                }
            )
            
            self.logger.info("Workflow executed successfully", execution_id=execution_id)
            
            return WorkflowExecutionResponse(
                execution_id=execution_id,
                workflow_id=workflow_id,
                status=execution.execution_status,
                started_at=execution.execution_started_at,
                completed_at=execution.execution_completed_at,
                duration_seconds=execution.execution_duration_seconds,
                results=execution.execution_results
            )
            
        except Exception as e:
            self.logger.error("Failed to execute workflow", error=str(e), workflow_id=str(workflow_id))
            
            # Update execution with error
            if 'execution' in locals():
                execution.execution_status = "failed"
                execution.execution_completed_at = datetime.now(timezone.utc)
                execution.error_details = {"error_type": type(e).__name__, "error_message": str(e)}
                await self.workflow_manager.update_execution(execution)
            
            return WorkflowExecutionResponse(
                execution_id=execution_id if 'execution' in locals() else "unknown",
                workflow_id=workflow_id,
                status="failed",
                started_at=execution.execution_started_at if 'execution' in locals() else datetime.now(timezone.utc),
                error={"error_type": type(e).__name__, "error_message": str(e)}
            )
    
    async def manage_workflow_dependencies(
        self,
        workflow_id: UUID,
        dependencies: List[Dict[str, Any]]
    ) -> WorkflowResponse:
        """
        Manage workflow dependencies.
        
        Args:
            workflow_id: ID of the workflow
            dependencies: List of dependency configurations
            
        Returns:
            WorkflowResponse with dependency management result
        """
        try:
            self.logger.info("Managing workflow dependencies", workflow_id=str(workflow_id))
            
            # Validate workflow exists
            workflow_def = await self.workflow_manager.get_workflow(workflow_id)
            if not workflow_def:
                raise WorkflowNotFoundError(f"Workflow {workflow_id} not found")
            
            # Process dependencies
            results = []
            for dep_config in dependencies:
                dependency = WorkflowDependency(
                    id=uuid4(),
                    workflow_id=workflow_id,
                    depends_on_workflow_id=UUID(dep_config["depends_on_workflow_id"]),
                    dependency_type=dep_config["dependency_type"],
                    dependency_conditions=dep_config.get("dependency_conditions"),
                    dependency_data=dep_config.get("dependency_data", {}),
                    created_at=datetime.now(timezone.utc),
                    updated_at=datetime.now(timezone.utc)
                )
                
                result = await self.dependency_manager.create_dependency(dependency)
                results.append(result)
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.DEPENDENCIES_MANAGED,
                {"workflow_id": str(workflow_id), "dependency_count": len(dependencies)}
            )
            
            self.logger.info("Workflow dependencies managed successfully", workflow_id=str(workflow_id))
            
            return WorkflowResponse(
                success=True,
                message="Workflow dependencies managed successfully",
                data={"dependencies_created": len(results)}
            )
            
        except Exception as e:
            self.logger.error("Failed to manage workflow dependencies", error=str(e), workflow_id=str(workflow_id))
            return WorkflowResponse(
                success=False,
                message=f"Failed to manage dependencies: {str(e)}",
                error={"error_type": type(e).__name__, "error_message": str(e)}
            )
    
    async def monitor_workflow_execution(
        self,
        execution_id: str,
        include_metrics: bool = True
    ) -> WorkflowMonitoringResponse:
        """
        Monitor workflow execution and performance.
        
        Args:
            execution_id: ID of the execution to monitor
            include_metrics: Whether to include performance metrics
            
        Returns:
            WorkflowMonitoringResponse with monitoring data
        """
        try:
            self.logger.info("Monitoring workflow execution", execution_id=execution_id)
            
            # Get execution details
            execution = await self.workflow_manager.get_execution_by_id(execution_id)
            if not execution:
                raise WorkflowNotFoundError(f"Execution {execution_id} not found")
            
            # Get monitoring data
            monitoring_data = await self.monitoring_service.get_execution_monitoring(
                execution_id,
                include_metrics
            )
            
            # Get alerts and recommendations
            alerts = await self.monitoring_service.get_execution_alerts(execution_id)
            recommendations = await self.monitoring_service.get_execution_recommendations(execution_id)
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.WORKFLOW_MONITORED,
                {"execution_id": execution_id, "workflow_id": str(execution.workflow_id)}
            )
            
            self.logger.info("Workflow execution monitored successfully", execution_id=execution_id)
            
            return WorkflowMonitoringResponse(
                execution_id=execution_id,
                workflow_id=execution.workflow_id,
                monitoring_data=monitoring_data,
                alerts=alerts,
                recommendations=recommendations
            )
            
        except Exception as e:
            self.logger.error("Failed to monitor workflow execution", error=str(e), execution_id=execution_id)
            return WorkflowMonitoringResponse(
                execution_id=execution_id,
                workflow_id=UUID("00000000-0000-0000-0000-000000000000"),
                monitoring_data={"error": str(e)},
                alerts=[{"type": "error", "message": str(e)}],
                recommendations=[]
            )
    
    async def debug_workflow_issues(
        self,
        workflow_id: UUID,
        execution_id: Optional[str] = None
    ) -> WorkflowResponse:
        """
        Debug workflow issues and failures.
        
        Args:
            workflow_id: ID of the workflow to debug
            execution_id: Optional specific execution to debug
            
        Returns:
            WorkflowResponse with debugging information
        """
        try:
            self.logger.info("Debugging workflow issues", workflow_id=str(workflow_id), execution_id=execution_id)
            
            # Get workflow definition
            workflow_def = await self.workflow_manager.get_workflow(workflow_id)
            if not workflow_def:
                raise WorkflowNotFoundError(f"Workflow {workflow_id} not found")
            
            # Get debugging information
            debug_info = await self.monitoring_service.debug_workflow_issues(
                workflow_id,
                execution_id
            )
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.WORKFLOW_DEBUGGED,
                {"workflow_id": str(workflow_id), "execution_id": execution_id}
            )
            
            self.logger.info("Workflow issues debugged successfully", workflow_id=str(workflow_id))
            
            return WorkflowResponse(
                success=True,
                message="Workflow debugging completed",
                data=debug_info
            )
            
        except Exception as e:
            self.logger.error("Failed to debug workflow issues", error=str(e), workflow_id=str(workflow_id))
            return WorkflowResponse(
                success=False,
                message=f"Failed to debug workflow: {str(e)}",
                error={"error_type": type(e).__name__, "error_message": str(e)}
            )
    
    # Technical Tools Methods
    
    async def query_workflow_data(
        self,
        query_type: str,
        filters: Dict[str, Any] = None,
        limit: int = 100,
        offset: int = 0
    ) -> DatabaseQueryResult:
        """
        Query workflow data and execution history.
        
        Args:
            query_type: Type of query to execute
            filters: Query filters
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            DatabaseQueryResult with query results
        """
        try:
            self.logger.info("Querying workflow data", query_type=query_type)
            
            start_time = time.time()
            
            # Execute query based on type
            if query_type == "workflows":
                data = await self.workflow_manager.query_workflows(filters or {}, limit, offset)
            elif query_type == "executions":
                data = await self.workflow_manager.query_executions(filters or {}, limit, offset)
            elif query_type == "dependencies":
                data = await self.dependency_manager.query_dependencies(filters or {}, limit, offset)
            elif query_type == "schedules":
                data = await self.workflow_manager.query_schedules(filters or {}, limit, offset)
            else:
                raise ValidationError(f"Unknown query type: {query_type}")
            
            query_time = (time.time() - start_time) * 1000
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.DATA_QUERIED,
                {"query_type": query_type, "result_count": len(data)}
            )
            
            self.logger.info("Workflow data queried successfully", query_type=query_type, result_count=len(data))
            
            return DatabaseQueryResult(
                success=True,
                data=data,
                total_count=len(data),
                limit=limit,
                offset=offset,
                query_time_ms=query_time
            )
            
        except Exception as e:
            self.logger.error("Failed to query workflow data", error=str(e), query_type=query_type)
            return DatabaseQueryResult(
                success=False,
                data=[],
                total_count=0,
                limit=limit,
                offset=offset,
                query_time_ms=0
            )
    
    async def update_workflow_config(
        self,
        workflow_id: UUID,
        config_updates: Dict[str, Any],
        updated_by: UUID = None
    ) -> WorkflowResponse:
        """
        Update workflow configuration.
        
        Args:
            workflow_id: ID of the workflow to update
            config_updates: Configuration updates
            updated_by: User ID who made the update
            
        Returns:
            WorkflowResponse with update result
        """
        try:
            self.logger.info("Updating workflow configuration", workflow_id=str(workflow_id))
            
            # Get workflow definition
            workflow_def = await self.workflow_manager.get_workflow(workflow_id)
            if not workflow_def:
                raise WorkflowNotFoundError(f"Workflow {workflow_id} not found")
            
            # Update configuration
            workflow_def.workflow_config.update(config_updates)
            workflow_def.updated_at = datetime.now(timezone.utc)
            
            # Save updated workflow
            await self.workflow_manager.update_workflow(workflow_def)
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.WORKFLOW_UPDATED,
                {"workflow_id": str(workflow_id), "updated_by": str(updated_by or uuid4())}
            )
            
            self.logger.info("Workflow configuration updated successfully", workflow_id=str(workflow_id))
            
            return WorkflowResponse(
                success=True,
                message="Workflow configuration updated successfully",
                data={"workflow_id": str(workflow_id)}
            )
            
        except Exception as e:
            self.logger.error("Failed to update workflow configuration", error=str(e), workflow_id=str(workflow_id))
            return WorkflowResponse(
                success=False,
                message=f"Failed to update workflow: {str(e)}",
                error={"error_type": type(e).__name__, "error_message": str(e)}
            )
    
    async def sync_workflow_metrics(
        self,
        workflow_id: UUID,
        execution_id: str
    ) -> SyncResult:
        """
        Synchronize workflow performance metrics.
        
        Args:
            workflow_id: ID of the workflow
            execution_id: ID of the execution
            
        Returns:
            SyncResult with synchronization details
        """
        try:
            self.logger.info("Syncing workflow metrics", workflow_id=str(workflow_id), execution_id=execution_id)
            
            start_time = time.time()
            
            # Sync metrics to analytics database
            synced_count = await self.monitoring_service.sync_execution_metrics(
                workflow_id,
                execution_id
            )
            
            sync_duration = time.time() - start_time
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.METRICS_SYNCED,
                {"workflow_id": str(workflow_id), "execution_id": execution_id, "synced_count": synced_count}
            )
            
            self.logger.info("Workflow metrics synced successfully", synced_count=synced_count)
            
            return SyncResult(
                success=True,
                synced_count=synced_count,
                failed_count=0,
                sync_duration_seconds=sync_duration
            )
            
        except Exception as e:
            self.logger.error("Failed to sync workflow metrics", error=str(e), workflow_id=str(workflow_id))
            return SyncResult(
                success=False,
                synced_count=0,
                failed_count=1,
                errors=[str(e)],
                sync_duration_seconds=time.time() - start_time
            )
    
    async def process_workflow_analytics(
        self,
        analytics_type: str,
        time_period: str = "30d"
    ) -> WorkflowAnalyticsResponse:
        """
        Process workflow orchestration analytics.
        
        Args:
            analytics_type: Type of analytics to process
            time_period: Time period for analytics
            
        Returns:
            WorkflowAnalyticsResponse with analytics data
        """
        try:
            self.logger.info("Processing workflow analytics", analytics_type=analytics_type, time_period=time_period)
            
            # Process analytics based on type
            if analytics_type == "execution_performance":
                data = await self.monitoring_service.get_execution_performance_analytics(time_period)
            elif analytics_type == "dependency_analysis":
                data = await self.monitoring_service.get_dependency_analysis_analytics(time_period)
            elif analytics_type == "schedule_performance":
                data = await self.monitoring_service.get_schedule_performance_analytics(time_period)
            elif analytics_type == "error_analysis":
                data = await self.monitoring_service.get_error_analysis_analytics(time_period)
            else:
                raise ValidationError(f"Unknown analytics type: {analytics_type}")
            
            # Generate summary
            summary = await self.monitoring_service.generate_analytics_summary(data, analytics_type)
            
            # Track metrics
            await self.monitoring.track_metric(
                MetricType.ANALYTICS_PROCESSED,
                {"analytics_type": analytics_type, "time_period": time_period}
            )
            
            self.logger.info("Workflow analytics processed successfully", analytics_type=analytics_type)
            
            return WorkflowAnalyticsResponse(
                analytics_type=analytics_type,
                time_period=time_period,
                data=data,
                summary=summary
            )
            
        except Exception as e:
            self.logger.error("Failed to process workflow analytics", error=str(e), analytics_type=analytics_type)
            return WorkflowAnalyticsResponse(
                analytics_type=analytics_type,
                time_period=time_period,
                data={"error": str(e)},
                summary={"error": str(e)}
            )
