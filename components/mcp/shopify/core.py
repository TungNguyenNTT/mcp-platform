"""
Shopify Core Service

This module contains the main business logic for the Shopify MCP server,
including product management, order processing, customer management, inventory management,
and webhook handling for Shopify e-commerce platform integration.
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .database import DatabaseManager, DatabaseConfig, ShopifyDataAccess, AnalyticsDataAccess
from .product_management import ProductManagementService
from .order_processing import OrderProcessingService
from .customer_management import CustomerManagementService
from .inventory_management import InventoryManagementService
from .webhook_handler import WebhookHandlerService
from .models import (
    ShopifyStore,
    ShopifyProduct,
    ShopifyOrder,
    ShopifyCustomer,
    ShopifyWebhook,
    ShopifyInventory,
    ProductManagementRequest,
    OrderProcessingRequest,
    CustomerManagementRequest,
    InventoryManagementRequest,
    WebhookManagementRequest,
    ShopifyQueryRequest,
    ShopifyMetricsRequest,
    ShopifyAnalyticsRequest,
    ShopifyResponse,
    ShopifyListResponse,
    ShopifySyncResponse,
    ShopifyWebhookResponse,
    ShopifyMetricsResponse,
    ShopifyAnalyticsResponse,
)

logger = structlog.get_logger(__name__)


class ShopifyService:
    """Core service for Shopify operations."""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        """Initialize the Shopify service."""
        self.logger = logger.bind(service="shopify")
        self.db_manager = db_manager
        self.shopify_data_access = None
        self.analytics_data_access = None
        
        # Initialize sub-services
        self.product_service = ProductManagementService()
        self.order_service = OrderProcessingService()
        self.customer_service = CustomerManagementService()
        self.inventory_service = InventoryManagementService()
        self.webhook_service = WebhookHandlerService()
        
        # Initialize data access layers
        if self.db_manager:
            self.shopify_data_access = ShopifyDataAccess(db_manager)
            self.analytics_data_access = AnalyticsDataAccess(db_manager)
            self.logger.info("Shopify service initialized with database connections")
        else:
            self.logger.info("Shopify service initialized with mock data")
    
    async def initialize(self):
        """Initialize the service asynchronously."""
        if self.db_manager:
            await self.db_manager.initialize()
            self.logger.info("Shopify service initialized successfully")
    
    # Product Management
    async def create_shopify_product(self, request: ProductManagementRequest) -> ShopifyResponse:
        """Create a new product in Shopify."""
        try:
            self.logger.info("Creating Shopify product", store_id=str(request.store_id))
            
            # Get store information
            store = await self._get_store_info(request.store_id)
            if not store:
                return ShopifyResponse(
                    success=False,
                    message="Store not found",
                    errors=["Store not found"]
                )
            
            # Create product in Shopify
            result = await self.product_service.create_shopify_product(
                store_domain=store.store_domain,
                access_token=store.access_token,
                product_data=request.product_data
            )
            
            if result.success and self.shopify_data_access:
                # Save product to database
                product = ShopifyProduct(
                    store_id=request.store_id,
                    shopify_product_id=result.data["shopify_product_id"],
                    title=result.data["title"],
                    description=request.product_data.get("description"),
                    handle=result.data["handle"],
                    product_type=request.product_data.get("product_type"),
                    vendor=request.product_data.get("vendor"),
                    tags=request.product_data.get("tags", []),
                    status=result.data["status"],
                    product_data=request.product_data
                )
                await self.shopify_data_access.create_shopify_product(product)
                self.logger.info("Product saved to database", product_id=str(product.id))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to create Shopify product", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to create product: {str(e)}",
                errors=[str(e)]
            )
    
    async def update_shopify_product(self, request: ProductManagementRequest) -> ShopifyResponse:
        """Update an existing product in Shopify."""
        try:
            self.logger.info("Updating Shopify product", store_id=str(request.store_id))
            
            # Get store information
            store = await self._get_store_info(request.store_id)
            if not store:
                return ShopifyResponse(
                    success=False,
                    message="Store not found",
                    errors=["Store not found"]
                )
            
            # Update product in Shopify
            result = await self.product_service.update_shopify_product(
                store_domain=store.store_domain,
                access_token=store.access_token,
                product_id=request.product_id,
                product_data=request.product_data
            )
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to update Shopify product", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to update product: {str(e)}",
                errors=[str(e)]
            )
    
    async def get_shopify_product(self, request: ProductManagementRequest) -> ShopifyResponse:
        """Get a product from Shopify."""
        try:
            self.logger.info("Getting Shopify product", store_id=str(request.store_id))
            
            # Get store information
            store = await self._get_store_info(request.store_id)
            if not store:
                return ShopifyResponse(
                    success=False,
                    message="Store not found",
                    errors=["Store not found"]
                )
            
            # Get product from Shopify
            result = await self.product_service.get_shopify_product(
                store_domain=store.store_domain,
                access_token=store.access_token,
                product_id=request.product_id
            )
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to get Shopify product", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to get product: {str(e)}",
                errors=[str(e)]
            )
    
    async def delete_shopify_product(self, request: ProductManagementRequest) -> ShopifyResponse:
        """Delete a product from Shopify."""
        try:
            self.logger.info("Deleting Shopify product", store_id=str(request.store_id))
            
            # Get store information
            store = await self._get_store_info(request.store_id)
            if not store:
                return ShopifyResponse(
                    success=False,
                    message="Store not found",
                    errors=["Store not found"]
                )
            
            # Delete product from Shopify
            result = await self.product_service.delete_shopify_product(
                store_domain=store.store_domain,
                access_token=store.access_token,
                product_id=request.product_id
            )
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to delete Shopify product", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to delete product: {str(e)}",
                errors=[str(e)]
            )
    
    # Order Processing
    async def process_shopify_orders(self, request: OrderProcessingRequest) -> ShopifyResponse:
        """Process Shopify orders."""
        try:
            self.logger.info("Processing Shopify orders", store_id=str(request.store_id))
            
            # Get store information
            store = await self._get_store_info(request.store_id)
            if not store:
                return ShopifyResponse(
                    success=False,
                    message="Store not found",
                    errors=["Store not found"]
                )
            
            # Process order based on operation
            if request.operation == "get":
                result = await self.order_service.get_shopify_order(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    order_id=request.order_id
                )
            elif request.operation == "update":
                result = await self.order_service.update_shopify_order(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    order_id=request.order_id,
                    order_data=request.order_data
                )
            elif request.operation == "fulfill":
                result = await self.order_service.fulfill_shopify_order(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    order_id=request.order_id,
                    fulfillment_data=request.order_data
                )
            elif request.operation == "cancel":
                result = await self.order_service.cancel_shopify_order(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    order_id=request.order_id,
                    reason=request.order_data.get("reason", "other")
                )
            else:
                return ShopifyResponse(
                    success=False,
                    message="Invalid operation",
                    errors=["Invalid operation"]
                )
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to process Shopify orders", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to process orders: {str(e)}",
                errors=[str(e)]
            )
    
    # Customer Management
    async def manage_shopify_customers(self, request: CustomerManagementRequest) -> ShopifyResponse:
        """Manage Shopify customers."""
        try:
            self.logger.info("Managing Shopify customers", store_id=str(request.store_id))
            
            # Get store information
            store = await self._get_store_info(request.store_id)
            if not store:
                return ShopifyResponse(
                    success=False,
                    message="Store not found",
                    errors=["Store not found"]
                )
            
            # Process customer based on operation
            if request.operation == "create":
                result = await self.customer_service.create_shopify_customer(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    customer_data=request.customer_data
                )
            elif request.operation == "update":
                result = await self.customer_service.update_shopify_customer(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    customer_id=request.customer_id,
                    customer_data=request.customer_data
                )
            elif request.operation == "get":
                result = await self.customer_service.get_shopify_customer(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    customer_id=request.customer_id
                )
            elif request.operation == "delete":
                result = await self.customer_service.delete_shopify_customer(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    customer_id=request.customer_id
                )
            elif request.operation == "search":
                result = await self.customer_service.search_shopify_customers(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    query=request.search_query,
                    limit=50
                )
            else:
                return ShopifyResponse(
                    success=False,
                    message="Invalid operation",
                    errors=["Invalid operation"]
                )
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to manage Shopify customers", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to manage customers: {str(e)}",
                errors=[str(e)]
            )
    
    # Inventory Management
    async def sync_shopify_inventory(self, request: InventoryManagementRequest) -> ShopifyResponse:
        """Sync Shopify inventory."""
        try:
            self.logger.info("Syncing Shopify inventory", store_id=str(request.store_id))
            
            # Get store information
            store = await self._get_store_info(request.store_id)
            if not store:
                return ShopifyResponse(
                    success=False,
                    message="Store not found",
                    errors=["Store not found"]
                )
            
            # Sync inventory based on operation
            if request.operation == "sync":
                result = await self.inventory_service.sync_shopify_inventory(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    product_ids=request.inventory_data.get("product_ids")
                )
            elif request.operation == "update":
                result = await self.inventory_service.update_inventory_level(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    inventory_item_id=request.inventory_data["inventory_item_id"],
                    location_id=request.inventory_data["location_id"],
                    available=request.inventory_data["available"]
                )
            elif request.operation == "get":
                result = await self.inventory_service.get_inventory_levels(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    inventory_item_ids=request.inventory_data.get("inventory_item_ids"),
                    location_ids=request.inventory_data.get("location_ids")
                )
            else:
                return ShopifyResponse(
                    success=False,
                    message="Invalid operation",
                    errors=["Invalid operation"]
                )
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to sync Shopify inventory", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to sync inventory: {str(e)}",
                errors=[str(e)]
            )
    
    # Webhook Management
    async def setup_shopify_webhooks(self, request: WebhookManagementRequest) -> ShopifyResponse:
        """Setup Shopify webhooks."""
        try:
            self.logger.info("Setting up Shopify webhooks", store_id=str(request.store_id))
            
            # Get store information
            store = await self._get_store_info(request.store_id)
            if not store:
                return ShopifyResponse(
                    success=False,
                    message="Store not found",
                    errors=["Store not found"]
                )
            
            # Setup webhook based on operation
            if request.operation == "create":
                result = await self.webhook_service.create_shopify_webhook(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    webhook_data=request.webhook_data
                )
            elif request.operation == "update":
                result = await self.webhook_service.update_shopify_webhook(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    webhook_id=request.webhook_id,
                    webhook_data=request.webhook_data
                )
            elif request.operation == "delete":
                result = await self.webhook_service.delete_shopify_webhook(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    webhook_id=request.webhook_id
                )
            elif request.operation == "list":
                result = await self.webhook_service.list_shopify_webhooks(
                    store_domain=store.store_domain,
                    access_token=store.access_token,
                    limit=50
                )
            else:
                return ShopifyResponse(
                    success=False,
                    message="Invalid operation",
                    errors=["Invalid operation"]
                )
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to setup Shopify webhooks", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to setup webhooks: {str(e)}",
                errors=[str(e)]
            )
    
    # Technical Tools
    async def query_shopify_data(self, request: ShopifyQueryRequest) -> Dict[str, Any]:
        """Query Shopify data and status."""
        try:
            self.logger.info("Querying Shopify data", query=request.query[:100])
            
            if self.shopify_data_access:
                result = await self.shopify_data_access.execute_query(request)
                self.logger.info("Shopify data queried successfully", result_count=result["row_count"])
                return result
            else:
                # Mock query results
                return {
                    "query": request.query,
                    "results": [
                        {"id": "1", "store_name": "Mock Store", "status": "active"},
                        {"id": "2", "store_name": "Test Store", "status": "inactive"},
                    ],
                    "row_count": 2,
                    "execution_time": 0.045,
                    "error": None
                }
            
        except Exception as e:
            self.logger.error("Failed to query Shopify data", error=str(e))
            return {
                "query": request.query,
                "results": [],
                "row_count": 0,
                "execution_time": 0.0,
                "error": str(e)
            }
    
    async def sync_shopify_metrics(self, request: ShopifyMetricsRequest) -> ShopifyMetricsResponse:
        """Synchronize Shopify performance metrics."""
        try:
            self.logger.info("Syncing Shopify metrics", store_id=str(request.store_id) if request.store_id else "all")
            
            if self.analytics_data_access:
                metrics = await self.analytics_data_access.get_shopify_metrics(request)
                
                return ShopifyMetricsResponse(
                    store_id=request.store_id or UUID("00000000-0000-0000-0000-000000000000"),
                    store_name="Shopify Store",
                    metrics=metrics,
                    time_range={
                        "start": request.start_date,
                        "end": request.end_date
                    },
                    aggregation_level=request.aggregation_level
                )
            else:
                # Mock metrics
                return ShopifyMetricsResponse(
                    store_id=request.store_id or UUID("00000000-0000-0000-0000-000000000000"),
                    store_name="Shopify Store",
                    metrics={
                        "metrics": [{"metric": "orders", "value": 150}],
                        "time_range": {
                            "start": request.start_date.isoformat(),
                            "end": request.end_date.isoformat()
                        },
                        "aggregation_level": request.aggregation_level,
                        "total_metrics": 1
                    },
                    time_range={
                        "start": request.start_date,
                        "end": request.end_date
                    },
                    aggregation_level=request.aggregation_level
                )
            
        except Exception as e:
            self.logger.error("Failed to sync Shopify metrics", error=str(e))
            return ShopifyMetricsResponse(
                store_id=request.store_id or UUID("00000000-0000-0000-0000-000000000000"),
                store_name="Shopify Store",
                metrics={},
                time_range={
                    "start": request.start_date,
                    "end": request.end_date
                },
                aggregation_level=request.aggregation_level
            )
    
    async def process_shopify_analytics(self, request: ShopifyAnalyticsRequest) -> ShopifyAnalyticsResponse:
        """Process Shopify analytics and reporting."""
        try:
            self.logger.info("Processing Shopify analytics", analysis_type=request.analysis_type)
            
            if self.analytics_data_access:
                analytics = await self.analytics_data_access.get_shopify_analytics(request)
                
                # Generate insights and recommendations
                insights = self._generate_analytics_insights(analytics, request.analysis_type)
                recommendations = self._generate_analytics_recommendations(analytics, request.analysis_type)
                
                return ShopifyAnalyticsResponse(
                    analysis_type=request.analysis_type,
                    store_id=request.store_id,
                    results=analytics,
                    insights=insights,
                    recommendations=recommendations,
                    forecast_data=None
                )
            else:
                # Mock analytics
                return ShopifyAnalyticsResponse(
                    analysis_type=request.analysis_type,
                    store_id=request.store_id,
                    results={"analytics": [{"metric": "revenue", "value": 50000}]},
                    insights=["Revenue is growing steadily"],
                    recommendations=["Consider expanding product line"],
                    forecast_data=None
                )
            
        except Exception as e:
            self.logger.error("Failed to process Shopify analytics", error=str(e))
            return ShopifyAnalyticsResponse(
                analysis_type=request.analysis_type,
                store_id=request.store_id,
                results={},
                insights=[],
                recommendations=[],
                forecast_data=None
            )
    
    def _generate_analytics_insights(self, analytics: Dict[str, Any], analysis_type: str) -> List[str]:
        """Generate analytics insights."""
        insights = []
        
        if analysis_type == "sales_trends":
            analytics_data = analytics.get("analytics", [])
            if analytics_data:
                total_revenue = sum(a.get("daily_revenue", 0) for a in analytics_data)
                if total_revenue > 10000:
                    insights.append("Strong sales performance")
                elif total_revenue > 5000:
                    insights.append("Moderate sales performance")
                else:
                    insights.append("Sales need improvement")
        
        elif analysis_type == "product_performance":
            analytics_data = analytics.get("analytics", [])
            if analytics_data:
                top_product = max(analytics_data, key=lambda x: x.get("total_revenue", 0))
                insights.append(f"Top performing product: {top_product.get('product_title', 'Unknown')}")
        
        return insights
    
    def _generate_analytics_recommendations(self, analytics: Dict[str, Any], analysis_type: str) -> List[str]:
        """Generate analytics recommendations."""
        recommendations = []
        
        if analysis_type == "sales_trends":
            recommendations.extend([
                "Monitor daily sales trends for seasonal patterns",
                "Implement automated reporting for key metrics",
                "Consider promotional campaigns during low-sales periods"
            ])
        
        elif analysis_type == "product_performance":
            recommendations.extend([
                "Focus marketing efforts on top-performing products",
                "Analyze underperforming products for improvement opportunities",
                "Consider bundling popular products together"
            ])
        
        return recommendations
    
    async def _get_store_info(self, store_id: UUID) -> Optional[ShopifyStore]:
        """Get store information from database."""
        try:
            if self.shopify_data_access:
                return await self.shopify_data_access.get_shopify_store(store_id)
            else:
                # Mock store for testing
                return ShopifyStore(
                    id=store_id,
                    store_id="mock-store",
                    store_name="Mock Store",
                    store_domain="mock-store.myshopify.com",
                    access_token="mock-token",
                    is_active=True
                )
        except Exception as e:
            self.logger.error("Failed to get store info", error=str(e))
            return None
    
    # Health and Status
    async def get_health_status(self) -> Dict[str, Any]:
        """Get health status of all system components."""
        try:
            health_status = {
                "overall_status": "healthy",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "components": {}
            }
            
            # Check database health
            if self.db_manager:
                db_health = await self.db_manager.health_check()
                health_status["components"]["database"] = db_health
            else:
                health_status["components"]["database"] = {"status": "mock", "message": "Using mock data"}
            
            # Check service health
            health_status["components"]["services"] = {
                "product_management": "healthy",
                "order_processing": "healthy",
                "customer_management": "healthy",
                "inventory_management": "healthy",
                "webhook_handler": "healthy"
            }
            
            return health_status
            
        except Exception as e:
            self.logger.error("Failed to get health status", error=str(e))
            return {
                "overall_status": "unhealthy",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "error": str(e)
            }
    
    async def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get comprehensive metrics summary."""
        try:
            # Mock metrics summary
            metrics = {
                "system_metrics": {
                    "cpu_usage_percent": 45.2,
                    "memory_usage_percent": 67.8,
                    "disk_usage_percent": 23.1,
                    "uptime_seconds": 86400
                },
                "shopify_metrics": {
                    "total_stores": 5,
                    "active_stores": 4,
                    "products_synced_today": 250,
                    "orders_processed_today": 45,
                    "customers_synced_today": 120,
                    "average_response_time_ms": 85,
                    "success_rate_percent": 95.5
                },
                "business_metrics": {
                    "total_revenue": 50000,
                    "orders_today": 45,
                    "new_customers_today": 12,
                    "inventory_updates_today": 150,
                    "webhook_events_processed": 200
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            return metrics
            
        except Exception as e:
            self.logger.error("Failed to get metrics summary", error=str(e))
            return {"error": str(e)}
    
    async def close(self):
        """Close the service and cleanup resources."""
        try:
            if self.db_manager:
                await self.db_manager.close()
            
            self.logger.info("Shopify service closed successfully")
            
        except Exception as e:
            self.logger.error("Failed to close Shopify service", error=str(e))
