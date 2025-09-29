"""
Integration Servers Data Models

This module contains Pydantic models for the Integration Servers MCP server,
including request/response models for various integration operations.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict


class IntegrationPlatform(BaseModel):
    """Integration platform model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    platform_name: str = Field(..., description="Name of the integration platform")
    platform_type: str = Field(..., description="Type of platform (ecommerce, payment, shipping, etc.)")
    platform_version: Optional[str] = Field(None, description="Platform API version")
    integration_config: Dict[str, Any] = Field(..., description="Platform-specific configuration")
    credentials: Dict[str, Any] = Field(..., description="Platform credentials and API keys")
    is_active: bool = Field(True, description="Whether the integration is active")
    last_sync: Optional[datetime] = Field(None, description="Last synchronization timestamp")
    sync_frequency_minutes: int = Field(60, description="Sync frequency in minutes")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    platform_data: Optional[Dict[str, Any]] = Field(None, description="Additional platform data")


class IntegrationMapping(BaseModel):
    """Integration field mapping model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    platform_id: UUID = Field(..., description="ID of the integration platform")
    source_field: str = Field(..., description="Source field name")
    target_field: str = Field(..., description="Target field name")
    mapping_type: str = Field(..., description="Type of mapping (direct, transform, etc.)")
    transformation_rules: Optional[Dict[str, Any]] = Field(None, description="Field transformation rules")
    is_active: bool = Field(True, description="Whether the mapping is active")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    mapping_data: Optional[Dict[str, Any]] = Field(None, description="Additional mapping data")


class DataSyncJob(BaseModel):
    """Data synchronization job model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    job_name: str = Field(..., description="Name of the sync job")
    platform_id: UUID = Field(..., description="ID of the integration platform")
    job_type: str = Field(..., description="Type of sync job (full, incremental, etc.)")
    job_config: Dict[str, Any] = Field(..., description="Job configuration")
    job_status: str = Field("pending", description="Current job status")
    started_at: Optional[datetime] = Field(None, description="Job start timestamp")
    completed_at: Optional[datetime] = Field(None, description="Job completion timestamp")
    records_processed: int = Field(0, description="Number of records processed")
    records_failed: int = Field(0, description="Number of records that failed")
    error_details: Optional[Dict[str, Any]] = Field(None, description="Error details if any")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    job_data: Optional[Dict[str, Any]] = Field(None, description="Additional job data")


class IntegrationWebhook(BaseModel):
    """Integration webhook model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    webhook_name: str = Field(..., description="Name of the webhook")
    platform_id: UUID = Field(..., description="ID of the integration platform")
    webhook_url: str = Field(..., description="Webhook endpoint URL")
    webhook_secret: Optional[str] = Field(None, description="Webhook secret for validation")
    webhook_events: List[str] = Field(..., description="List of webhook events")
    is_active: bool = Field(True, description="Whether the webhook is active")
    last_triggered: Optional[datetime] = Field(None, description="Last webhook trigger timestamp")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    webhook_data: Optional[Dict[str, Any]] = Field(None, description="Additional webhook data")


class IntegrationLog(BaseModel):
    """Integration log model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID = Field(default_factory=uuid4)
    platform_id: UUID = Field(..., description="ID of the integration platform")
    log_type: str = Field(..., description="Type of log entry")
    log_message: str = Field(..., description="Log message")
    log_level: str = Field(..., description="Log level (INFO, WARN, ERROR, DEBUG)")
    log_data: Optional[Dict[str, Any]] = Field(None, description="Additional log data")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    log_metadata: Optional[Dict[str, Any]] = Field(None, description="Log metadata")


# Request/Response Models

class EcommerceIntegrationRequest(BaseModel):
    """E-commerce platform integration request."""
    
    platform_name: str = Field(..., description="Name of the e-commerce platform")
    platform_type: str = Field("ecommerce_platform", description="Platform type")
    api_credentials: Dict[str, str] = Field(..., description="API credentials")
    integration_config: Dict[str, Any] = Field(default_factory=dict, description="Integration configuration")
    webhook_events: List[str] = Field(default_factory=list, description="Webhook events to subscribe to")
    sync_frequency_minutes: int = Field(60, description="Sync frequency in minutes")


class PaymentIntegrationRequest(BaseModel):
    """Payment processor integration request."""
    
    platform_name: str = Field(..., description="Name of the payment processor")
    platform_type: str = Field("payment_processor", description="Platform type")
    api_credentials: Dict[str, str] = Field(..., description="API credentials")
    integration_config: Dict[str, Any] = Field(default_factory=dict, description="Integration configuration")
    webhook_events: List[str] = Field(default_factory=list, description="Webhook events to subscribe to")
    sync_frequency_minutes: int = Field(30, description="Sync frequency in minutes")


class ShippingIntegrationRequest(BaseModel):
    """Shipping provider integration request."""
    
    platform_name: str = Field(..., description="Name of the shipping provider")
    platform_type: str = Field("shipping_provider", description="Platform type")
    api_credentials: Dict[str, str] = Field(..., description="API credentials")
    integration_config: Dict[str, Any] = Field(default_factory=dict, description="Integration configuration")
    webhook_events: List[str] = Field(default_factory=list, description="Webhook events to subscribe to")
    sync_frequency_minutes: int = Field(120, description="Sync frequency in minutes")


