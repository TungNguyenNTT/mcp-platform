"""
Customer Intelligence MCP Server
Provides comprehensive customer intelligence tools for customer profiling, sentiment analysis, and behavioral analysis.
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
from components.mcp.customer_intelligence.core import CustomerIntelligenceService
from components.mcp.customer_intelligence.database import DatabaseManager, DatabaseConfig
from components.mcp.customer_intelligence.cache import CacheManager, CacheConfig
from components.mcp.customer_intelligence.models import (
    CustomerProfile,
    Customer360View,
    SentimentAnalysis,
    CustomerSegment,
    BehaviorPrediction,
    SupportTicket,
    CustomerQuery,
    CustomerUpdate,
    CustomerSync,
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


class CustomerIntelligenceMCPServer:
    """Customer Intelligence MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Customer Intelligence MCP Server", db_manager: Optional[DatabaseManager] = None, cache_manager: Optional[CacheManager] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        self.service = CustomerIntelligenceService(db_manager, cache_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for customer intelligence."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def get_customer_360_view(
            customer_id: str
        ) -> Dict[str, Any]:
            """
            Get complete customer 360 view with comprehensive profile and history.
            
            Returns comprehensive customer view including:
            - Basic customer information and contact details
            - Customer profile with persona and behavior scores
            - Customer segments and behavioral patterns
            - Sentiment analysis and feedback insights
            - Support history and purchase patterns
            - Preferences and ML predictions
            """
            try:
                logger.info("Getting customer 360 view", customer_id=customer_id)
                result = await self.service.get_customer_360_view(customer_id)
                logger.info("Customer 360 view retrieved successfully", customer_id=customer_id)
                return result
            except Exception as e:
                logger.error("Failed to get customer 360 view", customer_id=customer_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get customer 360 view: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_customer_sentiment(
            customer_id: str,
            time_period: str = "30d"
        ) -> Dict[str, Any]:
            """
            Analyze customer sentiment with comprehensive insights and recommendations.
            
            Returns sentiment analysis including:
            - Overall sentiment score and confidence level
            - Sentiment trends over time
            - Key sentiment drivers and factors
            - Actionable recommendations for improvement
            - Feedback categorization and insights
            """
            try:
                logger.info("Analyzing customer sentiment", customer_id=customer_id, time_period=time_period)
                result = await self.service.analyze_customer_sentiment(customer_id, time_period)
                logger.info("Customer sentiment analyzed successfully", customer_id=customer_id)
                return result
            except Exception as e:
                logger.error("Failed to analyze customer sentiment", customer_id=customer_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze customer sentiment: {str(e)}")
        
        @self.mcp.tool()
        async def segment_customers(
            criteria: Dict[str, Any]
        ) -> Dict[str, Any]:
            """
            Segment customers based on specified criteria with AI-powered analysis.
            
            Returns segmentation results including:
            - Created customer segments with criteria
            - Customer assignments to segments
            - Segment analytics and performance metrics
            - Segmentation insights and recommendations
            - Total customers and segment distribution
            """
            try:
                logger.info("Segmenting customers", criteria_keys=list(criteria.keys()))
                result = await self.service.segment_customers(criteria)
                logger.info("Customers segmented successfully", segment_count=len(result.get('segments', [])))
                return result
            except Exception as e:
                logger.error("Failed to segment customers", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to segment customers: {str(e)}")
        
        @self.mcp.tool()
        async def predict_customer_behavior(
            customer_id: str,
            prediction_types: List[str]
        ) -> Dict[str, Any]:
            """
            Predict customer behavior using ML-based analysis and behavioral patterns.
            
            Returns behavior predictions including:
            - Next purchase probability and timing
            - Churn risk assessment and factors
            - Lifetime value predictions
            - Confidence scores for each prediction
            - Behavioral recommendations and insights
            """
            try:
                logger.info("Predicting customer behavior", customer_id=customer_id, prediction_types=prediction_types)
                result = await self.service.predict_customer_behavior(customer_id, prediction_types)
                logger.info("Customer behavior predicted successfully", customer_id=customer_id)
                return result
            except Exception as e:
                logger.error("Failed to predict customer behavior", customer_id=customer_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to predict customer behavior: {str(e)}")
        
        @self.mcp.tool()
        async def generate_support_tickets(
            customer_id: str,
            issue_description: str
        ) -> Dict[str, Any]:
            """
            Generate automated support tickets with intelligent categorization and recommendations.
            
            Returns generated ticket including:
            - Ticket details with priority and category
            - Automated assignment recommendations
            - Similar ticket references for resolution
            - Resolution suggestions and knowledge base links
            - Escalation recommendations if needed
            """
            try:
                logger.info("Generating support ticket", customer_id=customer_id)
                result = await self.service.generate_support_tickets(customer_id, issue_description)
                logger.info("Support ticket generated successfully", customer_id=customer_id)
                return result
            except Exception as e:
                logger.error("Failed to generate support ticket", customer_id=customer_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to generate support ticket: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_customer_data(
            query: str,
            limit: int = 100
        ) -> Dict[str, Any]:
            """
            Execute direct database queries on customer data with privacy protection.
            
            Returns query results with:
            - Query execution metadata and performance metrics
            - Result data with privacy-safe formatting
            - Error information if any
            - Query optimization suggestions
            """
            try:
                logger.info("Executing customer data query", query=query[:100], limit=limit)
                result = await self.service.query_customer_data(query, limit)
                logger.info("Customer data query executed successfully", result_count=len(result.get('data', [])))
                return result
            except Exception as e:
                logger.error("Failed to execute customer data query", query=query, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute customer data query: {str(e)}")
        
        @self.mcp.tool()
        async def update_customer_profile(
            customer_id: str,
            profile_data: Dict[str, Any]
        ) -> Dict[str, Any]:
            """
            Update customer profile with new data and validation.
            
            Returns update confirmation with:
            - Update status and validation results
            - Updated profile information
            - Data quality checks and warnings
            - Privacy compliance verification
            """
            try:
                logger.info("Updating customer profile", customer_id=customer_id, profile_keys=list(profile_data.keys()))
                result = await self.service.update_customer_profile(customer_id, profile_data)
                logger.info("Customer profile updated successfully", customer_id=customer_id)
                return result
            except Exception as e:
                logger.error("Failed to update customer profile", customer_id=customer_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update customer profile: {str(e)}")
        
        @self.mcp.tool()
        async def sync_customer_feedback(
            source: str,
            target: str,
            customer_ids: Optional[List[str]] = None
        ) -> Dict[str, Any]:
            """
            Synchronize customer feedback data across systems with data validation.
            
            Returns sync status with:
            - Sync operation details and progress
            - Data transfer statistics and validation results
            - Error handling and resolution information
            - Privacy compliance verification
            """
            try:
                logger.info("Syncing customer feedback", source=source, target=target, customer_ids=customer_ids)
                result = await self.service.sync_customer_feedback(source, target, customer_ids)
                logger.info("Customer feedback synced successfully", source=source, target=target)
                return result
            except Exception as e:
                logger.error("Failed to sync customer feedback", source=source, target=target, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync customer feedback: {str(e)}")
    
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
                result = self.service.monitoring_service.get_metrics_summary(duration_minutes)
                logger.info("Metrics summary retrieved successfully")
                return result
            except Exception as e:
                logger.error("Failed to get metrics summary", error=str(e))
                return {"error": f"Failed to get metrics summary: {str(e)}"}
        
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
        async def get_health_status() -> Dict[str, Any]:
            """
            Get current health status of all system components.
            
            Returns:
                Health status including database, cache, and service health
            """
            try:
                logger.info("Getting health status")
                result = self.service.monitoring_service.get_health_status()
                logger.info("Health status retrieved successfully")
                return result
            except Exception as e:
                logger.error("Failed to get health status", error=str(e))
                return {"error": f"Failed to get health status: {str(e)}"}
        
        @self.mcp.tool()
        async def get_alerts() -> Dict[str, Any]:
            """
            Get current active alerts and alert configuration.
            
            Returns:
                Active alerts and alert thresholds configuration
            """
            try:
                logger.info("Getting alerts")
                result = self.service.monitoring_service.get_alerts()
                logger.info("Alerts retrieved successfully")
                return result
            except Exception as e:
                logger.error("Failed to get alerts", error=str(e))
                return {"error": f"Failed to get alerts: {str(e)}"}
        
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
                health_status = self.service.monitoring_service.get_health_status()
                
                # Get metrics summary
                metrics_summary = self.service.monitoring_service.get_metrics_summary(60)
                
                result = {
                    "system_overview": {
                        "name": "Customer Intelligence MCP Server",
                        "version": "1.0.0",
                        "uptime_seconds": 86400,  # Mock uptime
                        "status": health_status.get("overall_status", "unknown")
                    },
                    "components": health_status.get("components", {}),
                    "metrics": metrics_summary,
                    "cache_info": {
                        "cache_enabled": self.cache_manager is not None,
                        "cache_stats": self.cache_manager.get_stats() if self.cache_manager else {}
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
    cache_config = CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    server = CustomerIntelligenceMCPServer(db_manager=db_manager, cache_manager=cache_manager)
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
