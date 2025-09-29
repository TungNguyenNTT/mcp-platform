"""
Market Intelligence Core Service

Main business logic service that orchestrates all market intelligence operations
including trend analysis, competitor tracking, niche identification, and market sizing.
"""

import asyncio
import logging
from datetime import datetime, date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    TrendAnalysisRequest, TrendAnalysisResponse,
    CompetitorTrackingRequest, CompetitorTrackingResponse,
    NicheIdentificationRequest, NicheIdentificationResponse,
    MarketSizingRequest, MarketSizingResponse,
    SentimentAnalysisRequest, SentimentAnalysisResponse,
    MarketTrend, Competitor, MarketNiche, MarketSentiment
)
from .database import (
    DatabaseManager, DatabaseConfig,
    MarketTrendDataAccess, CompetitorDataAccess, MarketNicheDataAccess, AnalyticsDataAccess
)
from .trend_analysis import TrendAnalysisService
from .competitor_tracking import CompetitorTrackingService
from .niche_identification import NicheIdentificationService
from .market_sizing import MarketSizingService
from .sentiment_analysis import SentimentAnalysisService

logger = structlog.get_logger(__name__)


class MarketIntelligenceService:
    """Core service for market intelligence operations."""
    
    def __init__(
        self,
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[Any] = None,
        monitoring_service: Optional[Any] = None
    ):
        """Initialize the Market Intelligence service."""
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.monitoring_service = monitoring_service
        self.logger = logger.bind(component="market_intelligence")
        
        # Initialize database access layers
        self.trend_data_access = MarketTrendDataAccess(db_manager) if db_manager else None
        self.competitor_data_access = CompetitorDataAccess(db_manager) if db_manager else None
        self.niche_data_access = MarketNicheDataAccess(db_manager) if db_manager else None
        self.analytics_data_access = AnalyticsDataAccess(db_manager) if db_manager else None
        
        # Initialize business logic services
        self.trend_service = TrendAnalysisService(self.trend_data_access, self.analytics_data_access)
        self.competitor_service = CompetitorTrackingService(self.competitor_data_access, self.analytics_data_access)
        self.niche_service = NicheIdentificationService(self.niche_data_access, self.analytics_data_access)
        self.sizing_service = MarketSizingService(self.analytics_data_access)
        self.sentiment_service = SentimentAnalysisService(self.analytics_data_access)
        
        # Initialize cache
        self.cache = {}
        
        self.logger.info("Market Intelligence service initialized")
    
    # Trend Analysis Methods
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def analyze_market_trends(self, request: TrendAnalysisRequest) -> TrendAnalysisResponse:
        """Analyze market trends with comprehensive insights."""
        try:
            self.logger.info("Analyzing market trends", category=request.category)
            
            # Check cache first
            cache_key = f"trend_analysis_{request.category}_{request.time_period}"
            if cache_key in self.cache:
                self.logger.info("Returning cached trend analysis")
                return self.cache[cache_key]
            
            # Perform trend analysis
            result = await self.trend_service.analyze_trends(request)
            
            # Cache result
            self.cache[cache_key] = result
            
            # Record metrics
            if self.monitoring_service:
                self.monitoring_service.record_metric("trend_analysis_requests", 1)
                self.monitoring_service.record_metric("trends_identified", len(result.trends))
            
            self.logger.info("Market trends analyzed successfully", trend_count=len(result.trends))
            return result
            
        except Exception as e:
            self.logger.error("Failed to analyze market trends", error=str(e))
            raise
    
    # Competitor Tracking Methods
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def track_competitors(self, request: CompetitorTrackingRequest) -> CompetitorTrackingResponse:
        """Track competitors with comprehensive monitoring."""
        try:
            self.logger.info("Tracking competitors", industry=request.industry)
            
            # Check cache first
            cache_key = f"competitor_tracking_{request.industry}_{request.time_period}"
            if cache_key in self.cache:
                self.logger.info("Returning cached competitor tracking")
                return self.cache[cache_key]
            
            # Perform competitor tracking
            result = await self.competitor_service.track_competitors(request)
            
            # Cache result
            self.cache[cache_key] = result
            
            # Record metrics
            if self.monitoring_service:
                self.monitoring_service.record_metric("competitor_tracking_requests", 1)
                self.monitoring_service.record_metric("competitors_tracked", len(result.competitors))
            
            self.logger.info("Competitors tracked successfully", competitor_count=len(result.competitors))
            return result
            
        except Exception as e:
            self.logger.error("Failed to track competitors", error=str(e))
            raise
    
    # Niche Identification Methods
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def identify_market_niches(self, request: NicheIdentificationRequest) -> NicheIdentificationResponse:
        """Identify market niches with AI-powered discovery."""
        try:
            self.logger.info("Identifying market niches", category=request.category)
            
            # Check cache first
            cache_key = f"niche_identification_{request.category}_{request.opportunity_score_threshold}"
            if cache_key in self.cache:
                self.logger.info("Returning cached niche identification")
                return self.cache[cache_key]
            
            # Perform niche identification
            result = await self.niche_service.identify_niches(request)
            
            # Cache result
            self.cache[cache_key] = result
            
            # Record metrics
            if self.monitoring_service:
                self.monitoring_service.record_metric("niche_identification_requests", 1)
                self.monitoring_service.record_metric("niches_identified", len(result.niches))
            
            self.logger.info("Market niches identified successfully", niche_count=len(result.niches))
            return result
            
        except Exception as e:
            self.logger.error("Failed to identify market niches", error=str(e))
            raise
    
    # Market Sizing Methods
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def assess_market_potential(self, request: MarketSizingRequest) -> MarketSizingResponse:
        """Assess market potential with comprehensive sizing analysis."""
        try:
            self.logger.info("Assessing market potential", category=request.category)
            
            # Check cache first
            cache_key = f"market_sizing_{request.category}_{request.geographic_scope}_{request.time_horizon}"
            if cache_key in self.cache:
                self.logger.info("Returning cached market sizing")
                return self.cache[cache_key]
            
            # Perform market sizing
            result = await self.sizing_service.size_market(request)
            
            # Cache result
            self.cache[cache_key] = result
            
            # Record metrics
            if self.monitoring_service:
                self.monitoring_service.record_metric("market_sizing_requests", 1)
                self.monitoring_service.record_metric("market_size_calculated", float(result.market_size))
            
            self.logger.info("Market potential assessed successfully", market_size=float(result.market_size))
            return result
            
        except Exception as e:
            self.logger.error("Failed to assess market potential", error=str(e))
            raise
    
    # Sentiment Analysis Methods
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def analyze_market_sentiment(self, request: SentimentAnalysisRequest) -> SentimentAnalysisResponse:
        """Analyze market sentiment with comprehensive insights."""
        try:
            self.logger.info("Analyzing market sentiment", category=request.category)
            
            # Check cache first
            cache_key = f"sentiment_analysis_{request.category}_{request.time_period}"
            if cache_key in self.cache:
                self.logger.info("Returning cached sentiment analysis")
                return self.cache[cache_key]
            
            # Perform sentiment analysis
            result = await self.sentiment_service.analyze_sentiment(request)
            
            # Cache result
            self.cache[cache_key] = result
            
            # Record metrics
            if self.monitoring_service:
                self.monitoring_service.record_metric("sentiment_analysis_requests", 1)
                self.monitoring_service.record_metric("sentiment_data_points", len(result.sentiment_data))
            
            self.logger.info("Market sentiment analyzed successfully", data_points=len(result.sentiment_data))
            return result
            
        except Exception as e:
            self.logger.error("Failed to analyze market sentiment", error=str(e))
            raise
    
    # Data Management Methods
    async def create_market_trend(self, trend: MarketTrend) -> MarketTrend:
        """Create a new market trend."""
        try:
            if not self.trend_data_access:
                raise Exception("Database not initialized")
            
            result = await self.trend_data_access.create_trend(trend)
            
            # Clear related cache
            self._clear_trend_cache()
            
            self.logger.info("Market trend created successfully", trend_id=str(trend.id))
            return result
            
        except Exception as e:
            self.logger.error("Failed to create market trend", error=str(e))
            raise
    
    async def create_competitor(self, competitor: Competitor) -> Competitor:
        """Create a new competitor."""
        try:
            if not self.competitor_data_access:
                raise Exception("Database not initialized")
            
            result = await self.competitor_data_access.create_competitor(competitor)
            
            # Clear related cache
            self._clear_competitor_cache()
            
            self.logger.info("Competitor created successfully", competitor_id=str(competitor.id))
            return result
            
        except Exception as e:
            self.logger.error("Failed to create competitor", error=str(e))
            raise
    
    async def create_market_niche(self, niche: MarketNiche) -> MarketNiche:
        """Create a new market niche."""
        try:
            if not self.niche_data_access:
                raise Exception("Database not initialized")
            
            result = await self.niche_data_access.create_niche(niche)
            
            # Clear related cache
            self._clear_niche_cache()
            
            self.logger.info("Market niche created successfully", niche_id=str(niche.id))
            return result
            
        except Exception as e:
            self.logger.error("Failed to create market niche", error=str(e))
            raise
    
    # Technical Tools
    async def query_market_data(self, query: str, limit: int = 100) -> Dict[str, Any]:
        """Query market data directly."""
        try:
            self.logger.info("Executing market data query", query=query[:100])
            
            # In a real implementation, this would execute the query against the database
            # For now, return mock results
            result = {
                "query": query,
                "results": [
                    {"trend_name": "AI Integration", "category": "technology", "confidence": 0.85},
                    {"trend_name": "Sustainability", "category": "general", "confidence": 0.92},
                    {"trend_name": "E-commerce Growth", "category": "retail", "confidence": 0.78}
                ],
                "row_count": 3,
                "execution_time_ms": 45,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Market data query executed successfully", result_count=len(result["results"]))
            return result
            
        except Exception as e:
            self.logger.error("Failed to execute market data query", error=str(e))
            raise
    
    async def update_competitor_data(self, competitor_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update competitor data."""
        try:
            self.logger.info("Updating competitor data", competitor_id=competitor_id)
            
            # In a real implementation, this would update the database
            # For now, return mock confirmation
            result = {
                "competitor_id": competitor_id,
                "updated_fields": list(data.keys()),
                "status": "updated",
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Clear related cache
            self._clear_competitor_cache()
            
            self.logger.info("Competitor data updated successfully", competitor_id=competitor_id)
            return result
            
        except Exception as e:
            self.logger.error("Failed to update competitor data", error=str(e))
            raise
    
    async def process_trend_data(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Process trend data for analytics."""
        try:
            self.logger.info("Processing trend data", data_count=len(data))
            
            # In a real implementation, this would process and store the data
            # For now, return mock processing results
            result = {
                "processed_records": len(data),
                "trends_identified": len(data),
                "processing_time_ms": 120,
                "status": "completed",
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Clear related cache
            self._clear_trend_cache()
            
            self.logger.info("Trend data processed successfully", processed_count=len(data))
            return result
            
        except Exception as e:
            self.logger.error("Failed to process trend data", error=str(e))
            raise
    
    # Cache Management
    def _clear_trend_cache(self):
        """Clear trend-related cache entries."""
        keys_to_remove = [key for key in self.cache.keys() if "trend" in key]
        for key in keys_to_remove:
            del self.cache[key]
    
    def _clear_competitor_cache(self):
        """Clear competitor-related cache entries."""
        keys_to_remove = [key for key in self.cache.keys() if "competitor" in key]
        for key in keys_to_remove:
            del self.cache[key]
    
    def _clear_niche_cache(self):
        """Clear niche-related cache entries."""
        keys_to_remove = [key for key in self.cache.keys() if "niche" in key]
        for key in keys_to_remove:
            del self.cache[key]
    
    def clear_all_cache(self):
        """Clear all cache entries."""
        self.cache.clear()
        self.logger.info("All cache cleared")
    
    # Health and Monitoring
    async def get_health_status(self) -> Dict[str, Any]:
        """Get health status of the service."""
        try:
            health_status = {
                "service": "market_intelligence",
                "status": "healthy",
                "timestamp": datetime.utcnow().isoformat(),
                "components": {
                    "database": "healthy" if self.db_manager else "not_configured",
                    "cache": "healthy" if self.cache_manager else "not_configured",
                    "monitoring": "healthy" if self.monitoring_service else "not_configured"
                },
                "cache_size": len(self.cache),
                "active_services": [
                    "trend_analysis",
                    "competitor_tracking", 
                    "niche_identification",
                    "market_sizing",
                    "sentiment_analysis"
                ]
            }
            
            return health_status
            
        except Exception as e:
            self.logger.error("Failed to get health status", error=str(e))
            return {"service": "market_intelligence", "status": "unhealthy", "error": str(e)}
    
    async def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get metrics summary for monitoring."""
        try:
            if not self.monitoring_service:
                return {"error": "Monitoring service not available"}
            
            return self.monitoring_service.get_metrics_summary(duration_minutes)
            
        except Exception as e:
            self.logger.error("Failed to get metrics summary", error=str(e))
            return {"error": str(e)}
