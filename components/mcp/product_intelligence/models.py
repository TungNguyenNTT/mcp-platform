"""
Product Intelligence Data Models and Schemas
Defines data structures for product intelligence operations.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, ConfigDict


class ProductDetails(BaseModel):
    """Complete product information with market context."""
    
    id: UUID
    sku: str
    name: str
    description: Optional[str] = None
    price: Decimal
    category_id: Optional[UUID] = None
    category_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    attributes: Dict[str, Any] = Field(default_factory=dict)
    
    # Market context
    market_position: Optional[str] = None
    competitive_advantage: Optional[str] = None
    market_share: Optional[float] = None
    
    # Performance metrics
    views: Optional[int] = None
    clicks: Optional[int] = None
    purchases: Optional[int] = None
    revenue: Optional[Decimal] = None
    conversion_rate: Optional[float] = None
    
    # AI insights
    ai_insights: Dict[str, Any] = Field(default_factory=dict)
    recommendations: List[str] = Field(default_factory=list)
    
    model_config = ConfigDict(
        json_encoders={
            Decimal: str,
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class ProductPerformance(BaseModel):
    """Product performance metrics and analysis."""
    
    product_id: UUID
    time_period: str
    start_date: datetime
    end_date: datetime
    
    # Sales metrics
    total_sales: int
    total_revenue: Decimal
    average_order_value: Decimal
    sales_growth_rate: float
    
    # Traffic metrics
    total_views: int
    unique_visitors: int
    page_views_per_session: float
    bounce_rate: float
    
    # Conversion metrics
    conversion_rate: float
    click_through_rate: float
    add_to_cart_rate: float
    checkout_completion_rate: float
    
    # Customer metrics
    customer_acquisition_cost: Decimal
    customer_lifetime_value: Decimal
    repeat_purchase_rate: float
    
    # Market metrics
    market_rank: Optional[int] = None
    competitor_count: Optional[int] = None
    price_position: Optional[str] = None
    
    # Trends
    trends: Dict[str, Any] = Field(default_factory=dict)
    seasonality: Dict[str, float] = Field(default_factory=dict)
    
    model_config = ConfigDict(
        json_encoders={
            Decimal: str,
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class ProductOpportunity(BaseModel):
    """Product opportunity analysis and recommendations."""
    
    product_id: Optional[UUID] = None
    product_name: str
    category: str
    opportunity_score: float = Field(ge=0.0, le=1.0)
    confidence_level: float = Field(ge=0.0, le=1.0)
    
    # Market analysis
    market_size: Optional[Decimal] = None
    market_growth_rate: Optional[float] = None
    competition_level: Optional[str] = None
    market_saturation: Optional[float] = None
    
    # Financial projections
    estimated_revenue: Optional[Decimal] = None
    estimated_profit_margin: Optional[float] = None
    payback_period: Optional[int] = None  # in days
    roi: Optional[float] = None
    
    # Risk assessment
    risk_level: str = Field(..., pattern="^(low|medium|high)$")
    risk_factors: List[str] = Field(default_factory=list)
    mitigation_strategies: List[str] = Field(default_factory=list)
    
    # Recommendations
    recommended_actions: List[str] = Field(default_factory=list)
    priority_level: str = Field(..., pattern="^(low|medium|high|critical)$")
    timeline: Optional[str] = None
    
    # Additional data
    market_trends: Dict[str, Any] = Field(default_factory=dict)
    competitive_analysis: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            Decimal: str,
            UUID: str
        }


class ProductComparison(BaseModel):
    """Product comparison analysis."""
    
    products: List[ProductDetails]
    comparison_metrics: List[str]
    comparison_date: datetime
    
    # Comparison results
    feature_matrix: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    performance_ranking: Dict[str, int] = Field(default_factory=dict)
    price_analysis: Dict[str, Any] = Field(default_factory=dict)
    value_assessment: Dict[str, float] = Field(default_factory=dict)
    
    # Recommendations
    best_overall: Optional[str] = None
    best_value: Optional[str] = None
    best_performance: Optional[str] = None
    recommendations: Dict[str, List[str]] = Field(default_factory=dict)
    
    model_config = ConfigDict(
        json_encoders={
            Decimal: str,
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class ProductPrediction(BaseModel):
    """Product success prediction using ML analysis."""
    
    product_id: Optional[UUID] = None
    product_data: Dict[str, Any]
    prediction_date: datetime
    
    # Prediction results
    success_probability: float = Field(ge=0.0, le=1.0)
    confidence_interval: tuple[float, float] = Field(..., min_items=2, max_items=2)
    prediction_horizon: int = Field(..., description="Prediction horizon in days")
    
    # Key success factors
    top_success_factors: List[Dict[str, Any]] = Field(default_factory=list)
    risk_factors: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Performance predictions
    predicted_sales: Optional[int] = None
    predicted_revenue: Optional[Decimal] = None
    predicted_conversion_rate: Optional[float] = None
    
    # Optimization recommendations
    optimization_opportunities: List[Dict[str, Any]] = Field(default_factory=list)
    recommended_improvements: List[str] = Field(default_factory=list)
    
    # Model information
    model_version: str
    model_accuracy: float
    last_trained: datetime
    
    model_config = ConfigDict(
        json_encoders={
            Decimal: str,
            UUID: str,
            datetime: lambda v: v.isoformat()
        }
    )


class ProductQuery(BaseModel):
    """Database query parameters for product data."""
    
    query: str
    limit: Optional[int] = 100
    offset: Optional[int] = 0
    order_by: Optional[str] = None
    filters: Dict[str, Any] = Field(default_factory=dict)
    
    @field_validator('limit')
    @classmethod
    def validate_limit(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Limit must be positive')
        if v is not None and v > 10000:
            raise ValueError('Limit cannot exceed 10000')
        return v


class ProductUpdate(BaseModel):
    """Product metrics update request."""
    
    product_id: UUID
    metrics: Dict[str, Any]
    timestamp: Optional[datetime] = None
    source: Optional[str] = None
    
    @field_validator('timestamp', mode='before')
    @classmethod
    def set_timestamp(cls, v):
        return v or datetime.utcnow()


class ProductSync(BaseModel):
    """Product data synchronization request."""
    
    source: str
    target: str
    product_ids: Optional[List[UUID]] = None
    sync_type: str = Field(..., pattern="^(full|incremental|delta)$")
    force_sync: bool = False
    
    # Sync configuration
    batch_size: int = Field(default=100, ge=1, le=1000)
    parallel_workers: int = Field(default=4, ge=1, le=16)
    retry_attempts: int = Field(default=3, ge=0, le=10)
    
    # Validation
    validate_data: bool = True
    validate_schema: bool = True
    checksum_validation: bool = True


class DatabaseQueryResult(BaseModel):
    """Result of a database query execution."""
    
    query: str
    execution_time: float
    row_count: int
    data: List[Dict[str, Any]]
    columns: List[str]
    error: Optional[str] = None
    
    # Performance metrics
    cache_hit: bool = False
    index_used: Optional[str] = None
    query_plan: Optional[Dict[str, Any]] = None


class SyncResult(BaseModel):
    """Result of a data synchronization operation."""
    
    source: str
    target: str
    sync_type: str
    start_time: datetime
    end_time: datetime
    duration: float
    
    # Statistics
    total_records: int
    successful_records: int
    failed_records: int
    skipped_records: int
    
    # Error information
    errors: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Validation results
    validation_passed: bool
    validation_errors: List[str] = Field(default_factory=list)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
