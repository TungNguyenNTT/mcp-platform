"""
Operational Support Data Models
Defines Pydantic models for operational support operations.
"""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, validator


class InventoryStatus(BaseModel):
    """Inventory status information."""
    
    product_id: str = Field(..., description="Product identifier")
    supplier_id: Optional[UUID] = Field(None, description="Supplier identifier")
    quantity_available: int = Field(..., ge=0, description="Available quantity")
    quantity_reserved: int = Field(..., ge=0, description="Reserved quantity")
    reorder_point: int = Field(..., ge=0, description="Reorder threshold")
    reorder_quantity: int = Field(..., ge=0, description="Reorder quantity")
    unit_cost: Optional[Decimal] = Field(None, description="Unit cost")
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    @property
    def total_quantity(self) -> int:
        """Total quantity (available + reserved)."""
        return self.quantity_available + self.quantity_reserved
    
    @property
    def needs_reorder(self) -> bool:
        """Check if inventory needs reordering."""
        return self.quantity_available <= self.reorder_point


class InventoryAlert(BaseModel):
    """Inventory alert information."""
    
    alert_id: UUID = Field(default_factory=uuid4, description="Alert identifier")
    product_id: str = Field(..., description="Product identifier")
    alert_type: str = Field(..., description="Type of alert")
    severity: str = Field(..., description="Alert severity")
    message: str = Field(..., description="Alert message")
    current_value: Union[int, Decimal] = Field(..., description="Current value")
    threshold_value: Union[int, Decimal] = Field(..., description="Threshold value")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_resolved: bool = Field(False, description="Whether alert is resolved")
    resolved_at: Optional[datetime] = Field(None, description="Resolution timestamp")
    
    @validator('severity')
    def validate_severity(cls, v):
        """Validate severity level."""
        if v not in ['low', 'medium', 'high', 'critical']:
            raise ValueError('Severity must be low, medium, high, or critical')
        return v


class LogisticsOptimization(BaseModel):
    """Logistics optimization recommendations."""
    
    optimization_id: UUID = Field(default_factory=uuid4, description="Optimization identifier")
    route_id: Optional[UUID] = Field(None, description="Route identifier")
    origin_country: str = Field(..., description="Origin country")
    destination_country: str = Field(..., description="Destination country")
    shipping_method: str = Field(..., description="Recommended shipping method")
    estimated_days: int = Field(..., gt=0, description="Estimated delivery days")
    cost_per_kg: Decimal = Field(..., ge=0, description="Cost per kilogram")
    total_cost: Decimal = Field(..., ge=0, description="Total shipping cost")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence in recommendation")
    alternative_routes: List[Dict[str, Any]] = Field(default_factory=list, description="Alternative routes")
    optimization_factors: List[str] = Field(default_factory=list, description="Factors considered")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SupplierPerformance(BaseModel):
    """Supplier performance metrics."""
    
    supplier_id: UUID = Field(..., description="Supplier identifier")
    supplier_name: str = Field(..., description="Supplier name")
    performance_rating: Decimal = Field(..., ge=0, le=5, description="Performance rating (0-5)")
    orders_fulfilled: int = Field(..., ge=0, description="Total orders fulfilled")
    on_time_delivery_rate: float = Field(..., ge=0, le=1, description="On-time delivery rate")
    quality_score: float = Field(..., ge=0, le=5, description="Quality score")
    average_lead_time: float = Field(..., ge=0, description="Average lead time in days")
    cost_efficiency: float = Field(..., ge=0, le=1, description="Cost efficiency score")
    defect_rate: float = Field(..., ge=0, le=1, description="Defect rate")
    response_time_hours: float = Field(..., ge=0, description="Average response time in hours")
    total_value: Decimal = Field(..., ge=0, description="Total value of orders")
    country: str = Field(..., description="Supplier country")
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class OrderFulfillment(BaseModel):
    """Order fulfillment information."""
    
    order_id: UUID = Field(..., description="Order identifier")
    order_number: str = Field(..., description="Order number")
    customer_id: Optional[UUID] = Field(None, description="Customer identifier")
    status: str = Field(..., description="Fulfillment status")
    total_amount: Decimal = Field(..., ge=0, description="Total order amount")
    fulfillment_time_hours: Optional[float] = Field(None, ge=0, description="Fulfillment time in hours")
    shipping_method: Optional[str] = Field(None, description="Shipping method")
    delivery_time_days: Optional[int] = Field(None, ge=0, description="Delivery time in days")
    customer_satisfaction: Optional[float] = Field(None, ge=0, le=5, description="Customer satisfaction score")
    shipping_address: Optional[Dict[str, Any]] = Field(None, description="Shipping address")
    billing_address: Optional[Dict[str, Any]] = Field(None, description="Billing address")
    order_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    fulfillment_date: Optional[datetime] = Field(None, description="Fulfillment completion date")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    @validator('status')
    def validate_status(cls, v):
        """Validate order status."""
        valid_statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled', 'returned']
        if v not in valid_statuses:
            raise ValueError(f'Status must be one of: {", ".join(valid_statuses)}')
        return v


