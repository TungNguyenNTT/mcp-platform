"""
Shopify MCP Data Models

This module contains Pydantic models for the Shopify MCP server,
including request/response models for various Shopify operations.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict


class ShopifyStore(BaseModel):
    """Shopify store model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    store_id: str = Field(..., description="Shopify store ID")
    store_name: str = Field(..., description="Store name")
    store_domain: str = Field(..., description="Store domain")
    access_token: str = Field(..., description="Shopify access token")
    webhook_secret: Optional[str] = Field(None, description="Webhook secret")
    is_active: bool = Field(True, description="Whether the store is active")
    last_sync: Optional[datetime] = Field(None, description="Last synchronization timestamp")
    sync_frequency_minutes: int = Field(60, description="Sync frequency in minutes")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    store_config: Optional[Dict[str, Any]] = Field(None, description="Store configuration")


class ShopifyProduct(BaseModel):
    """Shopify product model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    store_id: UUID = Field(..., description="ID of the Shopify store")
    shopify_product_id: int = Field(..., description="Shopify product ID")
    title: str = Field(..., description="Product title")
    description: Optional[str] = Field(None, description="Product description")
    handle: Optional[str] = Field(None, description="Product handle")
    product_type: Optional[str] = Field(None, description="Product type")
    vendor: Optional[str] = Field(None, description="Product vendor")
    tags: List[str] = Field(default_factory=list, description="Product tags")
    status: str = Field("active", description="Product status")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    product_data: Optional[Dict[str, Any]] = Field(None, description="Additional product data")


class ShopifyOrder(BaseModel):
    """Shopify order model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    store_id: UUID = Field(..., description="ID of the Shopify store")
    shopify_order_id: int = Field(..., description="Shopify order ID")
    order_number: Optional[str] = Field(None, description="Order number")
    customer_email: Optional[str] = Field(None, description="Customer email")
    total_price: Optional[Decimal] = Field(None, description="Total price")
    currency: Optional[str] = Field(None, description="Currency code")
    status: Optional[str] = Field(None, description="Order status")
    fulfillment_status: Optional[str] = Field(None, description="Fulfillment status")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    order_data: Optional[Dict[str, Any]] = Field(None, description="Additional order data")


class ShopifyCustomer(BaseModel):
    """Shopify customer model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    store_id: UUID = Field(..., description="ID of the Shopify store")
    shopify_customer_id: int = Field(..., description="Shopify customer ID")
    email: Optional[str] = Field(None, description="Customer email")
    first_name: Optional[str] = Field(None, description="Customer first name")
    last_name: Optional[str] = Field(None, description="Customer last name")
    phone: Optional[str] = Field(None, description="Customer phone")
    total_spent: Decimal = Field(Decimal("0"), description="Total amount spent")
    orders_count: int = Field(0, description="Number of orders")
    state: Optional[str] = Field(None, description="Customer state")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    customer_data: Optional[Dict[str, Any]] = Field(None, description="Additional customer data")


class ShopifyWebhook(BaseModel):
    """Shopify webhook model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    store_id: UUID = Field(..., description="ID of the Shopify store")
    webhook_id: Optional[int] = Field(None, description="Shopify webhook ID")
    webhook_url: str = Field(..., description="Webhook URL")
    webhook_topic: str = Field(..., description="Webhook topic")
    webhook_secret: Optional[str] = Field(None, description="Webhook secret")
    is_active: bool = Field(True, description="Whether the webhook is active")
    last_triggered: Optional[datetime] = Field(None, description="Last trigger timestamp")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    webhook_data: Optional[Dict[str, Any]] = Field(None, description="Additional webhook data")


