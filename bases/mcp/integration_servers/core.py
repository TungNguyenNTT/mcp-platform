"""
Integration Servers MCP Server
Provides comprehensive integration tools for third-party platform integrations.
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
from components.mcp.integration_servers.core import IntegrationServersService
from components.mcp.integration_servers.database import DatabaseManager, DatabaseConfig
from components.mcp.integration_servers.models import (
    EcommerceIntegrationRequest,
    PaymentIntegrationRequest,
    ShippingIntegrationRequest,
    DataSyncRequest,
    WebhookManagementRequest,
    IntegrationQueryRequest,
    IntegrationMetricsRequest,
    IntegrationAnalyticsRequest,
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


class IntegrationServersMCPServer:
    """Integration Servers MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Integration Servers MCP Server", db_manager: Optional[DatabaseManager] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.mcp = FastMCP(name)
        self.service = IntegrationServersService(db_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for integration servers."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def integrate_ecommerce_platforms(
            platform_name: str = Field(..., description="Name of the e-commerce platform (e.g., Shopify, WooCommerce)"),
            api_credentials: Dict[str, str] = Field(..., description="API credentials for the platform"),
            integration_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional integration configuration"),
            webhook_events: Optional[List[str]] = Field(default_factory=list, description="Webhook events to subscribe to"),
            sync_frequency_minutes: int = Field(60, description="Data synchronization frequency in minutes")
        ) -> Dict[str, Any]:
            """
            Integrate with major e-commerce platforms for seamless data synchronization.
            
            Returns comprehensive integration details including:
            - Platform connection status and configuration
            - API authentication and permissions
            - Webhook setup and event subscriptions
            - Data synchronization settings
            - Integration health and status
            """
            try:
                logger.info("Integrating e-commerce platform", platform_name=platform_name)
                
                request = EcommerceIntegrationRequest(
                    platform_name=platform_name,
                    api_credentials=api_credentials,
                    integration_config=integration_config,
                    webhook_events=webhook_events,
                    sync_frequency_minutes=sync_frequency_minutes
                )
                
                result = await self.service.integrate_ecommerce_platform(request)
                logger.info("E-commerce platform integrated successfully", platform_name=platform_name)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to integrate e-commerce platform", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to integrate e-commerce platform: {str(e)}")
        
        @self.mcp.tool()
        async def integrate_payment_processors(
            processor_name: str = Field(..., description="Name of the payment processor (e.g., Stripe, PayPal)"),
            api_credentials: Dict[str, str] = Field(..., description="API credentials for the processor"),
            integration_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional integration configuration"),
            webhook_events: Optional[List[str]] = Field(default_factory=list, description="Webhook events to subscribe to"),
            sync_frequency_minutes: int = Field(30, description="Data synchronization frequency in minutes")
        ) -> Dict[str, Any]:
            """
            Integrate with payment processing systems for transaction management.
            
            Returns comprehensive integration details including:
            - Payment processor connection and authentication
            - Transaction processing capabilities
            - Webhook setup for payment events
            - Security and compliance settings
            - Integration health and status
            """
            try:
                logger.info("Integrating payment processor", processor_name=processor_name)
                
                request = PaymentIntegrationRequest(
                    platform_name=processor_name,
                    api_credentials=api_credentials,
                    integration_config=integration_config,
                    webhook_events=webhook_events,
                    sync_frequency_minutes=sync_frequency_minutes
                )
                
                result = await self.service.integrate_payment_processor(request)
                logger.info("Payment processor integrated successfully", processor_name=processor_name)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to integrate payment processor", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to integrate payment processor: {str(e)}")
        
        @self.mcp.tool()
        async def integrate_shipping_providers(
            provider_name: str = Field(..., description="Name of the shipping provider (e.g., FedEx, UPS)"),
            api_credentials: Dict[str, str] = Field(..., description="API credentials for the provider"),
            integration_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional integration configuration"),
            webhook_events: Optional[List[str]] = Field(default_factory=list, description="Webhook events to subscribe to"),
            sync_frequency_minutes: int = Field(120, description="Data synchronization frequency in minutes")
        ) -> Dict[str, Any]:
            """
            Integrate with shipping and logistics providers for order fulfillment.
            
            Returns comprehensive integration details including:
            - Shipping provider connection and authentication
            - Shipping rate calculation capabilities
            - Tracking and delivery notifications
            - Label generation and printing
            - Integration health and status
            """
            try:
                logger.info("Integrating shipping provider", provider_name=provider_name)
                
                request = ShippingIntegrationRequest(
                    platform_name=provider_name,
                    api_credentials=api_credentials,
                    integration_config=integration_config,
                    webhook_events=webhook_events,
                    sync_frequency_minutes=sync_frequency_minutes
                )
                
                result = await self.service.integrate_shipping_provider(request)
                logger.info("Shipping provider integrated successfully", provider_name=provider_name)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to integrate shipping provider", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to integrate shipping provider: {str(e)}")
        
        @self.mcp.tool()
        async def sync_platform_data(
            platform_id: str = Field(..., description="ID of the integration platform to sync"),
            sync_type: str = Field("incremental", description="Type of sync (full, incremental)"),
            sync_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Sync configuration options"),
            force_sync: bool = Field(False, description="Force sync even if recent sync exists"),
            record_filters: Optional[Dict[str, Any]] = Field(None, description="Record filters for selective sync")
        ) -> Dict[str, Any]:
            """
            Synchronize data across integrated platforms for real-time updates.
            
            Returns sync operation details including:
            - Sync job status and progress
            - Records processed and failed counts
            - Sync duration and performance metrics
            - Error handling and retry information
            - Data validation results
            """
            try:
                logger.info("Starting platform data sync", platform_id=platform_id)
                
                from uuid import UUID
                request = DataSyncRequest(
                    platform_id=UUID(platform_id),
                    sync_type=sync_type,
                    sync_config=sync_config,
                    force_sync=force_sync,
                    record_filters=record_filters
                )
                
                result = await self.service.sync_platform_data(request)
                logger.info("Platform data sync initiated", job_id=str(result.job_id))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to sync platform data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync platform data: {str(e)}")
        
        @self.mcp.tool()
        async def manage_integration_webhooks(
            platform_id: str = Field(..., description="ID of the integration platform"),
            webhook_name: str = Field(..., description="Name of the webhook"),
            webhook_url: str = Field(..., description="Webhook endpoint URL"),
            webhook_events: List[str] = Field(..., description="List of webhook events to subscribe to"),
            webhook_secret: Optional[str] = Field(None, description="Webhook secret for validation"),
            is_active: bool = Field(True, description="Whether the webhook is active")
        ) -> Dict[str, Any]:
            """
            Manage webhook integrations and events for real-time notifications.
            
            Returns webhook management details including:
            - Webhook registration status
            - Event subscription configuration
            - Security and validation settings
            - Delivery status and monitoring
            - Error handling and retry logic
            """
            try:
                logger.info("Managing integration webhooks", platform_id=platform_id)
                
                from uuid import UUID
                request = WebhookManagementRequest(
                    platform_id=UUID(platform_id),
                    webhook_name=webhook_name,
                    webhook_url=webhook_url,
                    webhook_events=webhook_events,
                    webhook_secret=webhook_secret,
                    is_active=is_active
                )
                
                result = await self.service.manage_integration_webhooks(request)
                logger.info("Integration webhooks managed successfully", platform_id=platform_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to manage integration webhooks", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to manage integration webhooks: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_integration_data(
            query: str = Field(..., description="SQL query to execute on integration data"),
            platform_id: Optional[str] = Field(None, description="Filter by platform ID"),
            platform_type: Optional[str] = Field(None, description="Filter by platform type"),
            limit: int = Field(100, description="Maximum number of results to return"),
            offset: int = Field(0, description="Number of results to skip")
        ) -> Dict[str, Any]:
            """
            Execute direct database queries on integration data for custom analysis.
            
            Returns query results with:
            - Query execution metadata
            - Result data and row count
            - Performance metrics
            - Error information if any
            """
            try:
                logger.info("Executing integration data query", query=query[:100])
                
                from uuid import UUID
                request = IntegrationQueryRequest(
                    platform_id=UUID(platform_id) if platform_id else None,
                    platform_type=platform_type,
                    query=query,
                    limit=limit,
                    offset=offset
                )
                
                result = await self.service.query_integration_data(request)
                logger.info("Integration data query executed successfully", result_count=result.get("row_count", 0))
                return result
                
            except Exception as e:
                logger.error("Failed to execute integration data query", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute integration data query: {str(e)}")
        
        @self.mcp.tool()
        async def update_integration_config(
            platform_id: str = Field(..., description="ID of the integration platform"),
            config: Dict[str, Any] = Field(..., description="Configuration updates to apply")
        ) -> Dict[str, Any]:
            """
            Update integration configurations for platform settings.
            
            Returns update confirmation with:
            - Update status and validation results
            - Updated configuration details
            - Timestamp and version information
            - Error details if any
            """
            try:
                logger.info("Updating integration config", platform_id=platform_id)
                
                from uuid import UUID
                result = await self.service.update_integration_config(UUID(platform_id), config)
                logger.info("Integration config updated successfully", platform_id=platform_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to update integration config", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update integration config: {str(e)}")
        
        @self.mcp.tool()
        async def sync_integration_metrics(
            platform_id: Optional[str] = Field(None, description="Filter by platform ID")
        ) -> Dict[str, Any]:
            """
            Synchronize integration performance metrics for monitoring and analytics.
            
            Returns metrics synchronization details including:
            - Metrics collection status
            - Data points synchronized
            - Time range and aggregation level
            - Performance indicators
            """
            try:
                logger.info("Syncing integration metrics", platform_id=platform_id)
                
                from uuid import UUID
                result = await self.service.sync_integration_metrics(
                    UUID(platform_id) if platform_id else None
                )
                logger.info("Integration metrics synced successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to sync integration metrics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync integration metrics: {str(e)}")
        
        @self.mcp.tool()
        async def process_integration_analytics(
            analysis_type: str = Field(..., description="Type of analysis to perform"),
            start_date: str = Field(..., description="Start date for analysis (YYYY-MM-DD)"),
            end_date: str = Field(..., description="End date for analysis (YYYY-MM-DD)"),
            platform_id: Optional[str] = Field(None, description="Filter by platform ID"),
            analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration"),
            include_forecast: bool = Field(False, description="Include forecasting in analysis")
        ) -> Dict[str, Any]:
            """
            Process integration analytics and reporting for business insights.
            
            Returns analytics results including:
            - Analysis results and key metrics
            - Insights and recommendations
            - Forecast data (if requested)
            - Performance trends and patterns
            """
            try:
                logger.info("Processing integration analytics", analysis_type=analysis_type)
                
                from uuid import UUID
                from datetime import datetime
                
                request = IntegrationAnalyticsRequest(
                    platform_id=UUID(platform_id) if platform_id else None,
                    analysis_type=analysis_type,
                    start_date=datetime.fromisoformat(start_date),
                    end_date=datetime.fromisoformat(end_date),
                    analysis_config=analysis_config,
                    include_forecast=include_forecast
                )
                
                result = await self.service.process_integration_analytics(request)
                logger.info("Integration analytics processed successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to process integration analytics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to process integration analytics: {str(e)}")
    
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
                        db_health = await self.db_manager.health_check()
                        
                        if db_health.get("postgres", {}).get("response_time_ms", 0) > 100:
                            recommendations.append({
                                "area": "Database",
                                "issue": "Slow database response time",
                                "current_value": f"{db_health['postgres']['response_time_ms']:.1f}ms",
                                "recommendation": "Consider optimizing database queries or increasing connection pool size",
                                "priority": "high"
                            })
                        
                        if db_health.get("clickhouse", {}).get("response_time_ms", 0) > 200:
                            recommendations.append({
                                "area": "Analytics",
                                "issue": "Slow analytics queries",
                                "current_value": f"{db_health['clickhouse']['response_time_ms']:.1f}ms",
                                "recommendation": "Consider adding indexes or optimizing ClickHouse queries",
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
                        "name": "Integration Servers MCP Server",
                        "version": "1.0.0",
                        "uptime_seconds": 86400,  # Mock uptime
                        "status": health_status.get("overall_status", "unknown")
                    },
                    "components": health_status.get("components", {}),
                    "metrics": metrics_summary,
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
    
    server = IntegrationServersMCPServer(db_manager=db_manager)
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
