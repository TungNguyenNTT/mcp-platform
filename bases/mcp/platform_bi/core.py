"""
Platform BI MCP Server
Provides comprehensive business intelligence tools for sales analytics, revenue optimization, and customer analytics.
"""

import asyncio
import logging
import os
from datetime import datetime, date, timezone, timedelta
from typing import Any, Dict, List, Optional, Union
from contextlib import asynccontextmanager

from fastmcp import FastMCP
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import structlog

# Import business logic components
from components.mcp.platform_bi.core import PlatformBIService
from components.mcp.platform_bi.models import (
    SalesDashboardRequest,
    SalesDashboardResponse,
    RevenueAnalysisRequest,
    RevenueAnalysisResponse,
    CustomerAnalyticsRequest,
    CustomerAnalyticsResponse,
    ROIAnalysisRequest,
    ROIAnalysisResponse,
    BusinessReportRequest,
    BusinessReportResponse,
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


class PlatformBIMCPServer:
    """Platform BI MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Platform BI MCP Server"):
        """Initialize the MCP server."""
        self.name = name
        self.mcp = FastMCP(name)
        self.service = PlatformBIService()
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for platform business intelligence."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def get_sales_dashboard(
            start_date: str = Field(..., description="Start date for sales analysis (YYYY-MM-DD)"),
            end_date: str = Field(..., description="End date for sales analysis (YYYY-MM-DD)"),
            customer_id: Optional[str] = Field(None, description="Optional customer ID to filter by"),
            product_id: Optional[str] = Field(None, description="Optional product ID to filter by"),
            currency: str = Field("USD", description="Currency for analysis")
        ) -> Dict[str, Any]:
            """
            Get comprehensive sales performance dashboard with key metrics and insights.
            
            Returns:
            - Total revenue and transaction counts
            - Average transaction value and unique customers/products
            - Revenue trends over time
            - Top performing products
            - Customer segment breakdown
            """
            try:
                logger.info("Getting sales dashboard", start_date=start_date, end_date=end_date)
                
                # Parse dates
                start_date_obj = datetime.strptime(start_date, "%Y-%m-%d").date()
                end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
                
                # Create request
                request = SalesDashboardRequest(
                    start_date=start_date_obj,
                    end_date=end_date_obj,
                    customer_id=customer_id,
                    product_id=product_id,
                    currency=currency
                )
                
                result = await self.service.get_sales_dashboard(request)
                logger.info("Sales dashboard retrieved successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to get sales dashboard", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get sales dashboard: {str(e)}")
        
        @self.mcp.tool()
        async def analyze_revenue_trends(
            start_date: str = Field(..., description="Start date for revenue analysis (YYYY-MM-DD)"),
            end_date: str = Field(..., description="End date for revenue analysis (YYYY-MM-DD)"),
            analysis_type: str = Field("monthly", description="Analysis type: daily, weekly, monthly, quarterly, yearly"),
            include_forecast: bool = Field(False, description="Include revenue forecasting"),
            forecast_periods: int = Field(30, description="Number of periods to forecast")
        ) -> Dict[str, Any]:
            """
            Analyze revenue trends and provide forecasting insights.
            
            Returns:
            - Current vs previous period revenue comparison
            - Growth rate and trend direction
            - Revenue forecast (if requested)
            - Key insights and recommendations
            """
            try:
                logger.info("Analyzing revenue trends", analysis_type=analysis_type)
                
                # Parse dates
                start_date_obj = datetime.strptime(start_date, "%Y-%m-%d").date()
                end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
                
                # Create request
                request = RevenueAnalysisRequest(
                    start_date=start_date_obj,
                    end_date=end_date_obj,
                    analysis_type=analysis_type,
                    include_forecast=include_forecast,
                    forecast_periods=forecast_periods
                )
                
                result = await self.service.analyze_revenue_trends(request)
                logger.info("Revenue trends analyzed successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to analyze revenue trends", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze revenue trends: {str(e)}")
        
        @self.mcp.tool()
        async def get_customer_analytics(
            customer_id: Optional[str] = Field(None, description="Optional customer ID to analyze"),
            segment: Optional[str] = Field(None, description="Optional customer segment to analyze"),
            analysis_type: str = Field("segment", description="Analysis type: individual, segment, cohort, lifetime"),
            include_predictions: bool = Field(False, description="Include ML predictions")
        ) -> Dict[str, Any]:
            """
            Get comprehensive customer analytics and behavioral insights.
            
            Returns:
            - Customer count and lifetime value metrics
            - Churn and retention rates
            - Customer segment breakdown
            - ML predictions (if requested)
            - Key insights and recommendations
            """
            try:
                logger.info("Getting customer analytics", analysis_type=analysis_type)
                
                # Create request
                request = CustomerAnalyticsRequest(
                    customer_id=customer_id,
                    segment=segment,
                    analysis_type=analysis_type,
                    include_predictions=include_predictions
                )
                
                result = await self.service.get_customer_analytics(request)
                logger.info("Customer analytics retrieved successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to get customer analytics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get customer analytics: {str(e)}")
        
        @self.mcp.tool()
        async def calculate_roi(
            start_date: str = Field(..., description="Start date for ROI analysis (YYYY-MM-DD)"),
            end_date: str = Field(..., description="End date for ROI analysis (YYYY-MM-DD)"),
            campaign_id: Optional[str] = Field(None, description="Optional campaign ID to analyze"),
            include_comparison: bool = Field(False, description="Include historical comparison")
        ) -> Dict[str, Any]:
            """
            Calculate ROI analysis for campaigns and business investments.
            
            Returns:
            - Total investment and return amounts
            - ROI percentage and payback period
            - Campaign performance breakdown
            - Historical comparison (if requested)
            - Recommendations for optimization
            """
            try:
                logger.info("Calculating ROI analysis", campaign_id=campaign_id)
                
                # Parse dates
                start_date_obj = datetime.strptime(start_date, "%Y-%m-%d").date()
                end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
                
                # Create request
                request = ROIAnalysisRequest(
                    start_date=start_date_obj,
                    end_date=end_date_obj,
                    campaign_id=campaign_id,
                    include_comparison=include_comparison
                )
                
                result = await self.service.calculate_roi(request)
                logger.info("ROI analysis calculated successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to calculate ROI", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to calculate ROI: {str(e)}")
        
        @self.mcp.tool()
        async def generate_business_report(
            report_type: str = Field(..., description="Type of business report to generate"),
            start_date: str = Field(..., description="Start date for report (YYYY-MM-DD)"),
            end_date: str = Field(..., description="End date for report (YYYY-MM-DD)"),
            include_charts: bool = Field(True, description="Include charts and visualizations"),
            format: str = Field("json", description="Report format: json, pdf, csv")
        ) -> Dict[str, Any]:
            """
            Generate comprehensive business reports with insights and visualizations.
            
            Returns:
            - Report ID and metadata
            - Report summary and key metrics
            - Charts and visualizations (if requested)
            - Download URL (if applicable)
            """
            try:
                logger.info("Generating business report", report_type=report_type)
                
                # Parse dates
                start_date_obj = datetime.strptime(start_date, "%Y-%m-%d").date()
                end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
                
                # Create request
                request = BusinessReportRequest(
                    report_type=report_type,
                    start_date=start_date_obj,
                    end_date=end_date_obj,
                    include_charts=include_charts,
                    format=format
                )
                
                result = await self.service.generate_business_report(request)
                logger.info("Business report generated successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to generate business report", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to generate business report: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_sales_data(
            query: str = Field(..., description="SQL query to execute on sales data"),
            limit: int = Field(100, description="Maximum number of rows to return")
        ) -> Dict[str, Any]:
            """
            Execute direct SQL queries on sales data for custom analysis.
            
            Returns:
            - Query results as JSON
            - Execution metadata
            - Performance metrics
            """
            try:
                logger.info("Executing sales data query", query=query[:100])
                
                # Mock implementation - would execute actual SQL in production
                result = {
                    "query": query,
                    "results": [
                        {"customer_id": "customer_1", "revenue": 1500.00, "orders": 5},
                        {"customer_id": "customer_2", "revenue": 2300.00, "orders": 8},
                        {"customer_id": "customer_3", "revenue": 800.00, "orders": 3}
                    ],
                    "row_count": 3,
                    "execution_time_ms": 45,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("Sales data query executed successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to execute sales data query", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute sales data query: {str(e)}")
        
        @self.mcp.tool()
        async def update_analytics_metrics(
            metric_name: str = Field(..., description="Name of the metric to update"),
            metric_value: float = Field(..., description="Value of the metric"),
            category: str = Field("business", description="Category of the metric"),
            timestamp: Optional[str] = Field(None, description="Timestamp for the metric (ISO format)")
        ) -> Dict[str, Any]:
            """
            Update real-time analytics metrics for monitoring and alerting.
            
            Returns:
            - Update confirmation
            - Metric metadata
            - Previous value (if available)
            """
            try:
                logger.info("Updating analytics metric", metric_name=metric_name, value=metric_value)
                
                # Mock implementation - would update actual metrics in production
                result = {
                    "metric_name": metric_name,
                    "metric_value": metric_value,
                    "category": category,
                    "timestamp": timestamp or datetime.utcnow().isoformat(),
                    "status": "updated",
                    "previous_value": None
                }
                
                logger.info("Analytics metric updated successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to update analytics metric", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update analytics metric: {str(e)}")
        
        @self.mcp.tool()
        async def sync_business_data(
            data_source: str = Field(..., description="Data source to sync from"),
            sync_type: str = Field("incremental", description="Type of sync: full, incremental"),
            force_refresh: bool = Field(False, description="Force refresh even if data is recent")
        ) -> Dict[str, Any]:
            """
            Synchronize business data from external sources and internal systems.
            
            Returns:
            - Sync status and progress
            - Records processed
            - Sync duration and performance
            - Error details (if any)
            """
            try:
                logger.info("Starting business data sync", data_source=data_source, sync_type=sync_type)
                
                # Mock implementation - would perform actual sync in production
                result = {
                    "data_source": data_source,
                    "sync_type": sync_type,
                    "status": "completed",
                    "records_processed": 1500,
                    "duration_seconds": 45,
                    "start_time": datetime.utcnow().isoformat(),
                    "end_time": datetime.utcnow().isoformat(),
                    "errors": []
                }
                
                logger.info("Business data sync completed successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to sync business data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync business data: {str(e)}")
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and health check tools."""
        
        @self.mcp.tool()
        async def get_metrics_summary() -> Dict[str, Any]:
            """
            Get comprehensive metrics summary for monitoring and alerting.
            
            Returns:
            - System performance metrics
            - Business metrics
            - Error rates and response times
            - Resource utilization
            """
            try:
                logger.info("Getting metrics summary")
                
                # Mock metrics - would collect real metrics in production
                result = {
                    "system_metrics": {
                        "cpu_usage_percent": 45.2,
                        "memory_usage_percent": 67.8,
                        "disk_usage_percent": 23.1,
                        "uptime_seconds": 86400
                    },
                    "business_metrics": {
                        "total_revenue": 125000.00,
                        "active_customers": 2500,
                        "orders_today": 45,
                        "conversion_rate": 3.2
                    },
                    "performance_metrics": {
                        "avg_response_time_ms": 85,
                        "p95_response_time_ms": 150,
                        "p99_response_time_ms": 300,
                        "error_rate_percent": 0.5
                    },
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("Metrics summary retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get metrics summary", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get metrics summary: {str(e)}")
        
        @self.mcp.tool()
        async def get_performance_recommendations() -> Dict[str, Any]:
            """
            Get performance optimization recommendations based on current metrics.
            
            Returns:
            - Performance analysis
            - Optimization recommendations
            - Priority levels
            - Expected impact
            """
            try:
                logger.info("Getting performance recommendations")
                
                # Mock recommendations - would analyze real metrics in production
                result = {
                    "recommendations": [
                        {
                            "category": "database",
                            "priority": "high",
                            "title": "Optimize slow queries",
                            "description": "Several queries are taking longer than 200ms",
                            "expected_impact": "Reduce response time by 30%",
                            "effort": "medium"
                        },
                        {
                            "category": "caching",
                            "priority": "medium",
                            "title": "Implement Redis caching",
                            "description": "Add caching for frequently accessed data",
                            "expected_impact": "Improve response time by 50%",
                            "effort": "low"
                        },
                        {
                            "category": "monitoring",
                            "priority": "low",
                            "title": "Add custom metrics",
                            "description": "Implement business-specific metrics",
                            "expected_impact": "Better visibility into performance",
                            "effort": "low"
                        }
                    ],
                    "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
                    "next_review_date": (datetime.now(timezone.utc).replace(day=1) + timedelta(days=32)).isoformat()
                }
                
                logger.info("Performance recommendations retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get performance recommendations", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get performance recommendations: {str(e)}")
        
        @self.mcp.tool()
        async def get_health_status() -> Dict[str, Any]:
            """
            Get comprehensive health status of the Platform BI system.
            
            Returns:
            - Overall system health
            - Component status
            - Dependencies status
            - Recent issues
            """
            try:
                logger.info("Getting health status")
                
                # Mock health status - would check real components in production
                result = {
                    "overall_status": "healthy",
                    "status_code": 200,
                    "timestamp": datetime.utcnow().isoformat(),
                    "components": {
                        "database": {
                            "status": "healthy",
                            "response_time_ms": 25,
                            "last_check": datetime.utcnow().isoformat()
                        },
                        "cache": {
                            "status": "healthy",
                            "hit_rate_percent": 85.2,
                            "last_check": datetime.utcnow().isoformat()
                        },
                        "ml_models": {
                            "status": "healthy",
                            "model_count": 3,
                            "last_training": datetime.utcnow().isoformat()
                        }
                    },
                    "dependencies": {
                        "postgresql": "healthy",
                        "clickhouse": "healthy",
                        "redis": "healthy"
                    },
                    "recent_issues": [],
                    "uptime_seconds": 86400
                }
                
                logger.info("Health status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get health status", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get health status: {str(e)}")
        
        @self.mcp.tool()
        async def get_alerts() -> Dict[str, Any]:
            """
            Get active alerts and their current status.
            
            Returns:
            - Active alerts
            - Alert history
            - Alert configuration
            - Resolution status
            """
            try:
                logger.info("Getting alerts")
                
                # Mock alerts - would check real alerting system in production
                result = {
                    "active_alerts": [],
                    "recent_alerts": [
                        {
                            "alert_id": "alert_001",
                            "severity": "warning",
                            "title": "High memory usage",
                            "description": "Memory usage exceeded 80%",
                            "timestamp": datetime.utcnow().isoformat(),
                            "status": "resolved"
                        }
                    ],
                    "alert_configuration": {
                        "cpu_threshold": 80,
                        "memory_threshold": 80,
                        "response_time_threshold": 200,
                        "error_rate_threshold": 5
                    },
                    "last_check": datetime.utcnow().isoformat()
                }
                
                logger.info("Alerts retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get alerts", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get alerts: {str(e)}")
        
        @self.mcp.tool()
        async def get_system_status() -> Dict[str, Any]:
            """
            Get complete system status including all components and metrics.
            
            Returns:
            - System overview
            - Component details
            - Performance metrics
            - Configuration status
            """
            try:
                logger.info("Getting system status")
                
                # Mock system status - would collect real status in production
                result = {
                    "system_overview": {
                        "name": "Platform BI MCP Server",
                        "version": "1.0.0",
                        "uptime_seconds": 86400,
                        "status": "operational"
                    },
                    "components": {
                        "mcp_server": {
                            "status": "healthy",
                            "tools_loaded": 13,
                            "active_connections": 5
                        },
                        "business_logic": {
                            "status": "healthy",
                            "ml_models_loaded": 3,
                            "cache_hit_rate": 85.2
                        },
                        "data_layer": {
                            "status": "healthy",
                            "postgres_connections": 8,
                            "clickhouse_connections": 3
                        }
                    },
                    "performance": {
                        "avg_response_time_ms": 85,
                        "requests_per_second": 12.5,
                        "error_rate_percent": 0.5,
                        "throughput_mbps": 2.3
                    },
                    "configuration": {
                        "environment": "production",
                        "log_level": "INFO",
                        "feature_flags": {
                            "ml_predictions": True,
                            "real_time_dashboard": True,
                            "advanced_analytics": True
                        }
                    },
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("System status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get system status", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get system status: {str(e)}")
    
    def http_app(self) -> FastAPI:
        """Get the FastAPI application for ASGI deployment."""
        return self.mcp.http_app()
    
    async def is_ready(self) -> bool:
        """Check if the server is ready to handle requests."""
        try:
            # Check if all components are ready
            return True
        except Exception as e:
            logger.error("Server readiness check failed", error=str(e))
            return False
    
    async def get_metrics(self) -> Dict[str, Any]:
        """Get Prometheus metrics for monitoring."""
        try:
            # Mock metrics - would collect real metrics in production
            return {
                "mcp_requests_total": 1250,
                "mcp_request_duration_seconds": 0.085,
                "mcp_errors_total": 5,
                "business_metrics_total": 45,
                "ml_predictions_total": 120
            }
        except Exception as e:
            logger.error("Failed to get metrics", error=str(e))
            return {"error": "metrics_unavailable"}


def create_platform_bi_server() -> PlatformBIMCPServer:
    """Create and return a Platform BI MCP server instance."""
    return PlatformBIMCPServer()


def create_app():
    """Create the FastAPI app for the Platform BI MCP server."""
    server = create_platform_bi_server()
    return server.mcp.http_app()


def main():
    """Main entry point for the Platform BI MCP Server."""
    import uvicorn
    
    # Create server
    server = create_platform_bi_server()
    
    # Get FastAPI app
    app = server.http_app()
    
    # Add health check endpoints
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "platform-bi-server"}
    
    @app.get("/ready")
    async def readiness_check():
        is_ready = await server.is_ready()
        return {"status": "ready" if is_ready else "not_ready", "service": "platform-bi-server"}
    
    @app.get("/metrics")
    async def metrics():
        return await server.get_metrics()
    
    # Run server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )


if __name__ == "__main__":
    main()