class QualityControl(BaseModel):
    """Quality control inspection information."""
    
    inspection_id: UUID = Field(default_factory=uuid4, description="Inspection identifier")
    product_id: str = Field(..., description="Product identifier")
    batch_number: Optional[str] = Field(None, description="Batch number")
    inspection_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    inspector_id: Optional[UUID] = Field(None, description="Inspector identifier")
    quality_score: Decimal = Field(..., ge=0, le=5, description="Quality score (0-5)")
    defects_found: int = Field(0, ge=0, description="Number of defects found")
    inspection_notes: Optional[str] = Field(None, description="Inspection notes")
    status: str = Field(..., description="Inspection status")
    inspection_duration_minutes: Optional[float] = Field(None, ge=0, description="Inspection duration")
    inspection_type: str = Field("standard", description="Type of inspection")
    country: Optional[str] = Field(None, description="Inspection country")
    supplier_id: Optional[UUID] = Field(None, description="Supplier identifier")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    @validator('status')
    def validate_status(cls, v):
        """Validate inspection status."""
        valid_statuses = ['pending', 'passed', 'failed', 'requires_review']
        if v not in valid_statuses:
            raise ValueError(f'Status must be one of: {", ".join(valid_statuses)}')
        return v


# Update models for API operations
class InventoryUpdate(BaseModel):
    """Inventory update request."""
    
    product_id: str = Field(..., description="Product identifier")
    quantity_change: int = Field(..., description="Quantity change (positive for increase, negative for decrease)")
    reason: str = Field(..., description="Reason for change")
    reference_id: Optional[str] = Field(None, description="Reference ID (order, return, etc.)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class SupplierUpdate(BaseModel):
    """Supplier update request."""
    
    supplier_id: UUID = Field(..., description="Supplier identifier")
    performance_rating: Optional[Decimal] = Field(None, ge=0, le=5, description="Performance rating")
    lead_time_days: Optional[int] = Field(None, ge=0, description="Lead time in days")
    minimum_order_quantity: Optional[int] = Field(None, ge=0, description="Minimum order quantity")
    payment_terms: Optional[str] = Field(None, description="Payment terms")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class OrderUpdate(BaseModel):
    """Order update request."""
    
    order_id: UUID = Field(..., description="Order identifier")
    status: Optional[str] = Field(None, description="New status")
    fulfillment_time_hours: Optional[float] = Field(None, ge=0, description="Fulfillment time")
    shipping_method: Optional[str] = Field(None, description="Shipping method")
    delivery_time_days: Optional[int] = Field(None, ge=0, description="Delivery time")
    customer_satisfaction: Optional[float] = Field(None, ge=0, le=5, description="Customer satisfaction")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class QualityUpdate(BaseModel):
    """Quality control update request."""
    
    inspection_id: UUID = Field(..., description="Inspection identifier")
    quality_score: Optional[Decimal] = Field(None, ge=0, le=5, description="Quality score")
    defects_found: Optional[int] = Field(None, ge=0, description="Defects found")
    status: Optional[str] = Field(None, description="Inspection status")
    inspection_notes: Optional[str] = Field(None, description="Inspection notes")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


# Response models
class InventoryStatusResponse(BaseModel):
    """Inventory status response."""
    
    inventory_items: List[InventoryStatus] = Field(..., description="Inventory items")
    total_items: int = Field(..., description="Total number of items")
    low_stock_items: int = Field(..., description="Number of low stock items")
    out_of_stock_items: int = Field(..., description="Number of out of stock items")
    total_value: Decimal = Field(..., description="Total inventory value")
    alerts: List[InventoryAlert] = Field(default_factory=list, description="Active alerts")
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class LogisticsOptimizationResponse(BaseModel):
    """Logistics optimization response."""
    
    optimizations: List[LogisticsOptimization] = Field(..., description="Optimization recommendations")
    total_optimizations: int = Field(..., description="Total number of optimizations")
    potential_savings: Decimal = Field(..., description="Potential cost savings")
    average_improvement: float = Field(..., description="Average improvement percentage")
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SupplierPerformanceResponse(BaseModel):
    """Supplier performance response."""
    
    suppliers: List[SupplierPerformance] = Field(..., description="Supplier performance data")
    total_suppliers: int = Field(..., description="Total number of suppliers")
    average_performance: float = Field(..., description="Average performance rating")
    top_performers: List[UUID] = Field(default_factory=list, description="Top performing supplier IDs")
    underperformers: List[UUID] = Field(default_factory=list, description="Underperforming supplier IDs")
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class OrderFulfillmentResponse(BaseModel):
    """Order fulfillment response."""
    
    orders: List[OrderFulfillment] = Field(..., description="Order fulfillment data")
    total_orders: int = Field(..., description="Total number of orders")
    pending_orders: int = Field(..., description="Number of pending orders")
    completed_orders: int = Field(..., description="Number of completed orders")
    average_fulfillment_time: float = Field(..., description="Average fulfillment time in hours")
    on_time_delivery_rate: float = Field(..., description="On-time delivery rate")
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class QualityControlResponse(BaseModel):
    """Quality control response."""
    
    inspections: List[QualityControl] = Field(..., description="Quality control inspections")
    total_inspections: int = Field(..., description="Total number of inspections")
    passed_inspections: int = Field(..., description="Number of passed inspections")
    failed_inspections: int = Field(..., description="Number of failed inspections")
    average_quality_score: float = Field(..., description="Average quality score")
    defect_rate: float = Field(..., description="Overall defect rate")
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
