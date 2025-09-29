"""
Customer Intelligence Data Models
Defines Pydantic models for customer intelligence operations.
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict


class CustomerProfile(BaseModel):
    """Customer profile model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    customer_id: UUID
    persona_type: Optional[str] = None
    behavior_score: Optional[Decimal] = Field(None, ge=0, le=1)
    engagement_level: Optional[str] = None
    lifetime_value: Optional[Decimal] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    profile_data: Optional[Dict[str, Any]] = None


class Customer360View(BaseModel):
    """Complete customer 360 view model."""
    model_config = ConfigDict(from_attributes=True)
    
    customer_id: UUID
    basic_info: Dict[str, Any]
    profile: Optional[CustomerProfile] = None
    segments: List[str] = Field(default_factory=list)
    behavior_patterns: List[Dict[str, Any]] = Field(default_factory=list)
    sentiment_analysis: Optional[Dict[str, Any]] = None
    support_history: List[Dict[str, Any]] = Field(default_factory=list)
    purchase_history: List[Dict[str, Any]] = Field(default_factory=list)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    predictions: Optional[Dict[str, Any]] = None
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class SentimentAnalysis(BaseModel):
    """Customer sentiment analysis model."""
    model_config = ConfigDict(from_attributes=True)
    
    customer_id: UUID
    sentiment_score: Decimal = Field(ge=-1, le=1)
    sentiment_label: str
    confidence_score: Decimal = Field(ge=0, le=1)
    feedback_text: Optional[str] = None
    source: str
    language: Optional[str] = None
    analyzed_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None


class CustomerSegment(BaseModel):
    """Customer segment model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    segment_name: str
    description: Optional[str] = None
    criteria: Dict[str, Any]
    customer_count: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True


class BehaviorPrediction(BaseModel):
    """Customer behavior prediction model."""
    model_config = ConfigDict(from_attributes=True)
    
    customer_id: UUID
    prediction_type: str
    prediction_value: float
    confidence_score: Decimal = Field(ge=0, le=1)
    prediction_horizon: int  # days
    model_version: str
    features_used: List[str] = Field(default_factory=list)
    predicted_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None


class SupportTicket(BaseModel):
    """Customer support ticket model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    customer_id: UUID
    ticket_number: str
    subject: str
    description: Optional[str] = None
    priority: str = Field(default="medium")
    status: str = Field(default="open")
    assigned_to: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    tags: List[str] = Field(default_factory=list)


class CustomerQuery(BaseModel):
    """Customer data query model."""
    model_config = ConfigDict(from_attributes=True)
    
    query: str
    limit: int = Field(default=100, ge=1, le=10000)
    filters: Optional[Dict[str, Any]] = None
    sort_by: Optional[str] = None
    sort_order: str = Field(default="asc")
    include_analytics: bool = False


class CustomerUpdate(BaseModel):
    """Customer data update model."""
    model_config = ConfigDict(from_attributes=True)
    
    customer_id: UUID
    update_type: str
    data: Dict[str, Any]
    reason: Optional[str] = None
    updated_by: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class CustomerSync(BaseModel):
    """Customer data synchronization model."""
    model_config = ConfigDict(from_attributes=True)
    
    source: str
    target: str
    sync_type: str = Field(default="incremental")
    customer_ids: Optional[List[UUID]] = None
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    status: str = Field(default="pending")
    records_processed: int = 0
    records_successful: int = 0
    records_failed: int = 0
    errors: List[Dict[str, Any]] = Field(default_factory=list)


class CustomerAnalytics(BaseModel):
    """Customer analytics model."""
    model_config = ConfigDict(from_attributes=True)
    
    customer_id: UUID
    analytics_type: str
    metrics: Dict[str, Any]
    time_period: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None


class CustomerInsight(BaseModel):
    """Customer insight model."""
    model_config = ConfigDict(from_attributes=True)
    
    customer_id: UUID
    insight_type: str
    insight_text: str
    confidence_score: Decimal = Field(ge=0, le=1)
    actionable: bool = False
    priority: str = Field(default="medium")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None


class CustomerRecommendation(BaseModel):
    """Customer recommendation model."""
    model_config = ConfigDict(from_attributes=True)
    
    customer_id: UUID
    recommendation_type: str
    recommendation_text: str
    confidence_score: Decimal = Field(ge=0, le=1)
    expected_impact: str
    effort_required: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None


class CustomerAnomaly(BaseModel):
    """Customer anomaly detection model."""
    model_config = ConfigDict(from_attributes=True)
    
    customer_id: UUID
    anomaly_type: str
    anomaly_score: float = Field(ge=0, le=1)
    severity: str
    description: str
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    false_positive: bool = False
    action_taken: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