class DataSyncRequest(BaseModel):
    """Data synchronization request."""
    
    platform_id: UUID = Field(..., description="ID of the integration platform")
    sync_type: str = Field("incremental", description="Type of sync (full, incremental)")
    sync_config: Dict[str, Any] = Field(default_factory=dict, description="Sync configuration")
    force_sync: bool = Field(False, description="Force sync even if recent sync exists")
    record_filters: Optional[Dict[str, Any]] = Field(None, description="Record filters for selective sync")


class WebhookManagementRequest(BaseModel):
    """Webhook management request."""
    
    platform_id: UUID = Field(..., description="ID of the integration platform")
    webhook_name: str = Field(..., description="Name of the webhook")
    webhook_url: str = Field(..., description="Webhook endpoint URL")
    webhook_events: List[str] = Field(..., description="List of webhook events")
    webhook_secret: Optional[str] = Field(None, description="Webhook secret for validation")
    is_active: bool = Field(True, description="Whether the webhook is active")


class IntegrationQueryRequest(BaseModel):
    """Integration data query request."""
    
    platform_id: Optional[UUID] = Field(None, description="Filter by platform ID")
    platform_type: Optional[str] = Field(None, description="Filter by platform type")
    query: str = Field(..., description="SQL query to execute")
    limit: int = Field(100, description="Maximum number of results")
    offset: int = Field(0, description="Number of results to skip")


class IntegrationMetricsRequest(BaseModel):
    """Integration metrics request."""
    
    platform_id: Optional[UUID] = Field(None, description="Filter by platform ID")
    start_date: datetime = Field(..., description="Start date for metrics")
    end_date: datetime = Field(..., description="End date for metrics")
    metric_types: List[str] = Field(default_factory=list, description="Types of metrics to retrieve")
    aggregation_level: str = Field("hourly", description="Aggregation level (hourly, daily, weekly)")


class IntegrationAnalyticsRequest(BaseModel):
    """Integration analytics request."""
    
    platform_id: Optional[UUID] = Field(None, description="Filter by platform ID")
    analysis_type: str = Field(..., description="Type of analysis to perform")
    start_date: datetime = Field(..., description="Start date for analysis")
    end_date: datetime = Field(..., description="End date for analysis")
    analysis_config: Dict[str, Any] = Field(default_factory=dict, description="Analysis configuration")
    include_forecast: bool = Field(False, description="Include forecasting in analysis")


# Response Models

class IntegrationResponse(BaseModel):
    """Base integration response."""
    
    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Response message")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")
    errors: List[str] = Field(default_factory=list, description="List of errors if any")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class IntegrationListResponse(BaseModel):
    """Integration list response."""
    
    integrations: List[IntegrationPlatform] = Field(..., description="List of integrations")
    total_count: int = Field(..., description="Total number of integrations")
    page: int = Field(1, description="Current page number")
    page_size: int = Field(100, description="Number of items per page")
    has_next: bool = Field(False, description="Whether there are more pages")


class SyncJobResponse(BaseModel):
    """Sync job response."""
    
    job_id: UUID = Field(..., description="ID of the sync job")
    status: str = Field(..., description="Current job status")
    progress: float = Field(0.0, description="Job progress percentage")
    records_processed: int = Field(0, description="Number of records processed")
    records_failed: int = Field(0, description="Number of records that failed")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")
    errors: List[str] = Field(default_factory=list, description="List of errors if any")


class WebhookResponse(BaseModel):
    """Webhook response."""
    
    webhook_id: UUID = Field(..., description="ID of the webhook")
    webhook_name: str = Field(..., description="Name of the webhook")
    status: str = Field(..., description="Webhook status")
    last_triggered: Optional[datetime] = Field(None, description="Last trigger timestamp")
    trigger_count: int = Field(0, description="Number of times triggered")
    success_rate: float = Field(0.0, description="Success rate percentage")


class IntegrationMetricsResponse(BaseModel):
    """Integration metrics response."""
    
    platform_id: UUID = Field(..., description="ID of the integration platform")
    platform_name: str = Field(..., description="Name of the integration platform")
    metrics: Dict[str, Any] = Field(..., description="Metrics data")
    time_range: Dict[str, datetime] = Field(..., description="Time range for metrics")
    aggregation_level: str = Field(..., description="Aggregation level used")


class IntegrationAnalyticsResponse(BaseModel):
    """Integration analytics response."""
    
    analysis_id: UUID = Field(default_factory=uuid4, description="ID of the analysis")
    analysis_type: str = Field(..., description="Type of analysis performed")
    platform_id: Optional[UUID] = Field(None, description="ID of the integration platform")
    results: Dict[str, Any] = Field(..., description="Analysis results")
    insights: List[str] = Field(default_factory=list, description="Key insights")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    forecast_data: Optional[Dict[str, Any]] = Field(None, description="Forecast data if requested")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
