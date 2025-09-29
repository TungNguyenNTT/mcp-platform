"""
Advanced Business Tools Data Models
Pydantic models for request/response validation and data structures.
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, validator


class CrossDomainInsightRequest(BaseModel):
    """Request model for cross-domain insight analysis."""
    domains: List[str] = Field(..., description="List of intelligence domains to analyze")
    analysis_type: str = Field("correlation", description="Type of analysis: correlation, trend, pattern, anomaly")
    time_period: str = Field("30d", description="Time period for analysis (7d, 30d, 90d, 1y)")
    confidence_threshold: float = Field(0.7, description="Minimum confidence threshold for insights")
    include_forecast: bool = Field(False, description="Include predictive forecasting")
    
    @validator('domains')
    def validate_domains(cls, v):
        if not v:
            raise ValueError("At least one domain must be specified")
        valid_domains = ['product_intelligence', 'market_intelligence', 'customer_intelligence', 
                        'platform_bi', 'operational_support', 'workflow_orchestration']
        for domain in v:
            if domain not in valid_domains:
                raise ValueError(f"Invalid domain: {domain}")
        return v
    
    @validator('analysis_type')
    def validate_analysis_type(cls, v):
        valid_types = ['correlation', 'trend', 'pattern', 'anomaly']
        if v not in valid_types:
            raise ValueError(f"Invalid analysis type: {v}")
        return v
    
    @validator('confidence_threshold')
    def validate_confidence_threshold(cls, v):
        if not 0 <= v <= 1:
            raise ValueError("Confidence threshold must be between 0 and 1")
        return v


class CrossDomainInsight(BaseModel):
    """Individual cross-domain insight."""
    id: UUID = Field(default_factory=uuid4)
    insight_type: str
    domain_combination: str
    insight_title: str
    insight_description: str
    confidence_score: float = Field(..., ge=0, le=1)
    impact_score: float = Field(..., ge=0, le=1)
    data_sources: List[str]
    insight_data: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CrossDomainInsightResponse(BaseModel):
    """Response model for cross-domain insight analysis."""
    insights: List[CrossDomainInsight]
    analysis_summary: Dict[str, Any]
    correlation_matrix: Dict[str, Dict[str, float]]
    trend_analysis: Dict[str, Any]
    forecast_data: Optional[Dict[str, Any]] = None
    recommendations: List[str]
    processing_time_ms: int
    data_quality_score: float


class PredictiveAnalyticsRequest(BaseModel):
    """Request model for predictive analytics."""
    target_variable: str = Field(..., description="Target variable to predict")
    prediction_horizon: str = Field("30d", description="Prediction horizon (7d, 30d, 90d, 1y)")
    model_type: str = Field("ensemble", description="ML model type: linear, tree, ensemble, neural_network")
    include_confidence_intervals: bool = Field(True, description="Include confidence intervals")
    feature_importance: bool = Field(True, description="Include feature importance analysis")
    
    @validator('model_type')
    def validate_model_type(cls, v):
        valid_types = ['linear', 'tree', 'ensemble', 'neural_network']
        if v not in valid_types:
            raise ValueError(f"Invalid model type: {v}")
        return v


class PredictionResult(BaseModel):
    """Individual prediction result."""
    date: date
    predicted_value: float
    confidence_interval_lower: Optional[float] = None
    confidence_interval_upper: Optional[float] = None
    actual_value: Optional[float] = None
    prediction_accuracy: Optional[float] = None


class FeatureImportance(BaseModel):
    """Feature importance for ML model."""
    feature_name: str
    importance_score: float
    rank: int


class PredictiveAnalyticsResponse(BaseModel):
    """Response model for predictive analytics."""
    model_id: UUID = Field(default_factory=uuid4)
    model_name: str
    model_type: str
    target_variable: str
    predictions: List[PredictionResult]
    model_performance: Dict[str, float]
    feature_importance: Optional[List[FeatureImportance]] = None
    confidence_intervals: Optional[Dict[str, List[float]]] = None
    model_accuracy: float
    training_samples: int
    validation_metrics: Dict[str, float]
    recommendations: List[str]
    processing_time_ms: int


class BusinessProcessAutomationRequest(BaseModel):
    """Request model for business process automation."""
    process_type: str = Field(..., description="Type of business process to automate")
    automation_level: str = Field("semi_automated", description="Automation level: manual, semi_automated, fully_automated")
    trigger_conditions: Dict[str, Any] = Field(..., description="Conditions that trigger the automation")
    workflow_steps: List[Dict[str, Any]] = Field(..., description="Steps in the automated workflow")
    include_monitoring: bool = Field(True, description="Include process monitoring and alerting")
    
    @validator('automation_level')
    def validate_automation_level(cls, v):
        valid_levels = ['manual', 'semi_automated', 'fully_automated']
        if v not in valid_levels:
            raise ValueError(f"Invalid automation level: {v}")
        return v


class WorkflowStep(BaseModel):
    """Individual workflow step."""
    step_id: str
    step_name: str
    step_type: str
    parameters: Dict[str, Any]
    dependencies: List[str] = []
    timeout_seconds: Optional[int] = None
    retry_count: int = 0


class BusinessProcessAutomationResponse(BaseModel):
    """Response model for business process automation."""
    workflow_id: UUID = Field(default_factory=uuid4)
    workflow_name: str
    process_type: str
    automation_level: str
    workflow_steps: List[WorkflowStep]
    trigger_conditions: Dict[str, Any]
    monitoring_config: Optional[Dict[str, Any]] = None
    estimated_efficiency_gain: float
    estimated_cost_savings: Decimal
    deployment_status: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    recommendations: List[str]


class AdvancedReportRequest(BaseModel):
    """Request model for advanced reports."""
    report_type: str = Field(..., description="Type of advanced report")
    data_sources: List[str] = Field(..., description="Data sources to include")
    visualization_types: List[str] = Field(["charts", "tables", "metrics"], description="Types of visualizations")
    include_ai_insights: bool = Field(True, description="Include AI-generated insights")
    format: str = Field("interactive", description="Report format: interactive, pdf, excel, json")
    
    @validator('visualization_types')
    def validate_visualization_types(cls, v):
        valid_types = ['charts', 'tables', 'metrics', 'dashboards', 'maps']
        for viz_type in v:
            if viz_type not in valid_types:
                raise ValueError(f"Invalid visualization type: {viz_type}")
        return v
    
    @validator('format')
    def validate_format(cls, v):
        valid_formats = ['interactive', 'pdf', 'excel', 'json', 'csv']
        if v not in valid_formats:
            raise ValueError(f"Invalid format: {v}")
        return v


class ReportVisualization(BaseModel):
    """Report visualization component."""
    visualization_id: str
    visualization_type: str
    title: str
    data: Dict[str, Any]
    configuration: Dict[str, Any]
    position: Dict[str, int]


class AIInsight(BaseModel):
    """AI-generated insight for reports."""
    insight_id: str
    insight_type: str
    title: str
    description: str
    confidence_score: float
    supporting_data: Dict[str, Any]
    recommendations: List[str]


class AdvancedReportResponse(BaseModel):
    """Response model for advanced reports."""
    report_id: UUID = Field(default_factory=uuid4)
    report_name: str
    report_type: str
    data_sources: List[str]
    visualizations: List[ReportVisualization]
    ai_insights: Optional[List[AIInsight]] = None
    summary_metrics: Dict[str, Any]
    report_url: Optional[str] = None
    file_path: Optional[str] = None
    file_size_bytes: Optional[int] = None
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "completed"
    recommendations: List[str]


class DataIntegrationRequest(BaseModel):
    """Request model for data integration."""
    source_systems: List[str] = Field(..., description="List of source systems to integrate")
    target_systems: List[str] = Field(..., description="List of target systems")
    integration_type: str = Field("real_time", description="Integration type: real_time, batch, hybrid")
    data_transformation: Dict[str, Any] = Field(..., description="Data transformation rules")
    quality_checks: List[str] = Field(["completeness", "accuracy", "consistency"], description="Data quality checks")
    include_monitoring: bool = Field(True, description="Include integration monitoring")
    
    @validator('integration_type')
    def validate_integration_type(cls, v):
        valid_types = ['real_time', 'batch', 'hybrid']
        if v not in valid_types:
            raise ValueError(f"Invalid integration type: {v}")
        return v
    
    @validator('quality_checks')
    def validate_quality_checks(cls, v):
        valid_checks = ['completeness', 'accuracy', 'consistency', 'timeliness', 'validity']
        for check in v:
            if check not in valid_checks:
                raise ValueError(f"Invalid quality check: {check}")
        return v


class DataQualityResult(BaseModel):
    """Data quality check result."""
    check_type: str
    passed: bool
    score: float
    details: Dict[str, Any]
    recommendations: List[str]


class DataIntegrationResponse(BaseModel):
    """Response model for data integration."""
    integration_id: UUID = Field(default_factory=uuid4)
    integration_name: str
    source_systems: List[str]
    target_systems: List[str]
    integration_type: str
    status: str
    records_processed: int
    records_successful: int
    records_failed: int
    data_quality_results: List[DataQualityResult]
    processing_time_seconds: float
    throughput_records_per_second: float
    error_details: Optional[List[Dict[str, Any]]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    recommendations: List[str]


class DatabaseQueryResult(BaseModel):
    """Result of a database query."""
    query: str
    results: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: float
    columns: List[str]
    error: Optional[str] = None
    cache_hit: bool = False
    index_used: Optional[str] = None


class ModelUpdateResult(BaseModel):
    """Result of model update operation."""
    model_id: str
    model_name: str
    model_version: str
    training_accuracy: float
    validation_accuracy: float
    feature_importance: Dict[str, float]
    training_samples: int
    training_duration_seconds: float
    deployment_status: str
    performance_metrics: Dict[str, float]
    recommendations: List[str]


class WorkflowSyncResult(BaseModel):
    """Result of workflow data synchronization."""
    workflow_id: str
    sync_type: str
    target_systems: List[str]
    status: str
    records_synced: int
    sync_duration_seconds: float
    error_count: int
    success_count: int
    validation_results: Dict[str, Any]
    recommendations: List[str]


class AnalyticsProcessingResult(BaseModel):
    """Result of advanced analytics processing."""
    processing_id: UUID = Field(default_factory=uuid4)
    analytics_type: str
    input_data_size: int
    processing_time_ms: float
    results: Dict[str, Any]
    insights: List[str]
    recommendations: List[str]
    data_quality_score: float
    confidence_score: float
    error_details: Optional[List[str]] = None


class HealthStatus(BaseModel):
    """System health status."""
    service: str
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    components: Dict[str, str]
    dependencies: Dict[str, str]
    uptime_seconds: int
    version: str
    last_check: datetime = Field(default_factory=datetime.utcnow)


class MetricsSummary(BaseModel):
    """Metrics summary for monitoring."""
    time_period_minutes: int
    total_requests: int
    successful_requests: int
    failed_requests: int
    average_response_time_ms: float
    p95_response_time_ms: float
    p99_response_time_ms: float
    error_rate_percent: float
    throughput_requests_per_second: float
    business_metrics: Dict[str, Any]
    system_metrics: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class PerformanceRecommendation(BaseModel):
    """Performance optimization recommendation."""
    category: str
    priority: str
    title: str
    description: str
    current_value: str
    recommended_value: str
    expected_impact: str
    effort_level: str
    implementation_steps: List[str]


class SystemStatus(BaseModel):
    """Complete system status."""
    system_overview: Dict[str, Any]
    components: Dict[str, Any]
    performance: Dict[str, Any]
    configuration: Dict[str, Any]
    alerts: List[Dict[str, Any]]
    recommendations: List[PerformanceRecommendation]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
