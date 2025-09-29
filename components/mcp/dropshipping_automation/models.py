"""
Dropshipping Automation Data Models
Defines Pydantic models for dropshipping automation operations.
"""

from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, validator


class WorkflowStatus(str, Enum):
    """Workflow execution status."""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ExecutionStatus(str, Enum):
    """Workflow execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


class PlatformType(str, Enum):
    """Platform integration types."""
    ECOMMERCE = "ecommerce"
    MARKETPLACE = "marketplace"
    PAYMENT = "payment"
    SHIPPING = "shipping"
    INVENTORY = "inventory"


class RuleType(str, Enum):
    """Process optimization rule types."""
    PRICING = "pricing"
    INVENTORY = "inventory"
    MONITORING = "monitoring"
    PERFORMANCE = "performance"
    COST_OPTIMIZATION = "cost_optimization"


class ExceptionSeverity(str, Enum):
    """Exception severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class WorkflowExecutionRequest(BaseModel):
    """Request model for workflow execution."""
    workflow_id: UUID = Field(..., description="ID of the workflow to execute")
    execution_data: Dict[str, Any] = Field(default_factory=dict, description="Data for workflow execution")
    priority: int = Field(default=0, description="Execution priority (higher = more priority)")
    scheduled_at: Optional[datetime] = Field(None, description="When to schedule execution")
    created_by: UUID = Field(..., description="User ID who initiated the execution")
    
    @validator('scheduled_at')
    def validate_scheduled_at(cls, v):
        if v and v < datetime.now(timezone.utc):
            raise ValueError('Scheduled time cannot be in the past')
        return v


class WorkflowExecutionResponse(BaseModel):
    """Response model for workflow execution."""
    execution_id: UUID = Field(default_factory=uuid4, description="Unique execution ID")
    workflow_id: UUID = Field(..., description="ID of the executed workflow")
    status: ExecutionStatus = Field(..., description="Current execution status")
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Execution start time")
    completed_at: Optional[datetime] = Field(None, description="Execution completion time")
    duration_seconds: Optional[float] = Field(None, description="Total execution duration")
    results: Optional[Dict[str, Any]] = Field(None, description="Execution results")
    error_details: Optional[Dict[str, Any]] = Field(None, description="Error details if failed")
    steps_completed: int = Field(default=0, description="Number of steps completed")
    total_steps: int = Field(default=0, description="Total number of steps")
    success_rate: float = Field(default=0.0, description="Success rate of execution")


class PlatformIntegrationRequest(BaseModel):
    """Request model for platform integration."""
    platform_name: str = Field(..., description="Name of the platform to integrate")
    platform_type: PlatformType = Field(..., description="Type of platform")
    integration_config: Dict[str, Any] = Field(..., description="Platform-specific configuration")
    credentials: Dict[str, Any] = Field(..., description="Platform credentials")
    sync_frequency_minutes: int = Field(default=60, description="Sync frequency in minutes")
    is_active: bool = Field(default=True, description="Whether integration is active")
    created_by: UUID = Field(..., description="User ID who created the integration")


class PlatformIntegrationResponse(BaseModel):
    """Response model for platform integration."""
    integration_id: UUID = Field(default_factory=uuid4, description="Unique integration ID")
    platform_name: str = Field(..., description="Name of the integrated platform")
    platform_type: PlatformType = Field(..., description="Type of platform")
    status: str = Field(..., description="Integration status")
    last_sync: Optional[datetime] = Field(None, description="Last successful sync time")
    sync_frequency_minutes: int = Field(..., description="Sync frequency in minutes")
    is_active: bool = Field(..., description="Whether integration is active")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation time")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update time")


class ProcessOptimizationRequest(BaseModel):
    """Request model for process optimization."""
    rule_name: str = Field(..., description="Name of the optimization rule")
    rule_type: RuleType = Field(..., description="Type of optimization rule")
    rule_conditions: Dict[str, Any] = Field(..., description="Conditions for rule activation")
    rule_actions: Dict[str, Any] = Field(..., description="Actions to take when conditions are met")
    priority: int = Field(default=0, description="Rule priority (higher = more priority)")
    is_active: bool = Field(default=True, description="Whether rule is active")
    created_by: UUID = Field(..., description="User ID who created the rule")


class ProcessOptimizationResponse(BaseModel):
    """Response model for process optimization."""
    rule_id: UUID = Field(default_factory=uuid4, description="Unique rule ID")
    rule_name: str = Field(..., description="Name of the optimization rule")
    rule_type: RuleType = Field(..., description="Type of optimization rule")
    is_active: bool = Field(..., description="Whether rule is active")
    priority: int = Field(..., description="Rule priority")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation time")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update time")
    optimization_applied: Optional[str] = Field(None, description="Type of optimization applied")
    performance_improvement: Optional[float] = Field(None, description="Performance improvement percentage")
    cost_savings: Optional[Decimal] = Field(None, description="Cost savings achieved")


class ExceptionHandlingRequest(BaseModel):
    """Request model for exception handling."""
    exception_type: str = Field(..., description="Type of exception")
    exception_conditions: Dict[str, Any] = Field(..., description="Conditions that trigger exception handling")
    handling_actions: Dict[str, Any] = Field(..., description="Actions to take when exception occurs")
    escalation_level: int = Field(default=1, description="Escalation level (1-5)")
    is_active: bool = Field(default=True, description="Whether exception handling is active")
    created_by: UUID = Field(..., description="User ID who created the exception handling rule")


class ExceptionHandlingResponse(BaseModel):
    """Response model for exception handling."""
    rule_id: UUID = Field(default_factory=uuid4, description="Unique rule ID")
    exception_type: str = Field(..., description="Type of exception")
    is_active: bool = Field(..., description="Whether exception handling is active")
    escalation_level: int = Field(..., description="Escalation level")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation time")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update time")
    resolution_time_seconds: Optional[int] = Field(None, description="Time taken to resolve exception")
    auto_resolved: Optional[bool] = Field(None, description="Whether exception was auto-resolved")


