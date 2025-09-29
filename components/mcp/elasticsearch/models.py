"""
Elasticsearch MCP Models

Pydantic models for Elasticsearch operations, requests, and responses.
"""

from datetime import datetime, date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict


class SearchRequest(BaseModel):
    """Request model for Elasticsearch search operations."""
    model_config = ConfigDict(extra="forbid")
    
    query: str = Field(..., description="Search query string")
    index_name: str = Field(..., description="Elasticsearch index name")
    filters: Optional[Dict[str, Any]] = Field(None, description="Additional filters to apply")
    sort_by: Optional[str] = Field(None, description="Field to sort by")
    size: int = Field(20, description="Number of results to return", ge=1, le=10000)
    from_: int = Field(0, description="Starting offset for pagination", ge=0)
    highlight: bool = Field(False, description="Enable search result highlighting")
    aggregations: Optional[Dict[str, Any]] = Field(None, description="Aggregation definitions")


class SearchResult(BaseModel):
    """Individual search result model."""
    model_config = ConfigDict(extra="forbid")
    
    id: str = Field(..., description="Document ID")
    score: float = Field(..., description="Search relevance score")
    source: Dict[str, Any] = Field(..., description="Document source data")
    highlights: Optional[Dict[str, List[str]]] = Field(None, description="Highlighted text snippets")


class SearchResponse(BaseModel):
    """Response model for Elasticsearch search operations."""
    model_config = ConfigDict(extra="forbid")
    
    results: List[SearchResult] = Field(..., description="Search results")
    total_hits: int = Field(..., description="Total number of matching documents")
    max_score: float = Field(..., description="Maximum relevance score")
    took_ms: int = Field(..., description="Query execution time in milliseconds")
    aggregations: Optional[Dict[str, Any]] = Field(None, description="Aggregation results")
    scroll_id: Optional[str] = Field(None, description="Scroll ID for pagination")
    shards: Dict[str, Any] = Field(..., description="Shard information")


class IndexManagementRequest(BaseModel):
    """Request model for index management operations."""
    model_config = ConfigDict(extra="forbid")
    
    index_names: Optional[List[str]] = Field(None, description="Specific indexes to operate on")
    operation: str = Field(..., description="Operation type: create, delete, optimize, backup, restore")
    mapping: Optional[Dict[str, Any]] = Field(None, description="Index mapping configuration")
    settings: Optional[Dict[str, Any]] = Field(None, description="Index settings")
    optimization_type: Optional[str] = Field(None, description="Type of optimization")
    max_num_segments: Optional[int] = Field(None, description="Maximum number of segments after merge")
    backup_name: Optional[str] = Field(None, description="Name for backup operation")
    backup_type: Optional[str] = Field(None, description="Type of backup")
    include_settings: Optional[bool] = Field(True, description="Include settings in backup")
    restore_type: Optional[str] = Field(None, description="Type of restore operation")
    overwrite_existing: Optional[bool] = Field(False, description="Overwrite existing indexes")


class IndexInfo(BaseModel):
    """Index information model."""
    model_config = ConfigDict(extra="forbid")
    
    name: str = Field(..., description="Index name")
    health: str = Field(..., description="Index health status")
    status: str = Field(..., description="Index status")
    document_count: int = Field(..., description="Number of documents")
    size_bytes: int = Field(..., description="Index size in bytes")
    shards: int = Field(..., description="Number of shards")
    replicas: int = Field(..., description="Number of replicas")
    created_at: Optional[datetime] = Field(None, description="Index creation time")


class IndexManagementResponse(BaseModel):
    """Response model for index management operations."""
    model_config = ConfigDict(extra="forbid")
    
    operation: str = Field(..., description="Operation performed")
    success: bool = Field(..., description="Operation success status")
    affected_indices: List[str] = Field(..., description="List of affected indices")
    results: Dict[str, Any] = Field(..., description="Operation results")
    duration_ms: int = Field(..., description="Operation duration in milliseconds")
    error_message: Optional[str] = Field(None, description="Error message if operation failed")


