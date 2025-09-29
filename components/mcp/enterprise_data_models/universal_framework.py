"""
Universal Framework Models for Enterprise Data Models

Cross-cutting concerns and universal framework models.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from decimal import Decimal
import uuid

from .base import BaseEntity, ValidationMixin
from .enums import RelationshipType, AuditAction, ModelType, ModelStatus


class UniversalEntityRelationship(BaseEntity):
    """Universal entity relationship model for cross-entity relationship management"""
    
    # Relationship Information
    source_entity_type: str = Field(..., max_length=100, description="Source entity type")
    source_entity_id: uuid.UUID = Field(..., description="Source entity ID")
    target_entity_type: str = Field(..., max_length=100, description="Target entity type")
    target_entity_id: uuid.UUID = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Relationship type")
    
    # Relationship Metadata
    relationship_strength: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Relationship strength")
    relationship_confidence: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Relationship confidence")
    relationship_metadata: Dict[str, Any] = Field(default_factory=dict, description="Relationship metadata")
    
    # Temporal Information
    relationship_start_date: Optional[datetime] = Field(None, description="Relationship start date")
    relationship_end_date: Optional[datetime] = Field(None, description="Relationship end date")
    is_active: bool = Field(default=True, description="Is relationship active")
    
    # AI Intelligence
    ai_relationship_analysis: Dict[str, Any] = Field(default_factory=dict, description="AI relationship analysis")
    ai_relationship_insights: List[str] = Field(default_factory=list, description="AI relationship insights")
    ai_relationship_predictions: Dict[str, Any] = Field(default_factory=dict, description="AI relationship predictions")
    
    # Business Intelligence
    business_impact_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Business impact score")
    strategic_value: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Strategic value")
    operational_importance: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Operational importance")
    
    @field_validator('source_entity_type', 'target_entity_type')
    @classmethod
    def validate_entity_type(cls, v):
        valid_types = ['Product', 'User', 'Store', 'Collection', 'CollectionItem', 'TrackingProduct', 
                      'MarketAnalysis', 'ProductVariant', 'MarketTrend', 'CustomerBehavior', 
                      'SystemMonitoring', 'AIDiscovery']
        if v not in valid_types:
            raise ValueError(f'Invalid entity type: {v}')
        return v
    
    @field_validator('relationship_end_date')
    @classmethod
    def validate_relationship_dates(cls, v, info):
        if v is not None and 'relationship_start_date' in info.data and info.data['relationship_start_date'] is not None:
            if v <= info.data['relationship_start_date']:
                raise ValueError('relationship_end_date must be after relationship_start_date')
        return v


class UniversalAuditTrail(BaseEntity):
    """Universal audit trail model for comprehensive audit logging"""
    
    # Audit Information
    entity_type: str = Field(..., max_length=100, description="Entity type")
    entity_id: uuid.UUID = Field(..., description="Entity ID")
    action: AuditAction = Field(..., description="Audit action")
    action_timestamp: datetime = Field(default_factory=datetime.utcnow, description="Action timestamp")
    
    # User Information
    user_id: Optional[uuid.UUID] = Field(None, description="User ID who performed the action")
    user_email: Optional[str] = Field(None, max_length=200, description="User email")
    session_id: Optional[str] = Field(None, max_length=200, description="Session ID")
    ip_address: Optional[str] = Field(None, max_length=45, description="IP address")
    user_agent: Optional[str] = Field(None, max_length=500, description="User agent")
    
    # Change Information
    field_name: Optional[str] = Field(None, max_length=200, description="Field name that changed")
    old_value: Optional[Any] = Field(None, description="Old value")
    new_value: Optional[Any] = Field(None, description="New value")
    change_summary: Optional[str] = Field(None, max_length=1000, description="Change summary")
    
    # Context Information
    request_id: Optional[str] = Field(None, max_length=200, description="Request ID")
    correlation_id: Optional[str] = Field(None, max_length=200, description="Correlation ID")
    business_context: Dict[str, Any] = Field(default_factory=dict, description="Business context")
    technical_context: Dict[str, Any] = Field(default_factory=dict, description="Technical context")
    
    # Compliance Information
    compliance_category: Optional[str] = Field(None, max_length=100, description="Compliance category")
    data_classification: Optional[str] = Field(None, max_length=100, description="Data classification")
    retention_period_days: Optional[int] = Field(None, ge=0, description="Retention period in days")
    legal_hold: bool = Field(default=False, description="Legal hold status")
    
    # AI Intelligence
    ai_anomaly_detection: Dict[str, Any] = Field(default_factory=dict, description="AI anomaly detection")
    ai_risk_assessment: Dict[str, Any] = Field(default_factory=dict, description="AI risk assessment")
    ai_compliance_analysis: Dict[str, Any] = Field(default_factory=dict, description="AI compliance analysis")
    
    # Security Information
    security_level: str = Field(default="standard", max_length=50, description="Security level")
    encryption_status: str = Field(default="encrypted", max_length=50, description="Encryption status")
    access_control_level: str = Field(default="standard", max_length=50, description="Access control level")
    
    @field_validator('entity_type')
    @classmethod
    def validate_entity_type(cls, v):
        valid_types = ['Product', 'User', 'Store', 'Collection', 'CollectionItem', 'TrackingProduct', 
                      'MarketAnalysis', 'ProductVariant', 'MarketTrend', 'CustomerBehavior', 
                      'SystemMonitoring', 'AIDiscovery', 'UniversalEntityRelationship', 
                      'UniversalConfiguration', 'AIModelManagement', 'AIFeatureStore']
        if v not in valid_types:
            raise ValueError(f'Invalid entity type: {v}')
        return v


class UniversalConfiguration(BaseEntity):
    """Universal configuration model for configuration management"""
    
    # Configuration Information
    config_key: str = Field(..., max_length=200, description="Configuration key")
    config_value: Any = Field(..., description="Configuration value")
    config_type: str = Field(..., max_length=50, description="Configuration type")
    config_category: str = Field(..., max_length=100, description="Configuration category")
    
    # Scope Information
    scope_type: str = Field(..., max_length=50, description="Scope type")
    scope_identifier: Optional[str] = Field(None, max_length=200, description="Scope identifier")
    environment: str = Field(default="production", max_length=50, description="Environment")
    region: Optional[str] = Field(None, max_length=100, description="Region")
    
    # Configuration Metadata
    description: Optional[str] = Field(None, max_length=1000, description="Configuration description")
    default_value: Optional[Any] = Field(None, description="Default value")
    allowed_values: Optional[List[Any]] = Field(None, description="Allowed values")
    validation_rules: Dict[str, Any] = Field(default_factory=dict, description="Validation rules")
    
    # Version Control
    version: str = Field(default="1.0.0", max_length=50, description="Configuration version")
    previous_version: Optional[str] = Field(None, max_length=50, description="Previous version")
    change_reason: Optional[str] = Field(None, max_length=500, description="Change reason")
    
    # Lifecycle Management
    is_active: bool = Field(default=True, description="Is configuration active")
    effective_date: Optional[datetime] = Field(None, description="Effective date")
    expiration_date: Optional[datetime] = Field(None, description="Expiration date")
    
    # Dependencies
    depends_on: List[str] = Field(default_factory=list, description="Dependencies")
    impacts: List[str] = Field(default_factory=list, description="Impacts")
    related_configs: List[str] = Field(default_factory=list, description="Related configurations")
    
    # AI Intelligence
    ai_optimization_suggestions: List[str] = Field(default_factory=list, description="AI optimization suggestions")
    ai_performance_impact: Dict[str, Any] = Field(default_factory=dict, description="AI performance impact")
    ai_risk_assessment: Dict[str, Any] = Field(default_factory=dict, description="AI risk assessment")
    
    @field_validator('config_type')
    @classmethod
    def validate_config_type(cls, v):
        valid_types = ['string', 'integer', 'float', 'boolean', 'json', 'array', 'object']
        if v not in valid_types:
            raise ValueError(f'Invalid config type: {v}')
        return v
    
    @field_validator('scope_type')
    @classmethod
    def validate_scope_type(cls, v):
        valid_scopes = ['global', 'tenant', 'user', 'organization', 'project', 'service', 'component']
        if v not in valid_scopes:
            raise ValueError(f'Invalid scope type: {v}')
        return v


class AIModelManagement(BaseEntity):
    """AI model management model for ML model lifecycle management"""
    
    # Model Information
    model_name: str = Field(..., max_length=200, description="Model name")
    model_version: str = Field(..., max_length=50, description="Model version")
    model_type: ModelType = Field(..., description="Model type")
    model_status: ModelStatus = Field(..., description="Model status")
    
    # Model Metadata
    description: Optional[str] = Field(None, max_length=1000, description="Model description")
    tags: List[str] = Field(default_factory=list, description="Model tags")
    model_framework: str = Field(..., max_length=100, description="Model framework")
    model_architecture: Dict[str, Any] = Field(default_factory=dict, description="Model architecture")
    
    # Training Information
    training_dataset_id: Optional[str] = Field(None, max_length=200, description="Training dataset ID")
    training_start_date: Optional[datetime] = Field(None, description="Training start date")
    training_end_date: Optional[datetime] = Field(None, description="Training end date")
    training_duration_hours: Optional[Decimal] = Field(None, ge=0, description="Training duration in hours")
    
    # Performance Metrics
    accuracy_score: Optional[Decimal] = Field(None, ge=0, le=1, description="Accuracy score")
    precision_score: Optional[Decimal] = Field(None, ge=0, le=1, description="Precision score")
    recall_score: Optional[Decimal] = Field(None, ge=0, le=1, description="Recall score")
    f1_score: Optional[Decimal] = Field(None, ge=0, le=1, description="F1 score")
    auc_score: Optional[Decimal] = Field(None, ge=0, le=1, description="AUC score")
    
    # Model Performance
    inference_latency_ms: Optional[Decimal] = Field(None, ge=0, description="Inference latency in milliseconds")
    throughput_per_second: Optional[Decimal] = Field(None, ge=0, description="Throughput per second")
    memory_usage_mb: Optional[Decimal] = Field(None, ge=0, description="Memory usage in MB")
    cpu_usage_percentage: Optional[Decimal] = Field(None, ge=0, le=100, description="CPU usage percentage")
    
    # Deployment Information
    deployment_environment: str = Field(default="staging", max_length=50, description="Deployment environment")
    deployment_date: Optional[datetime] = Field(None, description="Deployment date")
    deployment_region: Optional[str] = Field(None, max_length=100, description="Deployment region")
    deployment_config: Dict[str, Any] = Field(default_factory=dict, description="Deployment configuration")
    
    # Model Artifacts
    model_file_path: Optional[str] = Field(None, max_length=500, description="Model file path")
    model_file_size_mb: Optional[Decimal] = Field(None, ge=0, description="Model file size in MB")
    model_hash: Optional[str] = Field(None, max_length=64, description="Model hash")
    dependencies: List[str] = Field(default_factory=list, description="Model dependencies")
    
    # Monitoring and Observability
    monitoring_enabled: bool = Field(default=True, description="Monitoring enabled")
    alert_thresholds: Dict[str, Any] = Field(default_factory=dict, description="Alert thresholds")
    performance_metrics: Dict[str, Any] = Field(default_factory=dict, description="Performance metrics")
    error_rates: Dict[str, Any] = Field(default_factory=dict, description="Error rates")
    
    # Business Impact
    business_value_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Business value score")
    cost_savings_estimate: Decimal = Field(default=Decimal('0.00'), ge=0, description="Cost savings estimate")
    revenue_impact_estimate: Decimal = Field(default=Decimal('0.00'), ge=0, description="Revenue impact estimate")
    user_satisfaction_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="User satisfaction score")
    
    # AI Intelligence
    ai_model_insights: Dict[str, Any] = Field(default_factory=dict, description="AI model insights")
    ai_optimization_recommendations: List[str] = Field(default_factory=list, description="AI optimization recommendations")
    ai_performance_predictions: Dict[str, Any] = Field(default_factory=dict, description="AI performance predictions")
    ai_risk_assessment: Dict[str, Any] = Field(default_factory=dict, description="AI risk assessment")
    
    @field_validator('model_version')
    @classmethod
    def validate_model_version(cls, v):
        import re
        version_pattern = r'^\d+\.\d+\.\d+$'
        if not re.match(version_pattern, v):
            raise ValueError('Model version must be in format X.Y.Z')
        return v


class AIFeatureStore(BaseEntity):
    """AI feature store model for feature management and engineering"""
    
    # Feature Information
    feature_name: str = Field(..., max_length=200, description="Feature name")
    feature_type: str = Field(..., max_length=50, description="Feature type")
    feature_category: str = Field(..., max_length=100, description="Feature category")
    feature_description: Optional[str] = Field(None, max_length=1000, description="Feature description")
    
    # Feature Metadata
    feature_version: str = Field(default="1.0.0", max_length=50, description="Feature version")
    feature_tags: List[str] = Field(default_factory=list, description="Feature tags")
    feature_owner: Optional[str] = Field(None, max_length=200, description="Feature owner")
    feature_team: Optional[str] = Field(None, max_length=200, description="Feature team")
    
    # Data Source Information
    data_source: str = Field(..., max_length=200, description="Data source")
    data_source_type: str = Field(..., max_length=50, description="Data source type")
    data_freshness_hours: Optional[int] = Field(None, ge=0, description="Data freshness in hours")
    data_quality_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Data quality score")
    
    # Feature Engineering
    feature_engineering_pipeline: Dict[str, Any] = Field(default_factory=dict, description="Feature engineering pipeline")
    feature_transformations: List[Dict[str, Any]] = Field(default_factory=list, description="Feature transformations")
    feature_validation_rules: Dict[str, Any] = Field(default_factory=dict, description="Feature validation rules")
    feature_dependencies: List[str] = Field(default_factory=list, description="Feature dependencies")
    
    # Feature Storage
    storage_location: str = Field(..., max_length=500, description="Storage location")
    storage_format: str = Field(default="parquet", max_length=50, description="Storage format")
    storage_size_mb: Optional[Decimal] = Field(None, ge=0, description="Storage size in MB")
    compression_ratio: Optional[Decimal] = Field(None, ge=0, description="Compression ratio")
    
    # Feature Access
    access_level: str = Field(default="public", max_length=50, description="Access level")
    access_control: Dict[str, Any] = Field(default_factory=dict, description="Access control")
    usage_permissions: List[str] = Field(default_factory=list, description="Usage permissions")
    data_classification: str = Field(default="internal", max_length=50, description="Data classification")
    
    # Feature Usage
    usage_count: int = Field(default=0, ge=0, description="Usage count")
    last_used_date: Optional[datetime] = Field(None, description="Last used date")
    usage_analytics: Dict[str, Any] = Field(default_factory=dict, description="Usage analytics")
    performance_metrics: Dict[str, Any] = Field(default_factory=dict, description="Performance metrics")
    
    # Feature Lineage
    upstream_features: List[str] = Field(default_factory=list, description="Upstream features")
    downstream_features: List[str] = Field(default_factory=list, description="Downstream features")
    feature_lineage_graph: Dict[str, Any] = Field(default_factory=dict, description="Feature lineage graph")
    impact_analysis: Dict[str, Any] = Field(default_factory=dict, description="Impact analysis")
    
    # Feature Monitoring
    monitoring_enabled: bool = Field(default=True, description="Monitoring enabled")
    drift_detection: bool = Field(default=True, description="Drift detection enabled")
    anomaly_detection: bool = Field(default=True, description="Anomaly detection enabled")
    alert_thresholds: Dict[str, Any] = Field(default_factory=dict, description="Alert thresholds")
    
    # AI Intelligence
    ai_feature_insights: Dict[str, Any] = Field(default_factory=dict, description="AI feature insights")
    ai_optimization_suggestions: List[str] = Field(default_factory=list, description="AI optimization suggestions")
    ai_feature_recommendations: List[str] = Field(default_factory=list, description="AI feature recommendations")
    ai_quality_assessment: Dict[str, Any] = Field(default_factory=dict, description="AI quality assessment")
    
    @field_validator('feature_type')
    @classmethod
    def validate_feature_type(cls, v):
        valid_types = ['numerical', 'categorical', 'text', 'image', 'audio', 'video', 'time_series', 'embedding']
        if v not in valid_types:
            raise ValueError(f'Invalid feature type: {v}')
        return v
    
    @field_validator('data_source_type')
    @classmethod
    def validate_data_source_type(cls, v):
        valid_types = ['database', 'api', 'file', 'stream', 'cache', 'external', 'synthetic']
        if v not in valid_types:
            raise ValueError(f'Invalid data source type: {v}')
        return v