class PerformanceMonitoringRequest(BaseModel):
    """Request model for performance monitoring."""
    metric_name: str = Field(..., description="Name of the metric to monitor")
    metric_threshold: float = Field(..., description="Threshold value for the metric")
    alert_conditions: Dict[str, Any] = Field(..., description="Conditions for alerting")
    monitoring_frequency_minutes: int = Field(default=5, description="Monitoring frequency in minutes")
    is_active: bool = Field(default=True, description="Whether monitoring is active")
    created_by: UUID = Field(..., description="User ID who created the monitoring rule")


class PerformanceMonitoringResponse(BaseModel):
    """Response model for performance monitoring."""
    monitoring_id: UUID = Field(default_factory=uuid4, description="Unique monitoring ID")
    metric_name: str = Field(..., description="Name of the monitored metric")
    current_value: float = Field(..., description="Current metric value")
    threshold: float = Field(..., description="Metric threshold")
    status: str = Field(..., description="Monitoring status")
    is_active: bool = Field(..., description="Whether monitoring is active")
    last_checked: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last check time")
    alerts_triggered: int = Field(default=0, description="Number of alerts triggered")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation time")


class WorkflowDefinition(BaseModel):
    """Model for workflow definition."""
    id: UUID = Field(default_factory=uuid4, description="Unique workflow ID")
    name: str = Field(..., description="Workflow name")
    description: str = Field(..., description="Workflow description")
    workflow_type: str = Field(..., description="Type of workflow")
    steps: List[Dict[str, Any]] = Field(..., description="Workflow steps")
    triggers: List[str] = Field(default_factory=list, description="Workflow triggers")
    conditions: Dict[str, Any] = Field(default_factory=dict, description="Workflow conditions")
    is_active: bool = Field(default=True, description="Whether workflow is active")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation time")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update time")


class PlatformSyncRequest(BaseModel):
    """Request model for platform data synchronization."""
    platform_id: UUID = Field(..., description="ID of the platform to sync")
    sync_type: str = Field(..., description="Type of sync (full, incremental, delta)")
    data_types: List[str] = Field(..., description="Types of data to sync")
    force_refresh: bool = Field(default=False, description="Force refresh even if data is recent")
    created_by: UUID = Field(..., description="User ID who initiated the sync")


class PlatformSyncResponse(BaseModel):
    """Response model for platform data synchronization."""
    sync_id: UUID = Field(default_factory=uuid4, description="Unique sync ID")
    platform_id: UUID = Field(..., description="ID of the synced platform")
    sync_type: str = Field(..., description="Type of sync performed")
    status: str = Field(..., description="Sync status")
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Sync start time")
    completed_at: Optional[datetime] = Field(None, description="Sync completion time")
    duration_seconds: Optional[float] = Field(None, description="Total sync duration")
    records_processed: int = Field(default=0, description="Number of records processed")
    records_successful: int = Field(default=0, description="Number of successful records")
    records_failed: int = Field(default=0, description="Number of failed records")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="Sync errors")


class AutomationTask(BaseModel):
    """Model for automation tasks."""
    id: UUID = Field(default_factory=uuid4, description="Unique task ID")
    name: str = Field(..., description="Task name")
    task_type: str = Field(..., description="Type of task")
    config: Dict[str, Any] = Field(..., description="Task configuration")
    status: str = Field(default="pending", description="Task status")
    scheduled_at: Optional[datetime] = Field(None, description="Scheduled execution time")
    started_at: Optional[datetime] = Field(None, description="Actual start time")
    completed_at: Optional[datetime] = Field(None, description="Completion time")
    results: Optional[Dict[str, Any]] = Field(None, description="Task results")
    error_details: Optional[Dict[str, Any]] = Field(None, description="Error details if failed")
    retry_count: int = Field(default=0, description="Number of retries")
    max_retries: int = Field(default=3, description="Maximum number of retries")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation time")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update time")


class DatabaseQueryResult(BaseModel):
    """Model for database query results."""
    query: str = Field(..., description="Executed query")
    results: List[Dict[str, Any]] = Field(..., description="Query results")
    row_count: int = Field(..., description="Number of rows returned")
    execution_time: float = Field(..., description="Query execution time in seconds")
    columns: List[str] = Field(..., description="Column names")
    error: Optional[str] = Field(None, description="Error message if any")
    cache_hit: bool = Field(default=False, description="Whether result was from cache")
    index_used: Optional[str] = Field(None, description="Database index used")
    query_plan: Optional[Dict[str, Any]] = Field(None, description="Query execution plan")


class SyncResult(BaseModel):
    """Model for synchronization results."""
    source: str = Field(..., description="Source system")
    target: str = Field(..., description="Target system")
    sync_type: str = Field(..., description="Type of synchronization")
    status: str = Field(..., description="Sync status")
    start_time: datetime = Field(..., description="Sync start time")
    end_time: Optional[datetime] = Field(None, description="Sync end time")
    duration: Optional[float] = Field(None, description="Sync duration in seconds")
    total_records: int = Field(default=0, description="Total records processed")
    successful_records: int = Field(default=0, description="Successful records")
    failed_records: int = Field(default=0, description="Failed records")
    skipped_records: int = Field(default=0, description="Skipped records")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="Sync errors")
    warnings: List[Dict[str, Any]] = Field(default_factory=list, description="Sync warnings")
    validation_passed: bool = Field(default=True, description="Whether validation passed")
    validation_errors: List[str] = Field(default_factory=list, description="Validation errors")