class AnalyticsRequest(BaseModel):
    """Request model for analytics operations."""
    model_config = ConfigDict(extra="forbid")
    
    index_name: str = Field(..., description="Elasticsearch index name")
    aggregation_type: str = Field(..., description="Type of aggregation")
    time_period: str = Field("1d", description="Time period for aggregation")
    group_by: Optional[List[str]] = Field(None, description="Fields to group by")
    metrics: List[str] = Field(["count"], description="Metrics to calculate")
    filters: Optional[Dict[str, Any]] = Field(None, description="Additional filters")
    date_field: str = Field("@timestamp", description="Date field for time-based aggregations")
    interval: Optional[str] = Field(None, description="Time interval for date histograms")


class AggregationResult(BaseModel):
    """Aggregation result model."""
    model_config = ConfigDict(extra="forbid")
    
    name: str = Field(..., description="Aggregation name")
    type: str = Field(..., description="Aggregation type")
    buckets: List[Dict[str, Any]] = Field(..., description="Aggregation buckets")
    value: Optional[Union[float, int]] = Field(None, description="Single value result")
    doc_count: int = Field(..., description="Document count")


class AnalyticsResponse(BaseModel):
    """Response model for analytics operations."""
    model_config = ConfigDict(extra="forbid")
    
    aggregations: List[AggregationResult] = Field(..., description="Aggregation results")
    total_documents: int = Field(..., description="Total documents analyzed")
    took_ms: int = Field(..., description="Query execution time in milliseconds")
    shards: Dict[str, Any] = Field(..., description="Shard information")
    insights: List[str] = Field(default_factory=list, description="Generated insights")


class MonitoringRequest(BaseModel):
    """Request model for monitoring operations."""
    model_config = ConfigDict(extra="forbid")
    
    cluster_name: Optional[str] = Field(None, description="Elasticsearch cluster name")
    include_node_stats: bool = Field(True, description="Include individual node statistics")
    include_index_stats: bool = Field(True, description="Include index statistics")
    include_cluster_health: bool = Field(True, description="Include cluster health information")
    metric_types: List[str] = Field(["cluster", "node", "index"], description="Types of metrics to collect")


class NodeInfo(BaseModel):
    """Node information model."""
    model_config = ConfigDict(extra="forbid")
    
    name: str = Field(..., description="Node name")
    role: str = Field(..., description="Node role")
    status: str = Field(..., description="Node status")
    cpu_percent: float = Field(..., description="CPU usage percentage")
    memory_percent: float = Field(..., description="Memory usage percentage")
    disk_usage_percent: float = Field(..., description="Disk usage percentage")
    heap_used_percent: float = Field(..., description="Heap usage percentage")


class ClusterHealth(BaseModel):
    """Cluster health information model."""
    model_config = ConfigDict(extra="forbid")
    
    status: str = Field(..., description="Cluster health status")
    number_of_nodes: int = Field(..., description="Number of nodes")
    number_of_data_nodes: int = Field(..., description="Number of data nodes")
    active_primary_shards: int = Field(..., description="Number of active primary shards")
    active_shards: int = Field(..., description="Number of active shards")
    relocating_shards: int = Field(..., description="Number of relocating shards")
    initializing_shards: int = Field(..., description="Number of initializing shards")
    unassigned_shards: int = Field(..., description="Number of unassigned shards")


class MonitoringResponse(BaseModel):
    """Response model for monitoring operations."""
    model_config = ConfigDict(extra="forbid")
    
    cluster_health: Optional[ClusterHealth] = Field(None, description="Cluster health information")
    nodes: List[NodeInfo] = Field(default_factory=list, description="Node information")
    indices: List[IndexInfo] = Field(default_factory=list, description="Index information")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Monitoring timestamp")
    recommendations: List[str] = Field(default_factory=list, description="Performance recommendations")


