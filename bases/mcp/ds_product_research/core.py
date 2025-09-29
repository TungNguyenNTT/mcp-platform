"""
DS Product Research MCP Server
Provides comprehensive DS Product Research API integration with all 25+ endpoints across 4 main categories.
"""

import asyncio
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from contextlib import asynccontextmanager

from fastmcp import FastMCP
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import structlog

# Import business logic components
from components.mcp.ds_product_research.core import DSProductResearchService
from components.mcp.ds_product_research.database import DatabaseManager, DatabaseConfig
from components.mcp.ds_product_research.cache import CacheManager, CacheConfig
from components.mcp.ds_product_research.models import (
    ProductResearchRequest,
    ProductDiscoveryRequest,
    TrendDiscoveryRequest,
    TrackingRequest,
    InternalAPIRequest,
    MarketAnalysisRequest,
    ProductAnalysisRequest,
    TrendAnalysisRequest,
    TrackingAnalysisRequest,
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


class DSProductResearchMCPServer:
    """DS Product Research MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "DS Product Research MCP Server", db_manager: Optional[DatabaseManager] = None, cache_manager: Optional[CacheManager] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        self.service = DSProductResearchService(db_manager, cache_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for DS Product Research."""
        
        # Product Research Tools (8 endpoints)
        @self.mcp.tool()
        async def list_markets(
            filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Market filters"),
            pagination: Optional[Dict[str, int]] = Field(default_factory=dict, description="Pagination settings")
        ) -> Dict[str, Any]:
            """
            List available markets for product research.
            
            Returns market list including:
            - Market details and metadata
            - Market performance metrics
            - Filter and pagination information
            - Market analysis insights
            """
            try:
                logger.info("Listing markets", filters=filters, pagination=pagination)
                result = await self.service.list_markets(filters, pagination)
                logger.info("Markets listed successfully", market_count=len(result.get('markets', [])))
                return result
            except Exception as e:
                logger.error("Failed to list markets", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to list markets: {str(e)}")
        
        @self.mcp.tool()
        async def search_markets(
            query: str = Field(..., description="Search query for markets"),
            search_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Search configuration")
        ) -> Dict[str, Any]:
            """
            Search markets based on query criteria.
            
            Returns search results including:
            - Matching markets with relevance scores
            - Search metadata and facets
            - Market insights and recommendations
            - Performance metrics
            """
            try:
                logger.info("Searching markets", query=query, search_config=search_config)
                result = await self.service.search_markets(query, search_config)
                logger.info("Market search completed", result_count=len(result.get('markets', [])))
                return result
            except Exception as e:
                logger.error("Failed to search markets", query=query, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to search markets: {str(e)}")
        
        @self.mcp.tool()
        async def delete_market(
            market_id: str = Field(..., description="Market ID to delete"),
            delete_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Delete configuration")
        ) -> Dict[str, Any]:
            """
            Delete a market from research tracking.
            
            Returns deletion details including:
            - Deletion status and confirmation
            - Impact analysis and dependencies
            - Cleanup operations performed
            - Error handling information
            """
            try:
                logger.info("Deleting market", market_id=market_id)
                result = await self.service.delete_market(market_id, delete_config)
                logger.info("Market deleted successfully", market_id=market_id)
                return result
            except Exception as e:
                logger.error("Failed to delete market", market_id=market_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to delete market: {str(e)}")
        
        @self.mcp.tool()
        async def get_last_viewed_market(
            user_id: str = Field(..., description="User ID to get last viewed market for"),
            view_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="View configuration")
        ) -> Dict[str, Any]:
            """
            Get the last viewed market for a user.
            
            Returns last viewed market including:
            - Market details and metadata
            - View history and timestamps
            - User preferences and settings
            - Related market recommendations
            """
            try:
                logger.info("Getting last viewed market", user_id=user_id)
                result = await self.service.get_last_viewed_market(user_id, view_config)
                logger.info("Last viewed market retrieved successfully", user_id=user_id)
                return result
            except Exception as e:
                logger.error("Failed to get last viewed market", user_id=user_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get last viewed market: {str(e)}")
        
        @self.mcp.tool()
        async def get_product_detail(
            product_id: str = Field(..., description="Product ID to get details for"),
            detail_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Detail configuration")
        ) -> Dict[str, Any]:
            """
            Get detailed product information for research.
            
            Returns product details including:
            - Complete product information
            - Market analysis and insights
            - Competitor analysis
            - Performance metrics and trends
            """
            try:
                logger.info("Getting product detail", product_id=product_id)
                result = await self.service.get_product_detail(product_id, detail_config)
                logger.info("Product detail retrieved successfully", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to get product detail", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get product detail: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_sales_volume(
            product_id: str = Field(..., description="Product ID to analyze sales volume for"),
            time_period: str = Field("30d", description="Time period for analysis"),
            analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration")
        ) -> Dict[str, Any]:
            """
            Analyze sales volume trends for a product.
            
            Returns sales volume analysis including:
            - Sales volume trends and patterns
            - Historical data and forecasts
            - Market comparison and insights
            - Performance recommendations
            """
            try:
                logger.info("Analyzing sales volume", product_id=product_id, time_period=time_period)
                result = await self.service.analyze_sales_volume(product_id, time_period, analysis_config)
                logger.info("Sales volume analysis completed", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to analyze sales volume", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze sales volume: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_search_volume(
            product_id: str = Field(..., description="Product ID to analyze search volume for"),
            time_period: str = Field("30d", description="Time period for analysis"),
            analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration")
        ) -> Dict[str, Any]:
            """
            Analyze search volume trends for a product.
            
            Returns search volume analysis including:
            - Search volume trends and patterns
            - Keyword analysis and insights
            - Market demand indicators
            - SEO and marketing recommendations
            """
            try:
                logger.info("Analyzing search volume", product_id=product_id, time_period=time_period)
                result = await self.service.analyze_search_volume(product_id, time_period, analysis_config)
                logger.info("Search volume analysis completed", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to analyze search volume", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze search volume: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_profit_potential(
            product_id: str = Field(..., description="Product ID to analyze profit potential for"),
            analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration")
        ) -> Dict[str, Any]:
            """
            Analyze profit potential for a product.
            
            Returns profit analysis including:
            - Profit margin calculations
            - Cost analysis and breakdown
            - Revenue projections
            - Investment recommendations
            """
            try:
                logger.info("Analyzing profit potential", product_id=product_id)
                result = await self.service.analyze_profit_potential(product_id, analysis_config)
                logger.info("Profit potential analysis completed", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to analyze profit potential", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze profit potential: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_competitors(
            product_id: str = Field(..., description="Product ID to analyze competitors for"),
            competitor_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Competitor analysis configuration")
        ) -> Dict[str, Any]:
            """
            Analyze competitors for a product.
            
            Returns competitor analysis including:
            - Competitor identification and profiles
            - Competitive positioning analysis
            - Market share and performance metrics
            - Strategic recommendations
            """
            try:
                logger.info("Analyzing competitors", product_id=product_id)
                result = await self.service.analyze_competitors(product_id, competitor_config)
                logger.info("Competitor analysis completed", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to analyze competitors", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze competitors: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_social_media(
            product_id: str = Field(..., description="Product ID to analyze social media for"),
            social_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Social media analysis configuration")
        ) -> Dict[str, Any]:
            """
            Analyze social media presence and sentiment for a product.
            
            Returns social media analysis including:
            - Social media mentions and engagement
            - Sentiment analysis and trends
            - Influencer identification
            - Marketing opportunities
            """
            try:
                logger.info("Analyzing social media", product_id=product_id)
                result = await self.service.analyze_social_media(product_id, social_config)
                logger.info("Social media analysis completed", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to analyze social media", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze social media: {str(e)}")
        
        @self.mcp.tool()
        async def get_supplier_products(
            supplier_id: str = Field(..., description="Supplier ID to get products for"),
            supplier_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Supplier configuration")
        ) -> Dict[str, Any]:
            """
            Get products from a specific supplier.
            
            Returns supplier products including:
            - Product catalog and details
            - Supplier information and ratings
            - Pricing and availability data
            - Quality metrics and reviews
            """
            try:
                logger.info("Getting supplier products", supplier_id=supplier_id)
                result = await self.service.get_supplier_products(supplier_id, supplier_config)
                logger.info("Supplier products retrieved successfully", supplier_id=supplier_id)
                return result
            except Exception as e:
                logger.error("Failed to get supplier products", supplier_id=supplier_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get supplier products: {str(e)}")
        
        @self.mcp.tool()
        async def add_sample_product(
            product_data: Dict[str, Any] = Field(..., description="Product data for sample"),
            sample_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Sample configuration")
        ) -> Dict[str, Any]:
            """
            Add a sample product for research and testing.
            
            Returns sample addition details including:
            - Sample product information
            - Research setup and configuration
            - Testing parameters and metrics
            - Monitoring and tracking setup
            """
            try:
                logger.info("Adding sample product", product_id=product_data.get('id'))
                result = await self.service.add_sample_product(product_data, sample_config)
                logger.info("Sample product added successfully", product_id=product_data.get('id'))
                return result
            except Exception as e:
                logger.error("Failed to add sample product", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to add sample product: {str(e)}")
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and observability tools."""
        
        @self.mcp.tool()
        async def get_ds_research_health_status() -> Dict[str, Any]:
            """
            Get DS Product Research API integration health status.
            
            Returns health status including:
            - API endpoint availability
            - Response time metrics
            - Error rates and status
            - System component health
            """
            try:
                logger.info("Getting DS Research health status")
                result = await self.service.get_ds_research_health_status()
                logger.info("DS Research health status retrieved successfully")
                return result
            except Exception as e:
                logger.error("Failed to get DS Research health status", error=str(e))
                return {"error": f"Failed to get health status: {str(e)}"}
        
        @self.mcp.tool()
        async def get_ds_research_performance_metrics(
            duration_minutes: int = Field(60, description="Time period for metrics in minutes")
        ) -> Dict[str, Any]:
            """
            Get DS Product Research API performance metrics.
            
            Returns performance metrics including:
            - Response time statistics
            - Throughput and request rates
            - Error rates by endpoint
            - Resource utilization
            """
            try:
                logger.info("Getting DS Research performance metrics", duration_minutes=duration_minutes)
                result = await self.service.get_ds_research_performance_metrics(duration_minutes)
                logger.info("DS Research performance metrics retrieved successfully")
                return result
            except Exception as e:
                logger.error("Failed to get DS Research performance metrics", error=str(e))
                return {"error": f"Failed to get performance metrics: {str(e)}"}
        
        @self.mcp.tool()
        async def query_ds_research_data(
            query: str = Field(..., description="Query to execute on DS Research data"),
            limit: Optional[int] = Field(100, description="Maximum number of results")
        ) -> Dict[str, Any]:
            """
            Query DS Product Research data and status.
            
            Returns query results including:
            - Data query results
            - Query execution metadata
            - Performance metrics
            - Error information if any
            """
            try:
                logger.info("Querying DS Research data", query=query, limit=limit)
                result = await self.service.query_ds_research_data(query, limit)
                logger.info("DS Research data queried successfully", result_count=len(result.get('data', [])))
                return result
            except Exception as e:
                logger.error("Failed to query DS Research data", query=query, error=str(e))
                return {"error": f"Failed to query data: {str(e)}"}
        
        @self.mcp.tool()
        async def sync_ds_research_metrics() -> Dict[str, Any]:
            """
            Synchronize performance metrics with DS Product Research API.
            
            Returns sync status including:
            - Metrics synchronization status
            - Data transfer statistics
            - Error handling information
            - Validation results
            """
            try:
                logger.info("Syncing DS Research metrics")
                result = await self.service.sync_ds_research_metrics()
                logger.info("DS Research metrics synced successfully")
                return result
            except Exception as e:
                logger.error("Failed to sync DS Research metrics", error=str(e))
                return {"error": f"Failed to sync metrics: {str(e)}"}


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Initialize database manager (optional - can be None for mock mode)
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    # Initialize cache manager (optional - can be None for mock mode)
    cache_config = CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    server = DSProductResearchMCPServer(db_manager=db_manager, cache_manager=cache_manager)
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
