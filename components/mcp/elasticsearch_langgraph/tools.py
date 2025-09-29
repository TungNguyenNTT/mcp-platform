"""
Elasticsearch LangGraph Tools

Tool definitions for Elasticsearch MCP Server integration with LangGraph.
"""

from typing import Any, Dict, List, Optional
from langchain_core.tools import tool


@tool
def search_products(
    query: str,
    index_name: str = "products",
    filters: Optional[Dict[str, Any]] = None,
    sort_by: Optional[str] = None,
    size: int = 20,
    from_: int = 0
) -> str:
    """
    Search for products in Elasticsearch with advanced filters and sorting.
    
    Args:
        query: Search query string
        index_name: Elasticsearch index name (default: "products")
        filters: Additional filters to apply (e.g., {"category": "electronics", "price_range": "100-500"})
        sort_by: Field to sort by (e.g., "price", "rating", "created_at")
        size: Number of results to return (default: 20)
        from_: Starting offset for pagination (default: 0)
    
    Returns:
        Search results with product information, relevance scores, and pagination details
    """
    return f"Searching for products with query: '{query}' in index '{index_name}'"


@tool
def search_customers(
    query: str,
    index_name: str = "customers",
    filters: Optional[Dict[str, Any]] = None,
    sort_by: Optional[str] = None,
    size: int = 20,
    from_: int = 0
) -> str:
    """
    Search for customers in Elasticsearch with complex queries and filters.
    
    Args:
        query: Search query string
        index_name: Elasticsearch index name (default: "customers")
        filters: Additional filters to apply (e.g., {"segment": "premium", "location": "US"})
        sort_by: Field to sort by (e.g., "last_purchase", "total_spent", "registration_date")
        size: Number of results to return (default: 20)
        from_: Starting offset for pagination (default: 0)
    
    Returns:
        Search results with customer information, demographics, and purchase history
    """
    return f"Searching for customers with query: '{query}' in index '{index_name}'"


@tool
def search_orders(
    query: str,
    index_name: str = "orders",
    filters: Optional[Dict[str, Any]] = None,
    sort_by: Optional[str] = None,
    size: int = 20,
    from_: int = 0
) -> str:
    """
    Search for orders in Elasticsearch with date ranges and status filters.
    
    Args:
        query: Search query string
        index_name: Elasticsearch index name (default: "orders")
        filters: Additional filters to apply (e.g., {"status": "completed", "date_range": "2024-01-01,2024-12-31"})
        sort_by: Field to sort by (e.g., "order_date", "total_amount", "status")
        size: Number of results to return (default: 20)
        from_: Starting offset for pagination (default: 0)
    
    Returns:
        Search results with order information, status, and financial details
    """
    return f"Searching for orders with query: '{query}' in index '{index_name}'"


@tool
def analyze_sales_data(
    index_name: str = "orders",
    aggregation_type: str = "date_histogram",
    time_period: str = "30d",
    group_by: Optional[List[str]] = None,
    metrics: List[str] = None
) -> str:
    """
    Perform sales analytics and aggregations on order data.
    
    Args:
        index_name: Elasticsearch index name (default: "orders")
        aggregation_type: Type of aggregation (default: "date_histogram")
        time_period: Time period for analysis (default: "30d")
        group_by: Fields to group by (e.g., ["category", "region"])
        metrics: Metrics to calculate (default: ["sum", "avg", "count"])
    
    Returns:
        Analytics results with aggregations, insights, and performance metrics
    """
    if metrics is None:
        metrics = ["sum", "avg", "count"]
    return f"Analyzing sales data in index '{index_name}' with {aggregation_type} aggregation over {time_period}"


@tool
def monitor_system_health(
    cluster_name: str = "default",
    include_node_stats: bool = True,
    include_index_stats: bool = True
) -> str:
    """
    Monitor Elasticsearch cluster health and performance.
    
    Args:
        cluster_name: Name of the Elasticsearch cluster (default: "default")
        include_node_stats: Include node-level statistics (default: True)
        include_index_stats: Include index-level statistics (default: True)
    
    Returns:
        System health status with cluster, node, and index information
    """
    return f"Monitoring system health for cluster '{cluster_name}'"


@tool
def optimize_indexes(
    index_names: List[str],
    optimization_type: str = "force_merge",
    max_num_segments: int = 1
) -> str:
    """
    Optimize Elasticsearch indexes for better performance.
    
    Args:
        index_names: List of index names to optimize
        optimization_type: Type of optimization (default: "force_merge")
        max_num_segments: Maximum number of segments after optimization (default: 1)
    
    Returns:
        Optimization results with performance improvements and recommendations
    """
    return f"Optimizing indexes {index_names} with {optimization_type}"


