"""
Platform BI Data Models

This module defines the data models and schemas for the Platform BI MCP server,
including Pydantic models for validation and serialization.
"""

from datetime import datetime, date, timezone
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator, ConfigDict


class SalesTransaction(BaseModel):
    """Sales transaction model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    customer_id: UUID
    product_id: UUID
    amount: Decimal = Field(..., gt=0, description="Transaction amount must be positive")
    quantity: int = Field(..., gt=0, description="Quantity must be positive")
    transaction_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = Field(..., pattern="^(pending|completed|cancelled|refunded)$")
    payment_method: Optional[str] = None
    currency: str = Field(default="USD", max_length=3)
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RevenueMetrics(BaseModel):
    """Revenue metrics model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    date: date
    total_revenue: Decimal = Field(..., ge=0)
    gross_profit: Decimal = Field(..., ge=0)
    net_profit: Decimal = Field(..., ge=0)
    currency: str = Field(default="USD", max_length=3)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    @field_validator('net_profit')
    @classmethod
    def validate_net_profit(cls, v, info):
        if info.data and 'gross_profit' in info.data and v > info.data['gross_profit']:
            raise ValueError('Net profit cannot exceed gross profit')
        return v


class CustomerAnalytics(BaseModel):
    """Customer analytics model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    customer_id: UUID
    total_orders: int = Field(default=0, ge=0)
    total_spent: Decimal = Field(default=0, ge=0)
    average_order_value: Decimal = Field(default=0, ge=0)
    last_order_date: Optional[datetime] = None
    customer_lifetime_value: Decimal = Field(default=0, ge=0)
    customer_segment: Optional[str] = None
    acquisition_channel: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    @field_validator('average_order_value')
    @classmethod
    def calculate_average_order_value(cls, v, info):
        if info.data and 'total_orders' in info.data and 'total_spent' in info.data:
            if info.data['total_orders'] > 0:
                return info.data['total_spent'] / info.data['total_orders']
        return v


class BusinessPerformance(BaseModel):
    """Business performance metrics model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    date: date
    metric_name: str = Field(..., min_length=1, max_length=100)
    metric_value: Decimal = Field(..., description="Metric value")
    metric_unit: Optional[str] = Field(None, max_length=20)
    category: Optional[str] = Field(None, max_length=50)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ROIAnalysis(BaseModel):
    """ROI analysis model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    campaign_id: Optional[UUID] = None
    campaign_name: Optional[str] = None
    investment_amount: Decimal = Field(..., ge=0)
    return_amount: Decimal = Field(..., ge=0)
    roi_percentage: Optional[Decimal] = None
    period_start: date
    period_end: date
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    @field_validator('roi_percentage', mode='before')
    @classmethod
    def calculate_roi_percentage(cls, v, info):
        if info.data and 'investment_amount' in info.data and 'return_amount' in info.data:
            investment = info.data['investment_amount']
            if investment > 0:
                return ((info.data['return_amount'] - investment) / investment) * 100
        return v
    
    @field_validator('period_end')
    @classmethod
    def validate_period_end(cls, v, info):
        if info.data and 'period_start' in info.data and v < info.data['period_start']:
            raise ValueError('Period end must be after period start')
        return v


class MarketAnalysis(BaseModel):
    """Market analysis model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    analysis_date: date
    market_segment: str = Field(..., min_length=1, max_length=100)
    market_size: Optional[Decimal] = Field(None, ge=0)
    market_share: Optional[Decimal] = Field(None, ge=0, le=1)
    growth_rate: Optional[Decimal] = None
    competition_level: Optional[str] = None
    analysis_data: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class BusinessReport(BaseModel):
    """Business report model."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    report_name: str = Field(..., min_length=1, max_length=255)
    report_type: str = Field(..., min_length=1, max_length=50)
    report_data: Dict[str, Any] = Field(..., description="Report data as JSON")
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    generated_by: Optional[str] = None
    report_period_start: Optional[date] = None
    report_period_end: Optional[date] = None
    status: str = Field(default="active", pattern="^(active|archived|deleted)$")


# Request/Response Models
class SalesDashboardRequest(BaseModel):
    """Request model for sales dashboard."""
    start_date: date
    end_date: date
    customer_id: Optional[UUID] = None
    product_id: Optional[UUID] = None
    currency: str = Field(default="USD", max_length=3)


class SalesDashboardResponse(BaseModel):
    """Response model for sales dashboard."""
    total_revenue: Decimal
    total_transactions: int
    average_transaction_value: Decimal
    unique_customers: int
    unique_products: int
    revenue_trend: List[Dict[str, Any]]
    top_products: List[Dict[str, Any]]
    customer_segments: List[Dict[str, Any]]


class RevenueAnalysisRequest(BaseModel):
    """Request model for revenue analysis."""
    start_date: date
    end_date: date
    analysis_type: str = Field(..., pattern="^(daily|weekly|monthly|quarterly|yearly)$")
    include_forecast: bool = Field(default=False)
    forecast_periods: int = Field(default=30, ge=1, le=365)


class RevenueAnalysisResponse(BaseModel):
    """Response model for revenue analysis."""
    current_revenue: Decimal
    previous_period_revenue: Decimal
    growth_rate: Decimal
    trend_direction: str
    forecast_data: Optional[List[Dict[str, Any]]] = None
    key_insights: List[str]
    recommendations: List[str]


class CustomerAnalyticsRequest(BaseModel):
    """Request model for customer analytics."""
    customer_id: Optional[UUID] = None
    segment: Optional[str] = None
    analysis_type: str = Field(..., pattern="^(individual|segment|cohort|lifetime)$")
    include_predictions: bool = Field(default=False)


class CustomerAnalyticsResponse(BaseModel):
    """Response model for customer analytics."""
    customer_count: int
    total_lifetime_value: Decimal
    average_lifetime_value: Decimal
    churn_rate: Decimal
    retention_rate: Decimal
    segment_breakdown: List[Dict[str, Any]]
    predictions: Optional[Dict[str, Any]] = None
    insights: List[str]


class ROIAnalysisRequest(BaseModel):
    """Request model for ROI analysis."""
    campaign_id: Optional[UUID] = None
    start_date: date
    end_date: date
    include_comparison: bool = Field(default=False)


class ROIAnalysisResponse(BaseModel):
    """Response model for ROI analysis."""
    total_investment: Decimal
    total_return: Decimal
    roi_percentage: Decimal
    payback_period: Optional[int] = None
    campaign_performance: List[Dict[str, Any]]
    comparison_data: Optional[Dict[str, Any]] = None
    recommendations: List[str]


class BusinessReportRequest(BaseModel):
    """Request model for business report generation."""
    report_type: str = Field(..., min_length=1, max_length=50)
    start_date: date
    end_date: date
    include_charts: bool = Field(default=True)
    format: str = Field(default="json", pattern="^(json|pdf|csv)$")


class BusinessReportResponse(BaseModel):
    """Response model for business report generation."""
    report_id: UUID
    report_name: str
    report_url: Optional[str] = None
    generated_at: datetime
    status: str
    summary: Dict[str, Any]
    charts: Optional[List[Dict[str, Any]]] = None


# Analytics Event Models
class SalesAnalyticsEvent(BaseModel):
    """Sales analytics event model for ClickHouse."""
    event_date: date
    event_time: datetime
    customer_id: str
    product_id: str
    event_type: str
    revenue: Decimal
    quantity: int
    country: str
    device_type: str
    campaign_id: Optional[str] = None
    session_id: Optional[str] = None
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    referrer: Optional[str] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None


class RevenueTrendsData(BaseModel):
    """Revenue trends data model for ClickHouse."""
    date: date
    total_revenue: Decimal
    daily_orders: int
    average_order_value: Decimal
    conversion_rate: float
    customer_acquisition_cost: Decimal
    customer_lifetime_value: Decimal
    gross_margin: Decimal
    net_margin: Decimal
    refund_rate: float
    chargeback_rate: float


class CustomerBehaviorData(BaseModel):
    """Customer behavior data model for ClickHouse."""
    customer_id: str
    analysis_date: date
    session_count: int
    page_views: int
    time_on_site: int
    bounce_rate: float
    conversion_rate: float
    cart_abandonment_rate: float
    return_visitor_rate: float
    device_preference: str
    browser_preference: str
    os_preference: str
    country: str
    city: str
    timezone: str
