"""
DS Product Research Models
Data models for DS Product Research MCP server.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class ProductResearchRequest(BaseModel):
    """Request model for product research operations."""
    product_id: str = Field(..., description="Product ID to research")
    research_type: str = Field("comprehensive", description="Type of research to perform")
    analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration")
    time_period: str = Field("30d", description="Time period for analysis")


class ProductDiscoveryRequest(BaseModel):
    """Request model for product discovery operations."""
    query: str = Field(..., description="Search query for product discovery")
    filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Discovery filters")
    pagination: Optional[Dict[str, int]] = Field(default_factory=dict, description="Pagination settings")
    discovery_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Discovery configuration")


class TrendDiscoveryRequest(BaseModel):
    """Request model for trend discovery operations."""
    category: Optional[str] = Field(None, description="Category to analyze trends for")
    time_period: str = Field("30d", description="Time period for trend analysis")
    trend_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Trend analysis configuration")
    include_forecast: bool = Field(False, description="Include trend forecasting")


class TrackingRequest(BaseModel):
    """Request model for tracking operations."""
    tracking_id: str = Field(..., description="Tracking ID")
    tracking_type: str = Field("product", description="Type of tracking")
    tracking_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Tracking configuration")
    analysis_depth: str = Field("standard", description="Depth of analysis")


class InternalAPIRequest(BaseModel):
    """Request model for internal API operations."""
    operation: str = Field(..., description="Internal operation to perform")
    data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Operation data")
    config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Operation configuration")


class MarketAnalysisRequest(BaseModel):
    """Request model for market analysis operations."""
    market_id: str = Field(..., description="Market ID to analyze")
    analysis_type: str = Field("comprehensive", description="Type of market analysis")
    analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration")
    time_period: str = Field("30d", description="Time period for analysis")


class ProductAnalysisRequest(BaseModel):
    """Request model for product analysis operations."""
    product_id: str = Field(..., description="Product ID to analyze")
    analysis_type: str = Field("comprehensive", description="Type of product analysis")
    analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration")
    include_competitors: bool = Field(True, description="Include competitor analysis")


class TrendAnalysisRequest(BaseModel):
    """Request model for trend analysis operations."""
    trend_id: str = Field(..., description="Trend ID to analyze")
    analysis_type: str = Field("comprehensive", description="Type of trend analysis")
    analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration")
    include_forecast: bool = Field(False, description="Include trend forecasting")


class TrackingAnalysisRequest(BaseModel):
    """Request model for tracking analysis operations."""
    tracking_id: str = Field(..., description="Tracking ID to analyze")
    analysis_type: str = Field("comprehensive", description="Type of tracking analysis")
    analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration")
    include_insights: bool = Field(True, description="Include AI insights")


class MarketData(BaseModel):
    """Market data model."""
    id: str = Field(..., description="Market ID")
    name: str = Field(..., description="Market name")
    category: str = Field(..., description="Market category")
    region: str = Field(..., description="Market region")
    size: str = Field(..., description="Market size")
    growth_rate: float = Field(..., description="Market growth rate")
    competition_level: str = Field(..., description="Competition level")
    profit_potential: float = Field(..., description="Profit potential")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class ProductData(BaseModel):
    """Product data model."""
    id: str = Field(..., description="Product ID")
    title: str = Field(..., description="Product title")
    description: str = Field(..., description="Product description")
    category: str = Field(..., description="Product category")
    price: float = Field(..., description="Product price")
    currency: str = Field(default="USD", description="Currency")
    supplier: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Supplier information")
    market_analysis: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Market analysis")
    performance_metrics: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Performance metrics")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class TrendData(BaseModel):
    """Trend data model."""
    id: str = Field(..., description="Trend ID")
    name: str = Field(..., description="Trend name")
    category: str = Field(..., description="Trend category")
    trend_type: str = Field(..., description="Type of trend")
    confidence_score: float = Field(..., description="Confidence score")
    start_date: datetime = Field(..., description="Trend start date")
    end_date: Optional[datetime] = Field(None, description="Trend end date")
    trend_metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Trend metadata")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class TrackingData(BaseModel):
    """Tracking data model."""
    id: str = Field(..., description="Tracking ID")
    tracking_type: str = Field(..., description="Type of tracking")
    target_id: str = Field(..., description="Target ID being tracked")
    tracking_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Tracking configuration")
    status: str = Field(default="active", description="Tracking status")
    last_updated: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class AnalysisResult(BaseModel):
    """Analysis result model."""
    id: str = Field(..., description="Analysis ID")
    analysis_type: str = Field(..., description="Type of analysis")
    target_id: str = Field(..., description="Target ID analyzed")
    results: Dict[str, Any] = Field(..., description="Analysis results")
    confidence_score: float = Field(..., description="Confidence score")
    insights: List[str] = Field(default_factory=list, description="Key insights")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class CompetitorData(BaseModel):
    """Competitor data model."""
    id: str = Field(..., description="Competitor ID")
    name: str = Field(..., description="Competitor name")
    price: float = Field(..., description="Competitor price")
    rating: float = Field(..., description="Competitor rating")
    market_share: float = Field(..., description="Market share")
    strengths: List[str] = Field(default_factory=list, description="Competitor strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Competitor weaknesses")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class SupplierData(BaseModel):
    """Supplier data model."""
    id: str = Field(..., description="Supplier ID")
    name: str = Field(..., description="Supplier name")
    rating: float = Field(..., description="Supplier rating")
    location: str = Field(..., description="Supplier location")
    response_time: str = Field(..., description="Response time")
    minimum_order: int = Field(..., description="Minimum order quantity")
    payment_terms: str = Field(..., description="Payment terms")
    quality_metrics: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Quality metrics")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class SocialMediaData(BaseModel):
    """Social media data model."""
    id: str = Field(..., description="Social media data ID")
    platform: str = Field(..., description="Social media platform")
    mentions: int = Field(..., description="Number of mentions")
    sentiment_score: float = Field(..., description="Sentiment score")
    engagement_rate: float = Field(..., description="Engagement rate")
    reach: int = Field(..., description="Total reach")
    influencers: List[str] = Field(default_factory=list, description="Influencer list")
    trending_topics: List[str] = Field(default_factory=list, description="Trending topics")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class SampleData(BaseModel):
    """Sample data model."""
    id: str = Field(..., description="Sample ID")
    product_id: str = Field(..., description="Product ID")
    sample_type: str = Field(..., description="Type of sample")
    sample_data: Dict[str, Any] = Field(..., description="Sample data")
    test_parameters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Test parameters")
    status: str = Field(default="active", description="Sample status")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class APIResponse(BaseModel):
    """Generic API response model."""
    success: bool = Field(..., description="Success status")
    data: Optional[Any] = Field(None, description="Response data")
    message: Optional[str] = Field(None, description="Response message")
    error: Optional[str] = Field(None, description="Error message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Response metadata")


class PaginationInfo(BaseModel):
    """Pagination information model."""
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Page size")
    total_count: int = Field(..., description="Total count")
    total_pages: int = Field(..., description="Total pages")
    has_next: bool = Field(..., description="Has next page")
    has_previous: bool = Field(..., description="Has previous page")


class FilterInfo(BaseModel):
    """Filter information model."""
    filters: Dict[str, Any] = Field(default_factory=dict, description="Applied filters")
    search_query: Optional[str] = Field(None, description="Search query")
    sort_by: Optional[str] = Field(None, description="Sort field")
    sort_order: str = Field(default="asc", description="Sort order")


class HealthStatus(BaseModel):
    """Health status model."""
    status: str = Field(..., description="Health status")
    components: Dict[str, Dict[str, Any]] = Field(..., description="Component health")
    response_time_ms: float = Field(..., description="Response time in milliseconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Health check timestamp")


class PerformanceMetrics(BaseModel):
    """Performance metrics model."""
    response_time_p50: float = Field(..., description="50th percentile response time")
    response_time_p95: float = Field(..., description="95th percentile response time")
    response_time_p99: float = Field(..., description="99th percentile response time")
    error_rate: float = Field(..., description="Error rate")
    throughput: float = Field(..., description="Throughput")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Metrics timestamp")
    duration_minutes: int = Field(..., description="Metrics duration in minutes")
    endpoint_metrics: Optional[Dict[str, Dict[str, Any]]] = Field(default_factory=dict, description="Endpoint-specific metrics")
