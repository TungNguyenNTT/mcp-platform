"""
Operational Support MCP Server
Provides comprehensive operational support tools for logistics, inventory management, and fulfillment.
"""

import asyncio
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from fastmcp import FastMCP
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import structlog

# Import business logic components
from components.mcp.operational_support.core import OperationalSupportService
from components.mcp.operational_support.models import (
    InventoryStatusResponse,
    LogisticsOptimizationResponse,
    SupplierPerformanceResponse,
    OrderFulfillmentResponse,
    QualityControlResponse,
    InventoryUpdate,
    SupplierUpdate,
    OrderUpdate,
    QualityUpdate,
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


class OperationalSupportMCPServer:
    """Operational Support MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Operational Support MCP Server", db_manager: Optional[Any] = None, cache_manager: Optional[Any] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        self.service = OperationalSupportService(db_manager, cache_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for operational support."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def get_inventory_status(
            product_ids: Optional[List[str]] = Field(None, description="Optional list of product IDs to filter by"),
            supplier_ids: Optional[List[str]] = Field(None, description="Optional list of supplier IDs to filter by"),
            include_alerts: bool = Field(True, description="Whether to include inventory alerts")
        ) -> Dict[str, Any]:
            """
            Get comprehensive inventory status with alerts and optimization recommendations.
            
            Returns inventory status including:
            - Current inventory levels and availability
            - Low stock and out-of-stock alerts
            - Reorder recommendations
            - Total inventory value and metrics
            - Supplier performance insights
            """
            try:
                logger.info("Getting inventory status", 
                           product_count=len(product_ids) if product_ids else None,
                           include_alerts=include_alerts)
                
                # Convert string UUIDs to UUID objects
                supplier_uuids = None
                if supplier_ids:
                    supplier_uuids = [UUID(sid) for sid in supplier_ids]
                
                result = await self.service.get_inventory_status(
                    product_ids=product_ids,
                    supplier_ids=supplier_uuids,
                    include_alerts=include_alerts
                )
                
                logger.info("Inventory status retrieved successfully", 
                           total_items=result.total_items, low_stock=result.low_stock_items)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to get inventory status", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get inventory status: {str(e)}")
        
        @self.mcp.tool()
        async def optimize_logistics(
            origin_country: str = Field(..., description="Origin country code"),
            destination_country: str = Field(..., description="Destination country code"),
            weight_kg: float = Field(..., description="Package weight in kilograms"),
            volume_cubic_meters: float = Field(..., description="Package volume in cubic meters"),
            priority: str = Field("standard", description="Shipping priority: standard, express, urgent")
        ) -> Dict[str, Any]:
            """
            Optimize logistics routes and shipping methods for cost and time efficiency.
            
            Returns logistics optimization including:
            - Recommended shipping methods and routes
            - Cost analysis and potential savings
            - Delivery time estimates
            - Alternative options and trade-offs
            - Confidence scores and reliability metrics
            """
            try:
                logger.info("Optimizing logistics", 
                           origin=origin_country, destination=destination_country,
                           weight=weight_kg, priority=priority)
                
                result = await self.service.optimize_logistics(
                    origin_country=origin_country,
                    destination_country=destination_country,
                    weight_kg=weight_kg,
                    volume_cubic_meters=volume_cubic_meters,
                    priority=priority
                )
                
                logger.info("Logistics optimization completed successfully", 
                           optimizations=result.total_optimizations)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to optimize logistics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to optimize logistics: {str(e)}")
        
        @self.mcp.tool()
        async def manage_suppliers(
            supplier_ids: Optional[List[str]] = Field(None, description="Optional list of supplier IDs to filter by"),
            include_performance: bool = Field(True, description="Whether to include performance metrics"),
            min_performance_rating: Optional[float] = Field(None, description="Minimum performance rating filter")
        ) -> Dict[str, Any]:
            """
            Manage supplier relationships and performance tracking.
            
            Returns supplier management data including:
            - Supplier performance metrics and ratings
            - On-time delivery and quality scores
            - Cost efficiency and lead time analysis
            - Top performers and underperformers
            - Recommendations for supplier optimization
            """
            try:
                logger.info("Managing suppliers", 
                           supplier_count=len(supplier_ids) if supplier_ids else None,
                           include_performance=include_performance)
                
                # Convert string UUIDs to UUID objects
                supplier_uuids = None
                if supplier_ids:
                    supplier_uuids = [UUID(sid) for sid in supplier_ids]
                
                result = await self.service.manage_suppliers(
                    supplier_ids=supplier_uuids,
                    include_performance=include_performance,
                    min_performance_rating=min_performance_rating
                )
                
                logger.info("Supplier management completed successfully", 
                           total_suppliers=result.total_suppliers)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to manage suppliers", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to manage suppliers: {str(e)}")
        
        @self.mcp.tool()
        async def process_orders(
            order_ids: Optional[List[str]] = Field(None, description="Optional list of order IDs to filter by"),
            status_filter: Optional[str] = Field(None, description="Optional status filter"),
            include_metrics: bool = Field(True, description="Whether to include fulfillment metrics")
        ) -> Dict[str, Any]:
            """
            Process orders and manage fulfillment operations.
            
            Returns order fulfillment data including:
            - Order status and processing information
            - Fulfillment time and delivery metrics
            - Customer satisfaction scores
            - Shipping and logistics details
            - Performance analytics and insights
            """
            try:
                logger.info("Processing orders", 
                           order_count=len(order_ids) if order_ids else None,
                           status_filter=status_filter)
                
                # Convert string UUIDs to UUID objects
                order_uuids = None
                if order_ids:
                    order_uuids = [UUID(oid) for oid in order_ids]
                
                result = await self.service.process_orders(
                    order_ids=order_uuids,
                    status_filter=status_filter,
                    include_metrics=include_metrics
                )
                
                logger.info("Order processing completed successfully", 
                           total_orders=result.total_orders, pending=result.pending_orders)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to process orders", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to process orders: {str(e)}")
        
        @self.mcp.tool()
        async def monitor_quality(
            product_ids: Optional[List[str]] = Field(None, description="Optional list of product IDs to filter by"),
            batch_numbers: Optional[List[str]] = Field(None, description="Optional list of batch numbers to filter by"),
            include_analytics: bool = Field(True, description="Whether to include quality analytics")
        ) -> Dict[str, Any]:
            """
            Monitor product quality and control processes.
            
            Returns quality control data including:
            - Inspection results and quality scores
            - Defect analysis and trends
            - Supplier quality performance
            - Compliance and standards tracking
            - Recommendations for quality improvement
            """
            try:
                logger.info("Monitoring quality", 
                           product_count=len(product_ids) if product_ids else None,
                           batch_count=len(batch_numbers) if batch_numbers else None)
                
                result = await self.service.monitor_quality(
                    product_ids=product_ids,
                    batch_numbers=batch_numbers,
                    include_analytics=include_analytics
                )
                
                logger.info("Quality monitoring completed successfully", 
                           total_inspections=result.total_inspections, passed=result.passed_inspections)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to monitor quality", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to monitor quality: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_inventory_data(
            query: str = Field(..., description="SQL query to execute on inventory database"),
            limit: int = Field(100, description="Maximum number of results to return")
        ) -> Dict[str, Any]:
            """
            Execute direct database queries on inventory data.
            
            Returns query results with:
            - Query execution metadata
            - Result data and performance metrics
            - Error information if any
            - Index usage and optimization hints
            """
            try:
                logger.info("Executing inventory data query", query=query[:100], limit=limit)
                result = await self.service.query_inventory_data(query, limit)
                logger.info("Inventory data query executed successfully", result_count=result.get('row_count', 0))
                return result
                
            except Exception as e:
                logger.error("Failed to execute inventory data query", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute inventory data query: {str(e)}")
        
        @self.mcp.tool()
        async def update_supplier_data(
            supplier_id: str = Field(..., description="Supplier ID to update"),
            data: Dict[str, Any] = Field(..., description="Data to update")
        ) -> Dict[str, Any]:
            """
            Update supplier data and metrics.
            
            Returns update confirmation with:
            - Update status and validation results
            - Updated fields and timestamps
            - Error details if any
            - Performance metrics
            """
            try:
                logger.info("Updating supplier data", supplier_id=supplier_id, data_keys=list(data.keys()))
                supplier_uuid = UUID(supplier_id)
                result = await self.service.update_supplier_data(supplier_uuid, data)
                logger.info("Supplier data updated successfully", supplier_id=supplier_id)
                return result
                
            except Exception as e:
                logger.error("Failed to update supplier data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update supplier data: {str(e)}")
        
        @self.mcp.tool()
        async def sync_order_data(
            source: str = Field(..., description="Source system to sync from"),
            target: str = Field(..., description="Target system to sync to"),
            order_ids: Optional[List[str]] = Field(None, description="Optional list of order IDs to sync")
        ) -> Dict[str, Any]:
            """
            Synchronize order data across different systems and sources.
            
            Returns sync status with:
            - Sync operation details and progress
            - Data transfer statistics
            - Error handling and validation results
            - Performance metrics and timing
            """
            try:
                logger.info("Syncing order data", source=source, target=target, order_count=len(order_ids) if order_ids else None)
                
                # Convert string UUIDs to UUID objects
                order_uuids = None
                if order_ids:
                    order_uuids = [UUID(oid) for oid in order_ids]
                
                result = await self.service.sync_order_data(source, target, order_uuids)
                logger.info("Order data synced successfully", source=source, target=target)
                return result
                
            except Exception as e:
                logger.error("Failed to sync order data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync order data: {str(e)}")
    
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
                
                # Mock metrics - would collect real metrics in production
                result = {
                    "system_metrics": {
                        "cpu_usage_percent": 42.3,
                        "memory_usage_percent": 68.7,
                        "disk_usage_percent": 31.2,
                        "uptime_seconds": 172800
                    },
                    "business_metrics": {
                        "total_inventory_value": 125000.00,
                        "active_suppliers": 25,
                        "orders_processed_today": 150,
                        "average_fulfillment_time_hours": 2.5,
                        "on_time_delivery_rate": 0.92,
                        "quality_pass_rate": 0.96
                    },
                    "performance_metrics": {
                        "avg_response_time_ms": 95,
                        "p95_response_time_ms": 180,
                        "p99_response_time_ms": 350,
                        "error_rate_percent": 0.8
                    },
                    "operational_metrics": {
                        "inventory_turnover_rate": 4.2,
                        "supplier_performance_avg": 4.1,
                        "order_fulfillment_efficiency": 0.88,
                        "quality_control_efficiency": 0.94
                    },
                    "timestamp": datetime.utcnow().isoformat()
                }
                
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
                
                recommendations = [
                    {
                        "area": "Database",
                        "issue": "Slow inventory queries",
                        "current_value": "150ms avg",
                        "recommendation": "Add composite indexes on (supplier_id, quantity_available)",
                        "priority": "high",
                        "expected_improvement": "Reduce query time by 60%"
                    },
                    {
                        "area": "Caching",
                        "issue": "Low cache hit rate for supplier data",
                        "current_value": "65% hit rate",
                        "recommendation": "Increase cache TTL and implement cache warming",
                        "priority": "medium",
                        "expected_improvement": "Improve hit rate to 85%"
                    },
                    {
                        "area": "Logistics",
                        "issue": "Suboptimal route selection",
                        "current_value": "15% cost overhead",
                        "recommendation": "Implement ML-based route optimization",
                        "priority": "medium",
                        "expected_improvement": "Reduce shipping costs by 12%"
                    },
                    {
                        "area": "Quality Control",
                        "issue": "Manual inspection bottlenecks",
                        "current_value": "45min avg inspection time",
                        "recommendation": "Implement automated quality checks",
                        "priority": "low",
                        "expected_improvement": "Reduce inspection time by 30%"
                    }
                ]
                
                result = {
                    "recommendations": recommendations,
                    "total_recommendations": len(recommendations),
                    "high_priority": len([r for r in recommendations if r["priority"] == "high"]),
                    "medium_priority": len([r for r in recommendations if r["priority"] == "medium"]),
                    "low_priority": len([r for r in recommendations if r["priority"] == "low"]),
                    "analysis_timestamp": datetime.utcnow().isoformat()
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
                
                # Mock health status - would check real components in production
                result = {
                    "overall_status": "healthy",
                    "status_code": 200,
                    "timestamp": datetime.utcnow().isoformat(),
                    "components": {
                        "database": {
                            "status": "healthy",
                            "response_time_ms": 25,
                            "connection_pool": "8/20 active",
                            "last_check": datetime.utcnow().isoformat()
                        },
                        "cache": {
                            "status": "healthy",
                            "hit_rate_percent": 78.5,
                            "memory_usage_percent": 45.2,
                            "last_check": datetime.utcnow().isoformat()
                        },
                        "logistics_engine": {
                            "status": "healthy",
                            "active_routes": 150,
                            "optimization_models": 3,
                            "last_check": datetime.utcnow().isoformat()
                        },
                        "quality_control": {
                            "status": "healthy",
                            "active_inspections": 12,
                            "automation_level": 0.75,
                            "last_check": datetime.utcnow().isoformat()
                        }
                    },
                    "dependencies": {
                        "postgresql": "healthy",
                        "clickhouse": "healthy",
                        "redis": "healthy"
                    },
                    "recent_issues": [],
                    "uptime_seconds": 172800
                }
                
                logger.info("Health status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get health status", error=str(e))
                return {"error": f"Failed to get health status: {str(e)}"}
        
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
                health_status = await self.get_health_status()
                
                # Get metrics summary
                metrics_summary = await self.get_metrics_summary(60)
                
                result = {
                    "system_overview": {
                        "name": "Operational Support MCP Server",
                        "version": "1.0.0",
                        "uptime_seconds": 172800,
                        "status": health_status.get("overall_status", "unknown")
                    },
                    "components": health_status.get("components", {}),
                    "metrics": metrics_summary,
                    "operational_status": {
                        "inventory_system": "operational",
                        "logistics_engine": "operational",
                        "supplier_management": "operational",
                        "order_fulfillment": "operational",
                        "quality_control": "operational"
                    },
                    "business_health": {
                        "inventory_accuracy": 0.98,
                        "supplier_reliability": 0.94,
                        "order_fulfillment_rate": 0.96,
                        "quality_pass_rate": 0.96,
                        "customer_satisfaction": 4.2
                    },
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                logger.info("System status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get system status", error=str(e))
                return {"error": f"Failed to get system status: {str(e)}"}

    # Add instance methods for testing compatibility
    async def get_health_status(self) -> Dict[str, Any]:
        """Get current health status of all system components."""
        try:
            logger.info("Getting health status")
            result = await self.service.get_health_status()
            logger.info("Health status retrieved successfully")
            return result
        except Exception as e:
            logger.error("Failed to get health status", error=str(e))
            return {"error": f"Failed to get health status: {str(e)}"}

    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status including metrics, health, and alerts."""
        try:
            logger.info("Getting system status")
            result = await self.service.get_system_status()
            logger.info("System status retrieved successfully")
            return result
        except Exception as e:
            logger.error("Failed to get system status", error=str(e))
            return {"error": f"Failed to get system status: {str(e)}"}

    async def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get metrics summary for the specified duration."""
        try:
            logger.info("Getting metrics summary", duration_minutes=duration_minutes)
            result = await self.service.get_metrics_summary(duration_minutes)
            logger.info("Metrics summary retrieved successfully")
            return result
        except Exception as e:
            logger.error("Failed to get metrics summary", error=str(e))
            return {"error": f"Failed to get metrics summary: {str(e)}"}

    async def get_performance_recommendations(self) -> Dict[str, Any]:
        """Get performance recommendations for optimization."""
        try:
            logger.info("Getting performance recommendations")
            result = await self.service.get_performance_recommendations()
            logger.info("Performance recommendations retrieved successfully")
            return result
        except Exception as e:
            logger.error("Failed to get performance recommendations", error=str(e))
            return {"error": f"Failed to get performance recommendations: {str(e)}"}


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Initialize database manager (optional - can be None for mock mode)
    db_manager = None  # Would initialize database manager here
    
    # Initialize cache manager (optional - can be None for mock mode)
    cache_manager = None  # Would initialize Redis cache manager here
    
    server = OperationalSupportMCPServer(db_manager=db_manager, cache_manager=cache_manager)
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
