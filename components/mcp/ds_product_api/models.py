"""
DS Product API Data Models

This module contains Pydantic models for the DS Product API MCP server,
including request/response models for all 8 controllers and 100+ endpoints.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict


# Product Center Controller Models (78 endpoints)

class ProductImportRequest(BaseModel):
    """Product import request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    source: str = Field(..., description="Source platform (aliexpress, temu, etc.)")
    product_ids: List[str] = Field(..., description="List of product IDs to import")
    workplace_id: str = Field(..., description="Workplace ID for the import")
    import_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Import configuration")


class ProductMappingRequest(BaseModel):
    """Product mapping request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    product_package_id: str = Field(..., description="Product package ID to map")
    source_product_id: str = Field(..., description="Source product ID to map from")
    mapping_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Mapping configuration")


class ProductUpdateRequest(BaseModel):
    """Product update request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    product_id: str = Field(..., description="Product ID to update")
    product_data: Dict[str, Any] = Field(..., description="Product data to update")
    update_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Update configuration")


class BulkUpdateRequest(BaseModel):
    """Bulk update request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    product_updates: List[Dict[str, Any]] = Field(..., description="List of product updates")
    bulk_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Bulk update configuration")


class ProductListingRequest(BaseModel):
    """Product listing request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Filter criteria")
    pagination: Optional[Dict[str, int]] = Field(default_factory=dict, description="Pagination settings")
    sorting: Optional[Dict[str, str]] = Field(default_factory=dict, description="Sorting configuration")


class AIOptimizationRequest(BaseModel):
    """AI optimization request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    product_id: str = Field(..., description="Product ID to optimize")
    optimization_type: str = Field(..., description="Type of optimization (content, image, pricing)")
    optimization_goals: Optional[List[str]] = Field(default_factory=list, description="Optimization goals")
    ai_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="AI configuration")


class ChannelUpdateRequest(BaseModel):
    """Channel update request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    product_package_id: str = Field(..., description="Product package ID to update")
    channel_updates: Dict[str, Dict[str, Any]] = Field(..., description="Channel-specific updates")
    update_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Update configuration")


class ProductSearchRequest(BaseModel):
    """Product search request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    query: str = Field(..., description="Search query")
    filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Search filters")
    pagination: Optional[Dict[str, int]] = Field(default_factory=dict, description="Pagination settings")
    search_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Search configuration")


# Source Product Controller Models (15 endpoints)

class SourceProductRequest(BaseModel):
    """Source product request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    source: str = Field(..., description="Source platform")
    product_id: str = Field(..., description="Product ID from source")
    source_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Source configuration")


class ImageSearchRequest(BaseModel):
    """Image search request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    source: str = Field(..., description="Source platform to search")
    image_data: str = Field(..., description="Base64 encoded image or image URL")
    search_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Search configuration")


# Keywords Controller Models (7 endpoints)

class KeywordRequest(BaseModel):
    """Keyword request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    workplace_id: Optional[str] = Field(None, description="Workplace ID for context")
    limit: int = Field(50, description="Maximum number of results")
    force_refresh: bool = Field(False, description="Force refresh of data")
    keyword_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Keyword configuration")


# Service Center Controller Models (4 endpoints)

class ServiceRequest(BaseModel):
    """Service request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    service_type: str = Field(..., description="Type of service request")
    request_data: Dict[str, Any] = Field(..., description="Service request data")
    request_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Request configuration")


# Survey Controller Models (3 endpoints)

class SurveyRequest(BaseModel):
    """Survey request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    survey_choices: Dict[str, Any] = Field(..., description="Survey response choices")
    survey_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Survey configuration")


# Snapshot Controller Models (3 endpoints)

class SnapshotRequest(BaseModel):
    """Snapshot request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    product_package_id: str = Field(..., description="Product package ID")
    snapshot_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Snapshot configuration")


# Campaign Controller Models (2 endpoints)

class CampaignRequest(BaseModel):
    """Campaign request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    campaign_id: str = Field(..., description="Campaign ID")
    campaign_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Campaign configuration")


# Product Interaction Controller Models (1 endpoint)

class ProductInteractionRequest(BaseModel):
    """Product interaction request model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    interaction_data: Dict[str, Any] = Field(..., description="Product interaction data")
    interaction_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Interaction configuration")


# Response Models

class APIResponse(BaseModel):
    """Standard API response model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    success: bool = Field(..., description="Request success status")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")
    message: Optional[str] = Field(None, description="Response message")
    error: Optional[str] = Field(None, description="Error message if any")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    request_id: Optional[str] = Field(None, description="Request ID for tracking")


class ProductDetails(BaseModel):
    """Product details model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: str = Field(..., description="Product ID")
    title: str = Field(..., description="Product title")
    description: str = Field(..., description="Product description")
    price: Decimal = Field(..., description="Product price")
    category: str = Field(..., description="Product category")
    images: List[str] = Field(default_factory=list, description="Product images")
    variants: List[Dict[str, Any]] = Field(default_factory=list, description="Product variants")
    source_data: Optional[Dict[str, Any]] = Field(None, description="Source platform data")
    ai_insights: Optional[Dict[str, Any]] = Field(None, description="AI-generated insights")
    performance_metrics: Optional[Dict[str, Any]] = Field(None, description="Performance metrics")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ImportResult(BaseModel):
    """Product import result model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    imported_count: int = Field(..., description="Number of products imported")
    failed_count: int = Field(..., description="Number of products failed to import")
    products: List[ProductDetails] = Field(default_factory=list, description="Imported products")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="Import errors")
    import_metadata: Optional[Dict[str, Any]] = Field(None, description="Import metadata")


class SearchResult(BaseModel):
    """Search result model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    products: List[ProductDetails] = Field(default_factory=list, description="Matching products")
    total_count: int = Field(..., description="Total number of matches")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Page size")
    facets: Optional[Dict[str, Any]] = Field(None, description="Search facets")
    search_metadata: Optional[Dict[str, Any]] = Field(None, description="Search metadata")


class AIOptimizationResult(BaseModel):
    """AI optimization result model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    optimization_score: float = Field(..., description="Optimization quality score")
    optimized_content: Dict[str, Any] = Field(..., description="Optimized content")
    recommendations: List[str] = Field(default_factory=list, description="AI recommendations")
    confidence_score: float = Field(..., description="AI confidence score")
    optimization_metadata: Optional[Dict[str, Any]] = Field(None, description="Optimization metadata")


class ChannelUpdateResult(BaseModel):
    """Channel update result model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    success_channels: List[str] = Field(default_factory=list, description="Successfully updated channels")
    failed_channels: List[str] = Field(default_factory=list, description="Failed to update channels")
    channel_results: Dict[str, Dict[str, Any]] = Field(default_factory=dict, description="Per-channel results")
    update_metadata: Optional[Dict[str, Any]] = Field(None, description="Update metadata")


class HealthStatus(BaseModel):
    """Health status model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    status: str = Field(..., description="Overall health status")
    components: Dict[str, Dict[str, Any]] = Field(..., description="Component health status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Health check timestamp")
    response_time_ms: Optional[float] = Field(None, description="Response time in milliseconds")


class PerformanceMetrics(BaseModel):
    """Performance metrics model."""
    
    model_config = ConfigDict(from_attributes=True)
    
    response_time_p50: float = Field(..., description="50th percentile response time")
    response_time_p95: float = Field(..., description="95th percentile response time")
    response_time_p99: float = Field(..., description="99th percentile response time")
    error_rate: float = Field(..., description="Error rate percentage")
    throughput: float = Field(..., description="Requests per second")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Metrics timestamp")
