"""
Shopify MCP Components

This package contains the business logic components for the Shopify MCP server,
including product management, order processing, customer management, inventory management,
and webhook handling for Shopify e-commerce platform integration.
"""

from .core import ShopifyService
from .models import (
    ShopifyStore,
    ShopifyProduct,
    ShopifyOrder,
    ShopifyCustomer,
    ShopifyWebhook,
    ProductManagementRequest,
    OrderProcessingRequest,
    CustomerManagementRequest,
    InventoryManagementRequest,
    WebhookManagementRequest,
    ShopifyQueryRequest,
    ShopifyMetricsRequest,
    ShopifyAnalyticsRequest,
)

__all__ = [
    "ShopifyService",
    "ShopifyStore",
    "ShopifyProduct", 
    "ShopifyOrder",
    "ShopifyCustomer",
    "ShopifyWebhook",
    "ProductManagementRequest",
    "OrderProcessingRequest",
    "CustomerManagementRequest",
    "InventoryManagementRequest",
    "WebhookManagementRequest",
    "ShopifyQueryRequest",
    "ShopifyMetricsRequest",
    "ShopifyAnalyticsRequest",
]
