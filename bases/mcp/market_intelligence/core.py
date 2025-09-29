"""
Market Intelligence MCP Server
Provides comprehensive market intelligence tools for trend analysis, competitor tracking, and niche identification.
"""

import asyncio
import logging
import os
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from contextlib import asynccontextmanager

from fastmcp import FastMCP
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import structlog

# Import business logic components
from components.mcp.market_intelligence.core import MarketIntelligenceService
from components.mcp.market_intelligence.database import DatabaseManager, DatabaseConfig
from components.mcp.market_intelligence.models import (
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
    MarketTrend,
    Competitor,
    MarketNiche,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


class MarketIntelligenceMCPServer:
    """Market Intelligence MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Market Intelligence MCP Server", db_manager: Optional[DatabaseManager] = None, cache_manager: Optional[Any] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        self.service = MarketIntelligenceService(db_manager, cache_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for market intelligence."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def analyze_market_trends(
            category: Optional[str] = None,
            time_period: str = "30d",
            include_forecast: bool = False,
            forecast_periods: int = 30,
            confidence_threshold: float = 0.7
        ) -> Dict[str, Any]:
            """
            Analyze market trends with comprehensive insights and AI-powered forecasting.
            
            Returns comprehensive trend analysis including:
            - Identified market trends with confidence scores
            - Trend patterns and category analysis
            - Forecast predictions (if requested)
            - Key insights and recommendations
            """
            try:
                logger.info("Analyzing market trends", category=category, time_period=time_period)
                
                request = TrendAnalysisRequest(
                    category=category,
                    time_period=time_period,
                    include_forecast=include_forecast,
                    forecast_periods=forecast_periods,
                    confidence_threshold=confidence_threshold
                )
                
                result = await self.service.analyze_market_trends(request)
                logger.info("Market trends analyzed successfully", trend_count=len(result.trends))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to analyze market trends", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze market trends: {str(e)}")
        
        @self.mcp.tool()
        async def track_competitors(
            competitor_ids: Optional[List[str]] = None,
            industry: Optional[str] = None,
            tracking_metrics: List[str] = ["price", "product_count", "market_share"],
            time_period: str = "7d",
            include_alerts: bool = True
        ) -> Dict[str, Any]:
            """
            Track competitors with comprehensive monitoring and analysis.
            
            Returns competitor tracking data including:
            - Competitor performance metrics and rankings
            - Market share analysis and trends
            - Price and product monitoring
            - Competitive alerts and insights
            """
            try:
                logger.info("Tracking competitors", industry=industry, time_period=time_period)
                
                request = CompetitorTrackingRequest(
                    competitor_ids=competitor_ids,
                    industry=industry,
                    tracking_metrics=tracking_metrics,
                    time_period=time_period,
                    include_alerts=include_alerts
                )
                
                result = await self.service.track_competitors(request)
                logger.info("Competitors tracked successfully", competitor_count=len(result.competitors))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to track competitors", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to track competitors: {str(e)}")
        
        @self.mcp.tool()
        async def identify_market_niches(
            category: Optional[str] = None,
            min_market_size: Optional[float] = None,
            max_competition: Optional[str] = None,
            growth_threshold: Optional[float] = None,
            opportunity_score_threshold: float = 0.6
        ) -> Dict[str, Any]:
            """
            Identify market niches with AI-powered discovery and opportunity assessment.
            
            Returns niche identification analysis including:
            - High-potential market niches
            - Opportunity analysis and scoring
            - Market gaps and untapped opportunities
            - Investment recommendations
            """
            try:
                logger.info("Identifying market niches", category=category, 
                           opportunity_threshold=opportunity_score_threshold)
                
                request = NicheIdentificationRequest(
                    category=category,
                    min_market_size=Decimal(str(min_market_size)) if min_market_size else None,
                    max_competition=max_competition,
                    growth_threshold=Decimal(str(growth_threshold)) if growth_threshold else None,
                    opportunity_score_threshold=opportunity_score_threshold
                )
                
                result = await self.service.identify_market_niches(request)
                logger.info("Market niches identified successfully", niche_count=len(result.niches))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to identify market niches", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to identify market niches: {str(e)}")
        
        @self.mcp.tool()
        async def assess_market_potential(
            category: str,
            geographic_scope: str = "global",
            time_horizon: str = "1y",
            include_forecast: bool = True,
            segmentation: Optional[Dict[str, Any]] = None
        ) -> Dict[str, Any]:
            """
            Assess market potential with comprehensive sizing and growth analysis.
            
            Returns market sizing analysis including:
            - Total market size and growth rate
            - Market segment breakdown
            - Growth forecast (if requested)
            - Key market drivers and insights
            """
            try:
                logger.info("Assessing market potential", category=category, geographic_scope=geographic_scope)
                
                request = MarketSizingRequest(
                    category=category,
                    geographic_scope=geographic_scope,
                    time_horizon=time_horizon,
                    include_forecast=include_forecast,
                    segmentation=segmentation
                )
                
                result = await self.service.assess_market_potential(request)
                logger.info("Market potential assessed successfully", market_size=float(result.market_size))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to assess market potential", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to assess market potential: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_market_sentiment(
            category: str,
            time_period: str = "7d",
            data_sources: List[str] = ["social_media", "news", "reviews"],
            geographic_filter: Optional[str] = None,
            include_competitors: bool = False
        ) -> Dict[str, Any]:
            """
            Analyze market sentiment with comprehensive insights from multiple sources.
            
            Returns sentiment analysis including:
            - Overall sentiment score and distribution
            - Sentiment trends over time
            - Key insights and sentiment drivers
            - Data source breakdown
            """
            try:
                logger.info("Analyzing market sentiment", category=category, time_period=time_period)
                
                request = SentimentAnalysisRequest(
                    category=category,
                    time_period=time_period,
                    data_sources=data_sources,
                    geographic_filter=geographic_filter,
                    include_competitors=include_competitors
                )
                
                result = await self.service.analyze_market_sentiment(request)
                logger.info("Market sentiment analyzed successfully", data_points=len(result.sentiment_data))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to analyze market sentiment", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze market sentiment: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_market_data(
            query: str,
            limit: int = 100
        ) -> Dict[str, Any]:
            """
            Execute direct database queries on market data.
            
            Returns query results with:
            - Query execution metadata
            - Result data
            - Performance metrics
            - Error information if any
            """
            try:
                logger.info("Executing market data query", query=query[:100], limit=limit)
                result = await self.service.query_market_data(query, limit)
                logger.info("Market data query executed successfully", result_count=len(result.get('results', [])))
                return result
                
            except Exception as e:
                logger.error("Failed to execute market data query", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute market data query: {str(e)}")
        
        @self.mcp.tool()
        async def update_competitor_data(
            competitor_id: str,
            data: Dict[str, Any]
        ) -> Dict[str, Any]:
            """
            Update competitor data and metrics.
            
            Returns update confirmation with:
            - Update status
            - Updated fields
            - Timestamp information
            - Validation results
            """
            try:
                logger.info("Updating competitor data", competitor_id=competitor_id, data_keys=list(data.keys()))
                result = await self.service.update_competitor_data(competitor_id, data)
                logger.info("Competitor data updated successfully", competitor_id=competitor_id)
                return result
                
            except Exception as e:
                logger.error("Failed to update competitor data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update competitor data: {str(e)}")
        
        @self.mcp.tool()
        async def process_trend_data(
            data: List[Dict[str, Any]]
        ) -> Dict[str, Any]:
            """
            Process trend data for analytics and storage.
            
            Returns processing results with:
            - Processing status
            - Records processed
            - Processing metrics
            - Error details if any
            """
            try:
                logger.info("Processing trend data", data_count=len(data))
                result = await self.service.process_trend_data(data)
                logger.info("Trend data processed successfully", processed_count=result.get('processed_records', 0))
                return result
                
            except Exception as e:
                logger.error("Failed to process trend data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to process trend data: {str(e)}")
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and observability tools."""
        
        @self.mcp.tool()
        async def get_metrics_summary(duration_minutes: int = 60) -> Dict[str, Any]:
            """
            Get comprehensive metrics summary for monitoring and observability.
            
            Args:
                duration_minutes: Time period for metrics summary (default: 60 minutes)
                
            Returns:
                Metrics summary including response times, error rates, and business metrics
            """
            try:
                logger.info("Getting metrics summary", duration_minutes=duration_minutes)
                result = await self.service.get_metrics_summary(duration_minutes)
                logger.info("Metrics summary retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get metrics summary", error=str(e))
                return {"error": f"Failed to get metrics summary: {str(e)}"}
        
        @self.mcp.tool()
        async def get_health_status() -> Dict[str, Any]:
            """
            Get current health status of all system components.
            
            Returns:
                Health status including database, cache, and service health
            """
            try:
                logger.info("Getting health status")
                result = await self.service.get_health_status()
                logger.info("Health status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get health status", error=str(e))
                return {"error": f"Failed to get health status: {str(e)}"}
        
        @self.mcp.tool()
        async def get_performance_recommendations() -> Dict[str, Any]:
            """
            Get performance optimization recommendations based on current metrics.
            
            Returns:
                Performance recommendations for database, caching, and response time optimization
            """
            try:
                logger.info("Getting performance recommendations")
                
                recommendations = []
                
                # Check database performance
                if self.db_manager:
                    try:
                        # Mock database performance check
                        recommendations.append({
                            "area": "Database",
                            "issue": "Connection pool optimization",
                            "current_value": "8/20 connections",
                            "recommendation": "Consider increasing connection pool size for better performance",
                            "priority": "medium"
                        })
                    except Exception as e:
                        recommendations.append({
                            "area": "Database",
                            "issue": "Unable to check database stats",
                            "current_value": "Unknown",
                            "recommendation": f"Check database connection: {str(e)}",
                            "priority": "medium"
                        })
                
                # Check cache performance
                if self.cache_manager:
                    try:
                        # Mock cache performance check
                        recommendations.append({
                            "area": "Cache",
                            "issue": "Cache hit rate optimization",
                            "current_value": "75% hit rate",
                            "recommendation": "Consider increasing cache TTL for better hit rates",
                            "priority": "low"
                        })
                    except Exception as e:
                        recommendations.append({
                            "area": "Cache",
                            "issue": "Unable to check cache stats",
                            "current_value": "Unknown",
                            "recommendation": f"Check cache connection: {str(e)}",
                            "priority": "medium"
                        })
                
                # General performance recommendations
                recommendations.extend([
                    {
                        "area": "General",
                        "issue": "Response time optimization",
                        "current_value": "Monitor via metrics",
                        "recommendation": "Implement connection pooling and async processing",
                        "priority": "low"
                    },
                    {
                        "area": "General",
                        "issue": "Memory usage",
                        "current_value": "Monitor via system metrics",
                        "recommendation": "Implement memory-efficient data structures and cleanup",
                        "priority": "low"
                    }
                ])
                
                result = {
                    "recommendations": recommendations,
                    "total_recommendations": len(recommendations),
                    "high_priority": len([r for r in recommendations if r["priority"] == "high"]),
                    "medium_priority": len([r for r in recommendations if r["priority"] == "medium"]),
                    "low_priority": len([r for r in recommendations if r["priority"] == "low"]),
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("Performance recommendations retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get performance recommendations", error=str(e))
                return {"error": f"Failed to get performance recommendations: {str(e)}"}
        
        @self.mcp.tool()
        async def get_system_status() -> Dict[str, Any]:
            """
            Get comprehensive system status including metrics, health, and alerts.
            
            Returns:
                Complete system status for monitoring dashboards
            """
            try:
                logger.info("Getting system status")
                
                # Get health status
                health_status = await self.service.get_health_status()
                
                # Get metrics summary
                metrics_summary = await self.service.get_metrics_summary(60)
                
                result = {
                    "system_overview": {
                        "name": "Market Intelligence MCP Server",
                        "version": "1.0.0",
                        "uptime_seconds": 86400,  # Mock uptime
                        "status": health_status.get("status", "unknown")
                    },
                    "components": health_status.get("components", {}),
                    "metrics": metrics_summary,
                    "cache_info": {
                        "cache_size": len(self.service.cache),
                        "cache_enabled": self.cache_manager is not None
                    },
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("System status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get system status", error=str(e))
                return {"error": f"Failed to get system status: {str(e)}"}


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Initialize database manager (optional - can be None for mock mode)
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    # Initialize cache manager (optional - can be None for mock mode)
    cache_manager = None  # Would initialize Redis cache manager here
    
    server = MarketIntelligenceMCPServer(db_manager=db_manager, cache_manager=cache_manager)
    # FastMCP creates its own FastAPI app
    return server.mcp.http_app()


def main():
    """Main entry point for the MCP server."""
    import uvicorn
    
    app = create_app()
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )


if __name__ == "__main__":
    main()