class DataSyncRequest(BaseModel):
    """Request model for data synchronization operations."""
    model_config = ConfigDict(extra="forbid")
    
    source_index: str = Field(..., description="Source index name")
    target_index: str = Field(..., description="Target index name")
    sync_type: str = Field("incremental", description="Type of sync: full, incremental")
    batch_size: int = Field(1000, description="Batch size for data transfer", ge=1, le=10000)
    filters: Optional[Dict[str, Any]] = Field(None, description="Filters to apply during sync")
    transform_script: Optional[str] = Field(None, description="Script to transform data during sync")
    force_refresh: bool = Field(False, description="Force refresh even if data is recent")


class DataSyncResponse(BaseModel):
    """Response model for data synchronization operations."""
    model_config = ConfigDict(extra="forbid")
    
    sync_id: str = Field(default_factory=lambda: str(uuid4()), description="Sync operation ID")
    source_index: str = Field(..., description="Source index name")
    target_index: str = Field(..., description="Target index name")
    status: str = Field(..., description="Sync status")
    documents_processed: int = Field(..., description="Number of documents processed")
    documents_synced: int = Field(..., description="Number of documents successfully synced")
    duration_ms: int = Field(..., description="Sync duration in milliseconds")
    error_count: int = Field(0, description="Number of errors encountered")
    errors: List[str] = Field(default_factory=list, description="Error messages")


class ElasticsearchConfig(BaseModel):
    """Elasticsearch configuration model."""
    model_config = ConfigDict(extra="forbid")
    
    url: str = Field(..., description="Elasticsearch cluster URL")
    username: Optional[str] = Field(None, description="Username for authentication")
    password: Optional[str] = Field(None, description="Password for authentication")
    api_key: Optional[str] = Field(None, description="API key for authentication")
    verify_certs: bool = Field(True, description="Verify SSL certificates")
    ca_certs: Optional[str] = Field(None, description="Path to CA certificates")
    timeout: int = Field(30, description="Request timeout in seconds")
    max_retries: int = Field(3, description="Maximum number of retries")
    retry_on_timeout: bool = Field(True, description="Retry on timeout")


class HealthStatus(BaseModel):
    """Health status model."""
    model_config = ConfigDict(extra="forbid")
    
    status: str = Field(..., description="Overall health status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Health check timestamp")
    components: Dict[str, Dict[str, Any]] = Field(..., description="Component health status")
    elasticsearch: Dict[str, Any] = Field(..., description="Elasticsearch specific health info")
    uptime_seconds: int = Field(..., description="Service uptime in seconds")


class MetricsSummary(BaseModel):
    """Metrics summary model."""
    model_config = ConfigDict(extra="forbid")
    
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Metrics timestamp")
    duration_minutes: int = Field(..., description="Metrics collection duration")
    search_metrics: Dict[str, Any] = Field(..., description="Search operation metrics")
    index_metrics: Dict[str, Any] = Field(..., description="Index operation metrics")
    cluster_metrics: Dict[str, Any] = Field(..., description="Cluster metrics")
    performance_metrics: Dict[str, Any] = Field(..., description="Performance metrics")


class PerformanceRecommendation(BaseModel):
    """Performance recommendation model."""
    model_config = ConfigDict(extra="forbid")
    
    area: str = Field(..., description="Area of recommendation")
    issue: str = Field(..., description="Issue description")
    current_value: str = Field(..., description="Current value")
    recommendation: str = Field(..., description="Recommendation")
    priority: str = Field(..., description="Priority level: high, medium, low")
    expected_impact: Optional[str] = Field(None, description="Expected impact of the recommendation")


class SystemStatus(BaseModel):
    """System status model."""
    model_config = ConfigDict(extra="forbid")
    
    system_overview: Dict[str, Any] = Field(..., description="System overview information")
    components: Dict[str, Dict[str, Any]] = Field(..., description="Component status")
    metrics: Dict[str, Any] = Field(..., description="System metrics")
    elasticsearch_info: Dict[str, Any] = Field(..., description="Elasticsearch specific information")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Status timestamp")
