"""
Market Intelligence MCP Components

This package contains the business logic components for the Market Intelligence MCP server,
including trend analysis, competitor tracking, niche identification, and market sizing.
"""

from .core import MarketIntelligenceService
from .models import (
    MarketTrend,
    Competitor,
    MarketNiche,
    MarketSentiment,
    TrendAnalysisRequest,
    TrendAnalysisResponse,
    CompetitorTrackingRequest,
    CompetitorTrackingResponse,
    NicheIdentificationRequest,
    NicheIdentificationResponse,
    MarketSizingRequest,
    MarketSizingResponse,
    SentimentAnalysisRequest,
    SentimentAnalysisResponse,
)

__all__ = [
    "MarketIntelligenceService",
    "MarketTrend",
    "Competitor",
    "MarketNiche",
    "MarketSentiment",
    "TrendAnalysisRequest",
    "TrendAnalysisResponse",
    "CompetitorTrackingRequest",
    "CompetitorTrackingResponse",
    "NicheIdentificationRequest",
    "NicheIdentificationResponse",
    "MarketSizingRequest",
    "MarketSizingResponse",
    "SentimentAnalysisRequest",
    "SentimentAnalysisResponse",
]