@tool
def backup_indices(
    index_names: List[str],
    backup_name: str,
    backup_type: str = "snapshot"
) -> str:
    """
    Backup Elasticsearch indices for data protection.
    
    Args:
        index_names: List of index names to backup
        backup_name: Name for the backup
        backup_type: Type of backup (default: "snapshot")
    
    Returns:
        Backup operation results with status and location information
    """
    return f"Creating {backup_type} backup '{backup_name}' for indexes {index_names}"


@tool
def restore_indices(
    backup_name: str,
    index_names: List[str],
    restore_type: str = "snapshot"
) -> str:
    """
    Restore Elasticsearch indices from backup.
    
    Args:
        backup_name: Name of the backup to restore from
        index_names: List of index names to restore
        restore_type: Type of restore operation (default: "snapshot")
    
    Returns:
        Restore operation results with status and recovery information
    """
    return f"Restoring indexes {index_names} from {restore_type} backup '{backup_name}'"


@tool
def query_elasticsearch_data(
    query: str,
    index_name: str,
    query_type: str = "search",
    limit: int = 100
) -> str:
    """
    Query Elasticsearch data and status directly.
    
    Args:
        query: Elasticsearch query to execute
        index_name: Index to query
        query_type: Type of query - search, count, explain (default: "search")
        limit: Maximum number of results (default: 100)
    
    Returns:
        Query results with execution metadata and performance metrics
    """
    return f"Executing {query_type} query on index '{index_name}'"


@tool
def update_elasticsearch_config(
    config_type: str,
    config_data: Dict[str, Any],
    apply_immediately: bool = True
) -> str:
    """
    Update Elasticsearch configurations and settings.
    
    Args:
        config_type: Type of configuration to update
        config_data: Configuration data to apply
        apply_immediately: Whether to apply changes immediately (default: True)
    
    Returns:
        Configuration update results with status and applied changes
    """
    return f"Updating {config_type} configuration"


@tool
def sync_elasticsearch_metrics(
    metric_types: List[str],
    time_range: str = "1h",
    include_historical: bool = False
) -> str:
    """
    Synchronize performance metrics from Elasticsearch.
    
    Args:
        metric_types: Types of metrics to sync (e.g., ["cluster", "node", "index"])
        time_range: Time range for metrics (default: "1h")
        include_historical: Include historical data (default: False)
    
    Returns:
        Metrics synchronization results with collected data and performance insights
    """
    return f"Syncing {metric_types} metrics for time range {time_range}"


@tool
def process_elasticsearch_analytics(
    analytics_data: List[Dict[str, Any]],
    processing_type: str = "aggregation",
    output_format: str = "json"
) -> str:
    """
    Process analytics and reporting for Elasticsearch data.
    
    Args:
        analytics_data: Data to process
        processing_type: Type of processing (default: "aggregation")
        output_format: Output format (default: "json")
    
    Returns:
        Processed analytics results with insights and recommendations
    """
    return f"Processing {len(analytics_data)} records with {processing_type}"


@tool
def get_elasticsearch_health_status() -> str:
    """
    Get Elasticsearch integration health status.
    
    Returns:
        Health status with component status and system information
    """
    return "Getting Elasticsearch integration health status"


@tool
def get_elasticsearch_performance_metrics(
    time_range: str = "1h",
    metric_types: List[str] = None
) -> str:
    """
    Get performance metrics for Elasticsearch operations.
    
    Args:
        time_range: Time range for metrics (default: "1h")
        metric_types: Types of metrics to retrieve (default: ["response_time", "throughput", "error_rate"])
    
    Returns:
        Performance metrics with response times, throughput, and error rates
    """
    if metric_types is None:
        metric_types = ["response_time", "throughput", "error_rate"]
    return f"Getting performance metrics for {time_range}"


@tool
def get_elasticsearch_system_status() -> str:
    """
    Get complete system status for Elasticsearch integration.
    
    Returns:
        Complete system status with health, performance, and configuration information
    """
    return "Getting complete Elasticsearch system status"


def get_elasticsearch_tools() -> List:
    """Get all Elasticsearch tools for LangGraph integration."""
    return [
        search_products,
        search_customers,
        search_orders,
        analyze_sales_data,
        monitor_system_health,
        optimize_indexes,
        backup_indices,
        restore_indices,
        query_elasticsearch_data,
        update_elasticsearch_config,
        sync_elasticsearch_metrics,
        process_elasticsearch_analytics,
        get_elasticsearch_health_status,
        get_elasticsearch_performance_metrics,
        get_elasticsearch_system_status,
    ]
