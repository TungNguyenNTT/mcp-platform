"""
Market Intelligence Data Models

Pydantic models for market intelligence operations including trend analysis,
competitor tracking, niche identification, and market sizing.
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict


class MarketTrend(BaseModel):
    """Market trend data model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    trend_name: str = Field(..., description="Name of the market trend")
    category: str = Field(..., description="Category of the trend")
    trend_type: str = Field(..., description="Type of trend (growing, stable, declining)")
    confidence_score: Optional[Decimal] = Field(None, ge=0, le=1, description="Confidence score (0-1)")
    start_date: date = Field(..., description="Start date of the trend")
    end_date: Optional[date] = Field(None, description="End date of the trend")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    trend_metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional trend metadata")


class Competitor(BaseModel):
    """Competitor data model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    name: str = Field(..., description="Competitor name")
    domain: Optional[str] = Field(None, description="Competitor domain")
    industry: Optional[str] = Field(None, description="Industry sector")
    market_share: Optional[Decimal] = Field(None, ge=0, le=100, description="Market share percentage")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    tracking_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Tracking configuration")


class MarketNiche(BaseModel):
    """Market niche data model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    niche_name: str = Field(..., description="Name of the market niche")
    category: str = Field(..., description="Category of the niche")
    market_size: Optional[Decimal] = Field(None, ge=0, description="Market size in USD")
    growth_rate: Optional[Decimal] = Field(None, description="Growth rate percentage")
    competition_level: Optional[str] = Field(None, description="Competition level (low, medium, high)")
    opportunity_score: Optional[Decimal] = Field(None, ge=0, le=1, description="Opportunity score (0-1)")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    niche_data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional niche data")


class MarketSentiment(BaseModel):
    """Market sentiment data model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    category: str = Field(..., description="Category for sentiment analysis")
    sentiment_score: Decimal = Field(..., ge=-1, le=1, description="Sentiment score (-1 to 1)")
    sentiment_label: str = Field(..., description="Sentiment label (positive, negative, neutral)")
    mention_count: int = Field(..., ge=0, description="Number of mentions")
    positive_mentions: int = Field(..., ge=0, description="Number of positive mentions")
    negative_mentions: int = Field(..., ge=0, description="Number of negative mentions")
    neutral_mentions: int = Field(..., ge=0, description="Number of neutral mentions")
    country: Optional[str] = Field(None, description="Country code")
    analysis_date: date = Field(..., description="Date of sentiment analysis")
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Request/Response Models

class TrendAnalysisRequest(BaseModel):
    """Request model for trend analysis."""
    
    category: Optional[str] = Field(None, description="Category to analyze trends for")
    time_period: str = Field("30d", description="Time period for analysis (7d, 30d, 90d, 1y)")
    include_forecast: bool = Field(False, description="Include trend forecasting")
    forecast_periods: int = Field(30, description="Number of periods to forecast")
    confidence_threshold: float = Field(0.7, ge=0, le=1, description="Minimum confidence threshold")


class TrendAnalysisResponse(BaseModel):
    """Response model for trend analysis."""
    
    trends: List[MarketTrend] = Field(..., description="Identified market trends")
    summary: Dict[str, Any] = Field(..., description="Analysis summary")
    forecast: Optional[Dict[str, Any]] = Field(None, description="Trend forecast if requested")
    confidence_scores: Dict[str, float] = Field(..., description="Confidence scores by trend")
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)


class CompetitorTrackingRequest(BaseModel):
    """Request model for competitor tracking."""
    
    competitor_ids: Optional[List[str]] = Field(None, description="Specific competitor IDs to track")
    industry: Optional[str] = Field(None, description="Industry to track competitors in")
    tracking_metrics: List[str] = Field(default=["price", "product_count", "market_share"], 
                                      description="Metrics to track")
    time_period: str = Field("7d", description="Time period for tracking")
    include_alerts: bool = Field(True, description="Include competitor alerts")


class CompetitorTrackingResponse(BaseModel):
    """Response model for competitor tracking."""
    
    competitors: List[Competitor] = Field(..., description="Tracked competitors")
    tracking_data: Dict[str, Any] = Field(..., description="Competitor tracking data")
    alerts: List[Dict[str, Any]] = Field(default_factory=list, description="Competitor alerts")
    performance_metrics: Dict[str, Any] = Field(..., description="Performance metrics")
    tracking_timestamp: datetime = Field(default_factory=datetime.utcnow)


class NicheIdentificationRequest(BaseModel):
    """Request model for niche identification."""
    
    category: Optional[str] = Field(None, description="Category to identify niches in")
    min_market_size: Optional[Decimal] = Field(None, ge=0, description="Minimum market size filter")
    max_competition: Optional[str] = Field(None, description="Maximum competition level")
    growth_threshold: Optional[Decimal] = Field(None, description="Minimum growth rate threshold")
    opportunity_score_threshold: float = Field(0.6, ge=0, le=1, description="Minimum opportunity score")


class NicheIdentificationResponse(BaseModel):
    """Response model for niche identification."""
    
    niches: List[MarketNiche] = Field(..., description="Identified market niches")
    opportunity_analysis: Dict[str, Any] = Field(..., description="Opportunity analysis")
    market_gaps: List[Dict[str, Any]] = Field(..., description="Identified market gaps")
    recommendations: List[Dict[str, Any]] = Field(..., description="Investment recommendations")
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)


class MarketSizingRequest(BaseModel):
    """Request model for market sizing."""
    
    category: str = Field(..., description="Category to size the market for")
    geographic_scope: str = Field("global", description="Geographic scope (global, regional, country)")
    time_horizon: str = Field("1y", description="Time horizon for sizing (1y, 3y, 5y)")
    include_forecast: bool = Field(True, description="Include market forecast")
    segmentation: Optional[Dict[str, Any]] = Field(None, description="Market segmentation criteria")


class MarketSizingResponse(BaseModel):
    """Response model for market sizing."""
    
    market_size: Decimal = Field(..., description="Total market size in USD")
    market_growth_rate: Decimal = Field(..., description="Market growth rate percentage")
    market_segments: Dict[str, Any] = Field(..., description="Market segment breakdown")
    forecast: Optional[Dict[str, Any]] = Field(None, description="Market forecast if requested")
    key_drivers: List[Dict[str, Any]] = Field(..., description="Key market drivers")
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)


class SentimentAnalysisRequest(BaseModel):
    """Request model for sentiment analysis."""
    
    category: str = Field(..., description="Category for sentiment analysis")
    time_period: str = Field("7d", description="Time period for analysis")
    data_sources: List[str] = Field(default=["social_media", "news", "reviews"], 
                                  description="Data sources to analyze")
    geographic_filter: Optional[str] = Field(None, description="Geographic filter")
    include_competitors: bool = Field(False, description="Include competitor sentiment")


class SentimentAnalysisResponse(BaseModel):
    """Response model for sentiment analysis."""
    
    sentiment_data: List[MarketSentiment] = Field(..., description="Sentiment analysis data")
    overall_sentiment: Dict[str, Any] = Field(..., description="Overall sentiment summary")
    trend_analysis: Dict[str, Any] = Field(..., description="Sentiment trend analysis")
    key_insights: List[Dict[str, Any]] = Field(..., description="Key sentiment insights")
    data_sources: Dict[str, int] = Field(..., description="Data source breakdown")
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)
