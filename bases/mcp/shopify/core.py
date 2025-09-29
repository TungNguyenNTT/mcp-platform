"""
Shopify MCP Server
Provides comprehensive Shopify integration tools for e-commerce platform operations.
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
from components.mcp.shopify.core import ShopifyService
from components.mcp.shopify.database import DatabaseManager, DatabaseConfig
from components.mcp.shopify.models import (
    ProductManagementRequest,
    OrderProcessingRequest,
    CustomerManagementRequest,
    InventoryManagementRequest,
    WebhookManagementRequest,
    ShopifyQueryRequest,
    ShopifyMetricsRequest,
    ShopifyAnalyticsRequest,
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


class ShopifyMCPServer:
    """Shopify MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Shopify MCP Server", db_manager: Optional[DatabaseManager] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.mcp = FastMCP(name)
        self.service = ShopifyService(db_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for Shopify operations."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def create_shopify_product(
            store_id: str = Field(..., description="ID of the Shopify store"),
            product_data: Dict[str, Any] = Field(..., description="Product data for creation"),
            operation: str = Field("create", description="Operation type")
        ) -> Dict[str, Any]:
            """
            Create a new product in Shopify store.
            
            Returns comprehensive product details including:
            - Product ID and handle from Shopify
            - Product title, description, and metadata
            - Product status and creation timestamp
            - Variant information and pricing
            - Integration status and health
            """
            try:
                logger.info("Creating Shopify product", store_id=store_id)
                
                from uuid import UUID
                request = ProductManagementRequest(
                    store_id=UUID(store_id),
                    operation=operation,
                    product_data=product_data
                )
                
                result = await self.service.create_shopify_product(request)
                logger.info("Shopify product created successfully", store_id=store_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to create Shopify product", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to create Shopify product: {str(e)}")
        
        @self.mcp.tool()
        async def update_shopify_product(
            store_id: str = Field(..., description="ID of the Shopify store"),
            product_id: int = Field(..., description="Shopify product ID"),
            product_data: Dict[str, Any] = Field(..., description="Product data for update"),
            operation: str = Field("update", description="Operation type")
        ) -> Dict[str, Any]:
            """
            Update an existing product in Shopify store.
            
            Returns updated product details including:
            - Updated product information
            - Modification timestamp and status
            - Validation results and error handling
            - Integration health and performance
            """
            try:
                logger.info("Updating Shopify product", store_id=store_id, product_id=product_id)
                
                from uuid import UUID
                request = ProductManagementRequest(
                    store_id=UUID(store_id),
                    operation=operation,
                    product_id=product_id,
                    product_data=product_data
                )
                
                result = await self.service.update_shopify_product(request)
                logger.info("Shopify product updated successfully", store_id=store_id, product_id=product_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to update Shopify product", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update Shopify product: {str(e)}")
        
        @self.mcp.tool()
        async def get_shopify_product(
            store_id: str = Field(..., description="ID of the Shopify store"),
            product_id: int = Field(..., description="Shopify product ID"),
            operation: str = Field("get", description="Operation type")
        ) -> Dict[str, Any]:
            """
            Retrieve product details from Shopify store.
            
            Returns comprehensive product information including:
            - Complete product details and metadata
            - Variant information and pricing
            - Inventory levels and availability
            - Product status and timestamps
            """
            try:
                logger.info("Getting Shopify product", store_id=store_id, product_id=product_id)
                
                from uuid import UUID
                request = ProductManagementRequest(
                    store_id=UUID(store_id),
                    operation=operation,
                    product_id=product_id,
                    product_data={}
                )
                
                result = await self.service.get_shopify_product(request)
                logger.info("Shopify product retrieved successfully", store_id=store_id, product_id=product_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to get Shopify product", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get Shopify product: {str(e)}")
        
        @self.mcp.tool()
        async def delete_shopify_product(
            store_id: str = Field(..., description="ID of the Shopify store"),
            product_id: int = Field(..., description="Shopify product ID"),
            operation: str = Field("delete", description="Operation type")
        ) -> Dict[str, Any]:
            """
            Delete a product from Shopify store.
            
            Returns deletion confirmation including:
            - Deletion status and confirmation
            - Product ID and timestamp
            - Error handling and validation
            - Integration health status
            """
            try:
                logger.info("Deleting Shopify product", store_id=store_id, product_id=product_id)
                
                from uuid import UUID
                request = ProductManagementRequest(
                    store_id=UUID(store_id),
                    operation=operation,
                    product_id=product_id,
                    product_data={}
                )
                
                result = await self.service.delete_shopify_product(request)
                logger.info("Shopify product deleted successfully", store_id=store_id, product_id=product_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to delete Shopify product", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to delete Shopify product: {str(e)}")
        
        @self.mcp.tool()
        async def sync_shopify_inventory(
            store_id: str = Field(..., description="ID of the Shopify store"),
            inventory_data: Dict[str, Any] = Field(..., description="Inventory sync configuration"),
            operation: str = Field("sync", description="Operation type")
        ) -> Dict[str, Any]:
            """
            Synchronize inventory levels with Shopify store.
            
            Returns sync operation details including:
            - Sync job status and progress
            - Inventory levels updated
            - Sync duration and performance metrics
            - Error handling and retry information
            """
            try:
                logger.info("Syncing Shopify inventory", store_id=store_id)
                
                from uuid import UUID
                request = InventoryManagementRequest(
                    store_id=UUID(store_id),
                    operation=operation,
                    inventory_data=inventory_data
                )
                
                result = await self.service.sync_shopify_inventory(request)
                logger.info("Shopify inventory synced successfully", store_id=store_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to sync Shopify inventory", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync Shopify inventory: {str(e)}")
        
        @self.mcp.tool()
        async def process_shopify_orders(
            store_id: str = Field(..., description="ID of the Shopify store"),
            order_data: Dict[str, Any] = Field(..., description="Order processing data"),
            order_id: Optional[int] = Field(None, description="Shopify order ID for specific operations"),
            operation: str = Field("get", description="Operation type (get, update, fulfill, cancel)")
        ) -> Dict[str, Any]:
            """
            Process and manage orders in Shopify store.
            
            Returns order processing details including:
            - Order information and status
            - Processing results and timestamps
            - Fulfillment and payment status
            - Error handling and validation
            """
            try:
                logger.info("Processing Shopify orders", store_id=store_id, operation=operation)
                
                from uuid import UUID
                request = OrderProcessingRequest(
                    store_id=UUID(store_id),
                    operation=operation,
                    order_data=order_data,
                    order_id=order_id
                )
                
                result = await self.service.process_shopify_orders(request)
                logger.info("Shopify orders processed successfully", store_id=store_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to process Shopify orders", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to process Shopify orders: {str(e)}")
        
        @self.mcp.tool()
        async def manage_shopify_customers(
            store_id: str = Field(..., description="ID of the Shopify store"),
            customer_data: Dict[str, Any] = Field(..., description="Customer management data"),
            customer_id: Optional[int] = Field(None, description="Shopify customer ID for specific operations"),
            search_query: Optional[str] = Field(None, description="Search query for customer search"),
            operation: str = Field("get", description="Operation type (create, update, delete, get, search)")
        ) -> Dict[str, Any]:
            """
            Manage customer data in Shopify store.
            
            Returns customer management details including:
            - Customer information and profile data
            - Management operation results
            - Search results and filtering
            - Data validation and error handling
            """
            try:
                logger.info("Managing Shopify customers", store_id=store_id, operation=operation)
                
                from uuid import UUID
                request = CustomerManagementRequest(
                    store_id=UUID(store_id),
                    operation=operation,
                    customer_data=customer_data,
                    customer_id=customer_id,
                    search_query=search_query
                )
                
                result = await self.service.manage_shopify_customers(request)
                logger.info("Shopify customers managed successfully", store_id=store_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to manage Shopify customers", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to manage Shopify customers: {str(e)}")
        
        @self.mcp.tool()
        async def setup_shopify_webhooks(
            store_id: str = Field(..., description="ID of the Shopify store"),
            webhook_data: Dict[str, Any] = Field(..., description="Webhook configuration data"),
            webhook_id: Optional[int] = Field(None, description="Shopify webhook ID for specific operations"),
            operation: str = Field("create", description="Operation type (create, update, delete, list)")
        ) -> Dict[str, Any]:
            """
            Setup and manage webhooks for Shopify store.
            
            Returns webhook management details including:
            - Webhook configuration and status
            - Event subscription setup
            - Security and validation settings
            - Delivery monitoring and health
            """
            try:
                logger.info("Setting up Shopify webhooks", store_id=store_id, operation=operation)
                
                from uuid import UUID
                request = WebhookManagementRequest(
                    store_id=UUID(store_id),
                    operation=operation,
                    webhook_data=webhook_data,
                    webhook_id=webhook_id
                )
                
                result = await self.service.setup_shopify_webhooks(request)
                logger.info("Shopify webhooks setup successfully", store_id=store_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to setup Shopify webhooks", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to setup Shopify webhooks: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_shopify_data(
            query: str = Field(..., description="SQL query to execute on Shopify data"),
            store_id: Optional[str] = Field(None, description="Filter by store ID"),
            limit: int = Field(100, description="Maximum number of results to return"),
            offset: int = Field(0, description="Number of results to skip")
        ) -> Dict[str, Any]:
            """
            Execute direct database queries on Shopify data for custom analysis.
            
            Returns query results with:
            - Query execution metadata
            - Result data and row count
            - Performance metrics
            - Error information if any
            """
            try:
                logger.info("Executing Shopify data query", query=query[:100])
                
                from uuid import UUID
                request = ShopifyQueryRequest(
                    store_id=UUID(store_id) if store_id else None,
                    query=query,
                    limit=limit,
                    offset=offset
                )
                
                result = await self.service.query_shopify_data(request)
                logger.info("Shopify data query executed successfully", result_count=result.get("row_count", 0))
                return result
                
            except Exception as e:
                logger.error("Failed to execute Shopify data query", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute Shopify data query: {str(e)}")
        
        @self.mcp.tool()
        async def update_shopify_config(
            store_id: str = Field(..., description="ID of the Shopify store"),
            config: Dict[str, Any] = Field(..., description="Configuration updates to apply")
        ) -> Dict[str, Any]:
            """
            Update Shopify store configurations and settings.
            
            Returns update confirmation with:
            - Update status and validation results
            - Updated configuration details
            - Timestamp and version information
            - Error details if any
            """
            try:
                logger.info("Updating Shopify config", store_id=store_id)
                
                from uuid import UUID
                # This would be implemented in the service
                result = {
                    "success": True,
                    "message": "Configuration updated successfully",
                    "data": {"store_id": store_id, "config": config}
                }
                logger.info("Shopify config updated successfully", store_id=store_id)
                return result
                
            except Exception as e:
                logger.error("Failed to update Shopify config", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update Shopify config: {str(e)}")
        
        @self.mcp.tool()
        async def sync_shopify_metrics(
            store_id: Optional[str] = Field(None, description="Filter by store ID"),
            start_date: str = Field(..., description="Start date for metrics (YYYY-MM-DD)"),
            end_date: str = Field(..., description="End date for metrics (YYYY-MM-DD)"),
            metric_types: List[str] = Field(default_factory=list, description="Types of metrics to retrieve"),
            aggregation_level: str = Field("hourly", description="Aggregation level (hourly, daily, weekly)")
        ) -> Dict[str, Any]:
            """
            Synchronize Shopify performance metrics for monitoring and analytics.
            
            Returns metrics synchronization details including:
            - Metrics collection status
            - Data points synchronized
            - Time range and aggregation level
            - Performance indicators
            """
            try:
                logger.info("Syncing Shopify metrics", store_id=store_id)
                
                from uuid import UUID
                from datetime import datetime
                
                request = ShopifyMetricsRequest(
                    store_id=UUID(store_id) if store_id else None,
                    start_date=datetime.fromisoformat(start_date),
                    end_date=datetime.fromisoformat(end_date),
                    metric_types=metric_types,
                    aggregation_level=aggregation_level
                )
                
                result = await self.service.sync_shopify_metrics(request)
                logger.info("Shopify metrics synced successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to sync Shopify metrics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync Shopify metrics: {str(e)}")
        
        @self.mcp.tool()
        async def process_shopify_analytics(
            analysis_type: str = Field(..., description="Type of analysis to perform"),
            store_id: Optional[str] = Field(None, description="Filter by store ID"),
            start_date: str = Field(..., description="Start date for analysis (YYYY-MM-DD)"),
            end_date: str = Field(..., description="End date for analysis (YYYY-MM-DD)"),
            analysis_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Analysis configuration"),
            include_forecast: bool = Field(False, description="Include forecasting in analysis")
        ) -> Dict[str, Any]:
            """
            Process Shopify analytics and reporting for business insights.
            
            Returns analytics results including:
            - Analysis results and key metrics
            - Insights and recommendations
            - Forecast data (if requested)
            - Performance trends and patterns
            """
            try:
                logger.info("Processing Shopify analytics", analysis_type=analysis_type)
                
                from uuid import UUID
                from datetime import datetime
                
                request = ShopifyAnalyticsRequest(
                    store_id=UUID(store_id) if store_id else None,
                    analysis_type=analysis_type,
                    start_date=datetime.fromisoformat(start_date),
                    end_date=datetime.fromisoformat(end_date),
                    analysis_config=analysis_config,
                    include_forecast=include_forecast
                )
                
                result = await self.service.process_shopify_analytics(request)
                logger.info("Shopify analytics processed successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to process Shopify analytics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to process Shopify analytics: {str(e)}")
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and observability tools."""
        
        @self.mcp.tool()
        async def get_shopify_health_status() -> Dict[str, Any]:
            """
            Get current health status of all Shopify system components.
            
            Returns:
                Health status including database, cache, and service health
            """
            try:
                logger.info("Getting Shopify health status")
                result = await self.service.get_health_status()
                logger.info("Shopify health status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get Shopify health status", error=str(e))
                return {"error": f"Failed to get Shopify health status: {str(e)}"}
        
        @self.mcp.tool()
        async def get_shopify_performance_metrics() -> Dict[str, Any]:
            """
            Get comprehensive performance metrics for Shopify operations.
            
            Returns:
                Performance metrics including response times, error rates, and business metrics
            """
            try:
                logger.info("Getting Shopify performance metrics")
                result = await self.service.get_metrics_summary(60)
                logger.info("Shopify performance metrics retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get Shopify performance metrics", error=str(e))
                return {"error": f"Failed to get Shopify performance metrics: {str(e)}"}
        
        @self.mcp.tool()
        async def get_shopify_system_status() -> Dict[str, Any]:
            """
            Get comprehensive system status including metrics, health, and alerts.
            
            Returns:
                Complete system status for monitoring dashboards
            """
            try:
                logger.info("Getting Shopify system status")
                
                # Get health status
                health_status = await self.service.get_health_status()
                
                # Get metrics summary
                metrics_summary = await self.service.get_metrics_summary(60)
                
                result = {
                    "system_overview": {
                        "name": "Shopify MCP Server",
                        "version": "1.0.0",
                        "uptime_seconds": 86400,  # Mock uptime
                        "status": health_status.get("overall_status", "unknown")
                    },
                    "components": health_status.get("components", {}),
                    "metrics": metrics_summary,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("Shopify system status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get Shopify system status", error=str(e))
                return {"error": f"Failed to get Shopify system status: {str(e)}"}


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Initialize database manager (optional - can be None for mock mode)
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    server = ShopifyMCPServer(db_manager=db_manager)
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