class ShopifyInventory(BaseModel):
    """Shopify inventory model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    store_id: UUID = Field(..., description="ID of the Shopify store")
    product_id: UUID = Field(..., description="ID of the product")
    variant_id: int = Field(..., description="Shopify variant ID")
    sku: Optional[str] = Field(None, description="Product SKU")
    quantity: int = Field(0, description="Total quantity")
    available_quantity: int = Field(0, description="Available quantity")
    reserved_quantity: int = Field(0, description="Reserved quantity")
    cost_price: Optional[Decimal] = Field(None, description="Cost price")
    price: Optional[Decimal] = Field(None, description="Selling price")
    compare_at_price: Optional[Decimal] = Field(None, description="Compare at price")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    inventory_data: Optional[Dict[str, Any]] = Field(None, description="Additional inventory data")


# Request/Response Models

class ProductManagementRequest(BaseModel):
    """Product management request."""
    
    store_id: UUID = Field(..., description="ID of the Shopify store")
    operation: str = Field(..., description="Operation type (create, update, delete, get)")
    product_data: Dict[str, Any] = Field(..., description="Product data")
    product_id: Optional[int] = Field(None, description="Shopify product ID for update/delete/get operations")


class OrderProcessingRequest(BaseModel):
    """Order processing request."""
    
    store_id: UUID = Field(..., description="ID of the Shopify store")
    operation: str = Field(..., description="Operation type (get, update, fulfill, cancel)")
    order_data: Dict[str, Any] = Field(..., description="Order data")
    order_id: Optional[int] = Field(None, description="Shopify order ID for specific operations")


class CustomerManagementRequest(BaseModel):
    """Customer management request."""
    
    store_id: UUID = Field(..., description="ID of the Shopify store")
    operation: str = Field(..., description="Operation type (create, update, delete, get, search)")
    customer_data: Dict[str, Any] = Field(..., description="Customer data")
    customer_id: Optional[int] = Field(None, description="Shopify customer ID for specific operations")
    search_query: Optional[str] = Field(None, description="Search query for customer search")


class InventoryManagementRequest(BaseModel):
    """Inventory management request."""
    
    store_id: UUID = Field(..., description="ID of the Shopify store")
    operation: str = Field(..., description="Operation type (sync, update, get)")
    inventory_data: Dict[str, Any] = Field(..., description="Inventory data")
    product_id: Optional[UUID] = Field(None, description="Product ID for specific operations")
    variant_id: Optional[int] = Field(None, description="Variant ID for specific operations")


class WebhookManagementRequest(BaseModel):
    """Webhook management request."""
    
    store_id: UUID = Field(..., description="ID of the Shopify store")
    operation: str = Field(..., description="Operation type (create, update, delete, list)")
    webhook_data: Dict[str, Any] = Field(..., description="Webhook data")
    webhook_id: Optional[int] = Field(None, description="Shopify webhook ID for specific operations")


class ShopifyQueryRequest(BaseModel):
    """Shopify data query request."""
    
    store_id: Optional[UUID] = Field(None, description="Filter by store ID")
    query: str = Field(..., description="SQL query to execute")
    limit: int = Field(100, description="Maximum number of results")
    offset: int = Field(0, description="Number of results to skip")


class ShopifyMetricsRequest(BaseModel):
    """Shopify metrics request."""
    
    store_id: Optional[UUID] = Field(None, description="Filter by store ID")
    start_date: datetime = Field(..., description="Start date for metrics")
    end_date: datetime = Field(..., description="End date for metrics")
    metric_types: List[str] = Field(default_factory=list, description="Types of metrics to retrieve")
    aggregation_level: str = Field("hourly", description="Aggregation level (hourly, daily, weekly)")


class ShopifyAnalyticsRequest(BaseModel):
    """Shopify analytics request."""
    
    store_id: Optional[UUID] = Field(None, description="Filter by store ID")
    analysis_type: str = Field(..., description="Type of analysis to perform")
    start_date: datetime = Field(..., description="Start date for analysis")
    end_date: datetime = Field(..., description="End date for analysis")
    analysis_config: Dict[str, Any] = Field(default_factory=dict, description="Analysis configuration")
    include_forecast: bool = Field(False, description="Include forecasting in analysis")


# Response Models

class ShopifyResponse(BaseModel):
    """Base Shopify response."""
    
    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Response message")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")
    errors: List[str] = Field(default_factory=list, description="List of errors if any")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ShopifyListResponse(BaseModel):
    """Shopify list response."""
    
    items: List[Dict[str, Any]] = Field(..., description="List of items")
    total_count: int = Field(..., description="Total number of items")
    page: int = Field(1, description="Current page number")
    page_size: int = Field(100, description="Number of items per page")
    has_next: bool = Field(False, description="Whether there are more pages")


class ShopifySyncResponse(BaseModel):
    """Shopify sync response."""
    
    sync_id: UUID = Field(..., description="ID of the sync job")
    status: str = Field(..., description="Current sync status")
    progress: float = Field(0.0, description="Sync progress percentage")
    records_processed: int = Field(0, description="Number of records processed")
    records_failed: int = Field(0, description="Number of records that failed")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")
    errors: List[str] = Field(default_factory=list, description="List of errors if any")


class ShopifyWebhookResponse(BaseModel):
    """Shopify webhook response."""
    
    webhook_id: UUID = Field(..., description="ID of the webhook")
    webhook_name: str = Field(..., description="Name of the webhook")
    status: str = Field(..., description="Webhook status")
    last_triggered: Optional[datetime] = Field(None, description="Last trigger timestamp")
    trigger_count: int = Field(0, description="Number of times triggered")
    success_rate: float = Field(0.0, description="Success rate percentage")


class ShopifyMetricsResponse(BaseModel):
    """Shopify metrics response."""
    
    store_id: UUID = Field(..., description="ID of the Shopify store")
    store_name: str = Field(..., description="Name of the Shopify store")
    metrics: Dict[str, Any] = Field(..., description="Metrics data")
    time_range: Dict[str, datetime] = Field(..., description="Time range for metrics")
    aggregation_level: str = Field(..., description="Aggregation level used")


class ShopifyAnalyticsResponse(BaseModel):
    """Shopify analytics response."""
    
    analysis_id: UUID = Field(default_factory=uuid4, description="ID of the analysis")
    analysis_type: str = Field(..., description="Type of analysis performed")
    store_id: Optional[UUID] = Field(None, description="ID of the Shopify store")
    results: Dict[str, Any] = Field(..., description="Analysis results")
    insights: List[str] = Field(default_factory=list, description="Key insights")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    forecast_data: Optional[Dict[str, Any]] = Field(None, description="Forecast data if requested")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
