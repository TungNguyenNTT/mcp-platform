"""
Product Intelligence MCP Server
Provides comprehensive product research, analysis, and selection tools for dropshipping business.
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
from components.mcp.product_intelligence.core import ProductIntelligenceService
from components.mcp.product_intelligence.database import DatabaseManager, DatabaseConfig
from components.mcp.product_intelligence.cache import CacheManager, CacheConfig
from components.mcp.product_intelligence.models import (
    ProductDetails,
    ProductPerformance,
    ProductOpportunity,
    ProductComparison,
    ProductPrediction,
    ProductQuery,
    ProductUpdate,
    ProductSync,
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


class ProductIntelligenceMCPServer:
    """Product Intelligence MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Product Intelligence MCP Server", db_manager: Optional[DatabaseManager] = None, cache_manager: Optional[CacheManager] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        self.service = ProductIntelligenceService(db_manager, cache_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for product intelligence."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def get_product_details(
            product_id: str = Field(..., description="Product ID or SKU to retrieve details for")
        ) -> Dict[str, Any]:
            """
            Get complete product information with market context and AI-powered insights.
            
            Returns comprehensive product details including:
            - Basic product information (name, description, price, category)
            - Market context and competitive analysis
            - Performance metrics and trends
            - AI-generated insights and recommendations
            """
            try:
                logger.info("Getting product details", product_id=product_id)
                result = await self.service.get_product_details(product_id)
                logger.info("Product details retrieved successfully", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to get product details", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get product details: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_product_performance(
            product_id: str = Field(..., description="Product ID to analyze performance for"),
            time_period: str = Field("30d", description="Time period for analysis (7d, 30d, 90d, 1y)")
        ) -> Dict[str, Any]:
            """
            Analyze product performance metrics and provide insights.
            
            Returns performance analysis including:
            - Sales metrics and trends
            - Conversion rates and customer behavior
            - Market performance comparison
            - Performance recommendations
            """
            try:
                logger.info("Analyzing product performance", product_id=product_id, time_period=time_period)
                result = await self.service.analyze_product_performance(product_id, time_period)
                logger.info("Product performance analyzed successfully", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to analyze product performance", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze product performance: {str(e)}")
        
        @self.mcp.tool()
        async def find_product_opportunities(
            category: Optional[str] = Field(None, description="Product category to search in"),
            min_price: Optional[float] = Field(None, description="Minimum price filter"),
            max_price: Optional[float] = Field(None, description="Maximum price filter"),
            market_trend: Optional[str] = Field(None, description="Market trend filter (growing, stable, declining)")
        ) -> Dict[str, Any]:
            """
            Find AI-powered product opportunities based on market analysis.
            
            Returns opportunity analysis including:
            - High-potential products
            - Market gaps and opportunities
            - Competitive advantages
            - Investment recommendations
            """
            try:
                logger.info("Finding product opportunities", 
                          category=category, min_price=min_price, max_price=max_price, market_trend=market_trend)
                result = await self.service.find_product_opportunities(
                    category=category, min_price=min_price, max_price=max_price, market_trend=market_trend
                )
                logger.info("Product opportunities found successfully")
                return result
            except Exception as e:
                logger.error("Failed to find product opportunities", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to find product opportunities: {str(e)}")
        
        @self.mcp.tool()
        async def compare_products(
            product_ids: List[str] = Field(..., description="List of product IDs to compare"),
            comparison_metrics: Optional[List[str]] = Field(None, description="Specific metrics to compare")
        ) -> Dict[str, Any]:
            """
            Compare multiple products side-by-side with detailed analysis.
            
            Returns comparison analysis including:
            - Feature comparison matrix
            - Performance metrics comparison
            - Price analysis and value assessment
            - Recommendation based on comparison
            """
            try:
                logger.info("Comparing products", product_ids=product_ids, comparison_metrics=comparison_metrics)
                result = await self.service.compare_products(product_ids, comparison_metrics)
                logger.info("Products compared successfully", product_count=len(product_ids))
                return result
            except Exception as e:
                logger.error("Failed to compare products", product_ids=product_ids, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to compare products: {str(e)}")
        
        @self.mcp.tool()
        async def predict_product_success(
            product_data: Dict[str, Any] = Field(..., description="Product data for success prediction")
        ) -> Dict[str, Any]:
            """
            Predict product success using ML-based analysis.
            
            Returns prediction analysis including:
            - Success probability score
            - Key success factors
            - Risk assessment
            - Optimization recommendations
            """
            try:
                logger.info("Predicting product success", product_data_keys=list(product_data.keys()))
                result = await self.service.predict_product_success(product_data)
                logger.info("Product success predicted successfully")
                return result
            except Exception as e:
                logger.error("Failed to predict product success", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to predict product success: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_product_database(
            query: str = Field(..., description="SQL query to execute on product database"),
            limit: Optional[int] = Field(100, description="Maximum number of results to return")
        ) -> Dict[str, Any]:
            """
            Execute direct database queries on product data.
            
            Returns query results with:
            - Query execution metadata
            - Result data
            - Performance metrics
            - Error information if any
            """
            try:
                logger.info("Executing database query", query=query, limit=limit)
                result = await self.service.query_product_database(query, limit)
                logger.info("Database query executed successfully", result_count=len(result.get('data', [])))
                return result
            except Exception as e:
                logger.error("Failed to execute database query", query=query, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute database query: {str(e)}")
        
        @self.mcp.tool()
        async def update_product_metrics(
            product_id: str = Field(..., description="Product ID to update metrics for"),
            metrics: Dict[str, Any] = Field(..., description="Metrics data to update")
        ) -> Dict[str, Any]:
            """
            Update real-time product metrics and analytics.
            
            Returns update confirmation with:
            - Update status
            - Updated metrics
            - Timestamp information
            - Validation results
            """
            try:
                logger.info("Updating product metrics", product_id=product_id, metrics_keys=list(metrics.keys()))
                result = await self.service.update_product_metrics(product_id, metrics)
                logger.info("Product metrics updated successfully", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to update product metrics", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update product metrics: {str(e)}")
        
        @self.mcp.tool()
        async def sync_product_data(
            source: str = Field(..., description="Data source to sync from"),
            target: str = Field(..., description="Target system to sync to"),
            product_ids: Optional[List[str]] = Field(None, description="Specific product IDs to sync")
        ) -> Dict[str, Any]:
            """
            Synchronize product data across different systems and sources.
            
            Returns sync status with:
            - Sync operation details
            - Data transfer statistics
            - Error handling information
            - Validation results
            """
            try:
                logger.info("Syncing product data", source=source, target=target, product_ids=product_ids)
                result = await self.service.sync_product_data(source, target, product_ids)
                logger.info("Product data synced successfully", source=source, target=target)
                return result
            except Exception as e:
                logger.error("Failed to sync product data", source=source, target=target, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync product data: {str(e)}")
        
        # Health check endpoint - FastMCP handles this differently
        pass
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and observability tools."""
        # Get metrics summary tool
        @self.mcp.tool()
        async def get_metrics_summary(duration_minutes: int = 60) -> Dict[str, Any]:
            """
            Get comprehensive metrics summary for monitoring and observability.
            
            Args:
                duration_minutes: Time period for metrics summary (default: 60 minutes)
                
            Returns:
                Metrics summary including response times, error rates, and business metrics
            """
            if not self.service.monitoring_service:
                return {"error": "Monitoring service not available"}
            
            return self.service.monitoring_service.get_metrics_summary(duration_minutes)
        
        # Get performance optimization recommendations tool
        @self.mcp.tool()
        async def get_performance_recommendations() -> Dict[str, Any]:
            """
            Get performance optimization recommendations based on current metrics.
            
            Returns:
                Performance recommendations for database, caching, and response time optimization
            """
            recommendations = []
            
            # Check database performance
            if self.db_manager:
                try:
                    db_stats = await self.db_manager.get_query_stats()
                    
                    if db_stats["avg_execution_time"] > 0.5:
                        recommendations.append({
                            "area": "Database",
                            "issue": "Slow query execution",
                            "current_value": f"{db_stats['avg_execution_time']:.3f}s",
                            "recommendation": "Consider adding database indexes or optimizing queries",
                            "priority": "high"
                        })
                    
                    if db_stats["cache_hit_rate"] < 80:
                        recommendations.append({
                            "area": "Caching",
                            "issue": "Low cache hit rate",
                            "current_value": f"{db_stats['cache_hit_rate']:.1f}%",
                            "recommendation": "Increase cache TTL or improve cache key strategy",
                            "priority": "medium"
                        })
                    
                    if db_stats["slow_queries"] > 0:
                        recommendations.append({
                            "area": "Database",
                            "issue": "Slow queries detected",
                            "current_value": f"{db_stats['slow_queries']} queries > 1s",
                            "recommendation": "Review and optimize slow queries",
                            "priority": "high"
                        })
                except Exception as e:
                    recommendations.append({
                        "area": "Database",
                        "issue": "Unable to get database stats",
                        "current_value": "Unknown",
                        "recommendation": f"Check database connection: {str(e)}",
                        "priority": "medium"
                    })
            
            # Check cache performance
            if self.cache_manager:
                try:
                    cache_stats = await self.cache_manager.get_stats()
                    
                    if cache_stats["hit_rate"] < 70:
                        recommendations.append({
                            "area": "Redis Cache",
                            "issue": "Low cache hit rate",
                            "current_value": f"{cache_stats['hit_rate']:.1f}%",
                            "recommendation": "Review cache invalidation strategy and TTL settings",
                            "priority": "medium"
                        })
                    
                    if cache_stats["errors"] > 0:
                        recommendations.append({
                            "area": "Redis Cache",
                            "issue": "Cache errors detected",
                            "current_value": f"{cache_stats['errors']} errors",
                            "recommendation": "Check Redis connection and configuration",
                            "priority": "high"
                        })
                except Exception as e:
                    recommendations.append({
                        "area": "Redis Cache",
                        "issue": "Unable to get cache stats",
                        "current_value": "Unknown",
                        "recommendation": f"Check Redis connection: {str(e)}",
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
            
            return {
                "recommendations": recommendations,
                "total_recommendations": len(recommendations),
                "high_priority": len([r for r in recommendations if r["priority"] == "high"]),
                "medium_priority": len([r for r in recommendations if r["priority"] == "medium"]),
                "low_priority": len([r for r in recommendations if r["priority"] == "low"]),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        # Get health status tool
        @self.mcp.tool()
        async def get_health_status() -> Dict[str, Any]:
            """
            Get current health status of all system components.
            
            Returns:
                Health status including database, cache, and service health
            """
            if not self.service.monitoring_service:
                return {"error": "Monitoring service not available"}
            
            return self.service.monitoring_service.get_health_status()
        
        # Get alerts tool
        @self.mcp.tool()
        async def get_alerts() -> Dict[str, Any]:
            """
            Get current active alerts and alert configuration.
            
            Returns:
                Active alerts and alert thresholds configuration
            """
            if not self.service.monitoring_service:
                return {"error": "Monitoring service not available"}
            
            return self.service.monitoring_service.get_alerts()
        
        # Get system status tool
        @self.mcp.tool()
        async def get_system_status() -> Dict[str, Any]:
            """
            Get comprehensive system status including metrics, health, and alerts.
            
            Returns:
                Complete system status for monitoring dashboards
            """
            if not self.service.monitoring_service:
                return {"error": "Monitoring service not available"}
            
            return {
                "metrics": self.service.monitoring_service.get_metrics_summary(60),
                "health": self.service.monitoring_service.get_health_status(),
                "alerts": self.service.monitoring_service.get_alerts(),
                "timestamp": datetime.utcnow().isoformat(),
            }


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Initialize database manager (optional - can be None for mock mode)
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    # Initialize cache manager (optional - can be None for mock mode)
    cache_config = CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    server = ProductIntelligenceMCPServer(db_manager=db_manager, cache_manager=cache_manager)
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
