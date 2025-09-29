"""
Workflow Orchestration Data Models and Schemas
Defines data structures for workflow orchestration operations.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, ConfigDict


class WorkflowDefinition(BaseModel):
    """Complete workflow definition with configuration and metadata."""
    
    id: UUID
    workflow_name: str
    workflow_type: str
    workflow_description: Optional[str] = None
    workflow_config: Dict[str, Any] = Field(default_factory=dict)
    temporal_workflow_id: Optional[str] = None
    kestra_flow_id: Optional[str] = None
    workflow_status: str = "draft"
    is_active: bool = True
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    workflow_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Workflow metadata
    version: str = "1.0.0"
    tags: List[str] = Field(default_factory=list)
    priority: int = 0
    timeout_seconds: Optional[int] = None
    retry_policy: Dict[str, Any] = Field(default_factory=dict)
    
    # Performance metrics
    execution_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    avg_duration_seconds: Optional[float] = None
    last_execution: Optional[datetime] = None
    
    model_config = ConfigDict(
        json_encoders={
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class WorkflowExecution(BaseModel):
    """Workflow execution record with results and metadata."""
    
    id: UUID
    workflow_id: UUID
    execution_id: str
    execution_status: str = "pending"
    execution_started_at: datetime
    execution_completed_at: Optional[datetime] = None
    execution_duration_seconds: Optional[int] = None
    execution_results: Optional[Dict[str, Any]] = None
    error_details: Optional[Dict[str, Any]] = None
    created_by: UUID
    execution_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Execution metadata
    priority: int = 0
    retry_count: int = 0
    max_retries: int = 3
    timeout_seconds: Optional[int] = None
    
    # Performance metrics
    steps_completed: int = 0
    total_steps: int = 0
    success_rate: float = 0.0
    error_count: int = 0
    warning_count: int = 0
    
    # Resource usage
    resource_usage: Dict[str, Any] = Field(default_factory=dict)
    
    model_config = ConfigDict(
        json_encoders={
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class WorkflowDependency(BaseModel):
    """Workflow dependency relationship definition."""
    
    id: UUID
    workflow_id: UUID
    depends_on_workflow_id: UUID
    dependency_type: str
    dependency_conditions: Optional[Dict[str, Any]] = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
    dependency_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Dependency metadata
    priority: int = 0
    timeout_seconds: Optional[int] = None
    retry_policy: Dict[str, Any] = Field(default_factory=dict)
    
    # Performance tracking
    resolution_time_seconds: Optional[float] = None
    success_rate: float = 0.0
    last_resolved: Optional[datetime] = None
    
    model_config = ConfigDict(
        json_encoders={
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class WorkflowSchedule(BaseModel):
    """Workflow scheduling configuration."""
    
    id: UUID
    workflow_id: UUID
    schedule_name: str
    schedule_cron: str
    schedule_timezone: str = "UTC"
    schedule_config: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True
    next_execution: Optional[datetime] = None
    last_execution: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    schedule_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Schedule metadata
    priority: int = 0
    max_concurrent_executions: int = 1
    timeout_seconds: Optional[int] = None
    
    # Performance tracking
    execution_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    avg_duration_seconds: Optional[float] = None
    
    model_config = ConfigDict(
        json_encoders={
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class WorkflowMonitoring(BaseModel):
    """Workflow monitoring and debugging data."""
    
    id: UUID
    execution_id: UUID
    monitoring_type: str
    monitoring_data: Dict[str, Any]
    monitoring_timestamp: datetime
    monitoring_metadata: Optional[Dict[str, Any]] = None
    
    # Monitoring metadata
    severity: str = "info"
    source: str = "workflow_engine"
    correlation_id: Optional[str] = None
    
    model_config = ConfigDict(
        json_encoders={
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class WorkflowTemplate(BaseModel):
    """Workflow template for reusable workflow definitions."""
    
    id: UUID
    template_name: str
    template_type: str
    template_description: Optional[str] = None
    template_config: Dict[str, Any] = Field(default_factory=dict)
    is_public: bool = False
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    template_data: Dict[str, Any] = Field(default_factory=dict)
    
    # Template metadata
    version: str = "1.0.0"
    tags: List[str] = Field(default_factory=list)
    category: Optional[str] = None
    usage_count: int = 0
    
    model_config = ConfigDict(
        json_encoders={
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class WorkflowVariable(BaseModel):
    """Workflow variable definition and value."""
    
    id: UUID
    workflow_id: UUID
    variable_name: str
    variable_type: str
    variable_value: Optional[Any] = None
    is_encrypted: bool = False
    created_at: datetime
    updated_at: datetime
    
    # Variable metadata
    description: Optional[str] = None
    is_required: bool = False
    default_value: Optional[Any] = None
    validation_rules: Dict[str, Any] = Field(default_factory=dict)
    
    model_config = ConfigDict(
        json_encoders={
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class WorkflowNotification(BaseModel):
    """Workflow notification configuration and status."""
    
    id: UUID
    workflow_id: UUID
    execution_id: UUID
    notification_type: str
    notification_config: Dict[str, Any]
    notification_status: str = "pending"
    sent_at: Optional[datetime] = None
    created_at: datetime
    
    # Notification metadata
    recipient: str
    subject: Optional[str] = None
    message: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    
    model_config = ConfigDict(
        json_encoders={
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


# Request/Response Models

class WorkflowCreateRequest(BaseModel):
    """Request model for creating a new workflow."""
    
    workflow_name: str
    workflow_type: str
    workflow_description: Optional[str] = None
    workflow_config: Dict[str, Any] = Field(default_factory=dict)
    temporal_workflow_id: Optional[str] = None
    kestra_flow_id: Optional[str] = None
    workflow_data: Dict[str, Any] = Field(default_factory=dict)
    created_by: UUID


class WorkflowExecuteRequest(BaseModel):
    """Request model for executing a workflow."""
    
    workflow_id: UUID
    execution_data: Dict[str, Any] = Field(default_factory=dict)
    priority: int = 0
    timeout_seconds: Optional[int] = None
    retry_policy: Dict[str, Any] = Field(default_factory=dict)
    created_by: UUID


class WorkflowDependencyRequest(BaseModel):
    """Request model for managing workflow dependencies."""
    
    workflow_id: UUID
    depends_on_workflow_id: UUID
    dependency_type: str
    dependency_conditions: Optional[Dict[str, Any]] = None
    dependency_data: Dict[str, Any] = Field(default_factory=dict)


class WorkflowScheduleRequest(BaseModel):
    """Request model for scheduling a workflow."""
    
    workflow_id: UUID
    schedule_name: str
    schedule_cron: str
    schedule_timezone: str = "UTC"
    schedule_config: Dict[str, Any] = Field(default_factory=dict)
    schedule_data: Dict[str, Any] = Field(default_factory=dict)


class WorkflowQueryRequest(BaseModel):
    """Request model for querying workflow data."""
    
    query_type: str
    filters: Dict[str, Any] = Field(default_factory=dict)
    limit: int = 100
    offset: int = 0
    order_by: Optional[str] = None
    order_direction: str = "desc"


class WorkflowUpdateRequest(BaseModel):
    """Request model for updating workflow configuration."""
    
    workflow_id: UUID
    config_updates: Dict[str, Any]
    updated_by: UUID


# Response Models

class WorkflowResponse(BaseModel):
    """Response model for workflow operations."""
    
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    request_id: Optional[str] = None


class WorkflowExecutionResponse(BaseModel):
    """Response model for workflow execution operations."""
    
    execution_id: str
    workflow_id: UUID
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    results: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None


class WorkflowAnalyticsResponse(BaseModel):
    """Response model for workflow analytics."""
    
    analytics_type: str
    time_period: str
    data: Dict[str, Any]
    summary: Dict[str, Any]
    generated_at: datetime = Field(default_factory=datetime.now)


class WorkflowMonitoringResponse(BaseModel):
    """Response model for workflow monitoring."""
    
    execution_id: str
    workflow_id: UUID
    monitoring_data: Dict[str, Any]
    alerts: List[Dict[str, Any]] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.now)


# Database Query Results

class DatabaseQueryResult(BaseModel):
    """Generic database query result."""
    
    success: bool
    data: List[Dict[str, Any]]
    total_count: int
    limit: int
    offset: int
    query_time_ms: float


class SyncResult(BaseModel):
    """Result of data synchronization operation."""
    
    success: bool
    synced_count: int
    failed_count: int
    errors: List[str] = Field(default_factory=list)
    sync_duration_seconds: float
    timestamp: datetime = Field(default_factory=datetime.now)
