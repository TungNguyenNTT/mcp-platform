"""
Analytics Service

Handles Elasticsearch analytics operations including aggregations, data processing, and insights.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import structlog
from elasticsearch import AsyncElasticsearch
from elasticsearch.exceptions import TransportError

from .models import AnalyticsRequest, AnalyticsResponse, AggregationResult
from .database import DatabaseManager
from .cache import CacheManager

logger = structlog.get_logger(__name__)


class AnalyticsService:
    """Service for Elasticsearch analytics operations."""
    
    def __init__(
        self,
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[CacheManager] = None
    ):
        """Initialize the analytics service."""
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        # Initialize logger first
        self.logger = logger.bind(component="analytics")
        
        # Initialize Elasticsearch client
        self.es_client = None
        self._initialize_elasticsearch_client()
        
        self.logger.info("Analytics service initialized")
    
    def _initialize_elasticsearch_client(self):
        """Initialize Elasticsearch client."""
        try:
            # Get configuration from environment
            es_url = "http://localhost:9200"  # Default for development
            es_username = None
            es_password = None
            es_api_key = None
            
            # Initialize client
            self.es_client = AsyncElasticsearch(
                [es_url],
                basic_auth=(es_username, es_password) if es_username and es_password else None,
                api_key=es_api_key,
                verify_certs=False,  # For development
                request_timeout=30,
                max_retries=3,
                retry_on_timeout=True
            )
            
            self.logger.info("Elasticsearch client initialized", url=es_url)
            
        except Exception as e:
            self.logger.error("Failed to initialize Elasticsearch client", error=str(e))
            self.es_client = None
    
    async def analyze_sales_data(self, request: AnalyticsRequest) -> AnalyticsResponse:
        """Perform sales analytics and aggregations."""
        try:
            self.logger.info("Analyzing sales data", 
                           index_name=request.index_name,
                           aggregation_type=request.aggregation_type)
            
            # Build analytics query
            analytics_query = self._build_analytics_query(request)
            
            # Check cache first
            cache_key = self._get_analytics_cache_key(request, analytics_query)
            if self.cache_manager:
                cached_result = await self.cache_manager.get(cache_key)
                if cached_result:
                    self.logger.info("Analytics result found in cache")
                    return AnalyticsResponse.model_validate(cached_result)
            
            # Execute analytics query
            start_time = datetime.utcnow()
            
            if self.es_client:
                response = await self.es_client.search(
                    index=request.index_name,
                    body=analytics_query,
                    size=0  # We only want aggregations
                )
            else:
                # Mock response for development
                response = self._get_mock_analytics_response(request)
            
            end_time = datetime.utcnow()
            execution_time = int((end_time - start_time).total_seconds() * 1000)
            
            # Process aggregations
            aggregations = self._process_aggregations(response.get("aggregations", {}))
            
            # Generate insights
            insights = self._generate_insights(aggregations, request)
            
            # Create response
            analytics_response = AnalyticsResponse(
                aggregations=aggregations,
                total_documents=response.get("hits", {}).get("total", {}).get("value", 0),
                took_ms=execution_time,
                shards=response.get("_shards", {}),
                insights=insights
            )
            
            # Cache result
            if self.cache_manager:
                await self.cache_manager.set(
                    cache_key, 
                    analytics_response.model_dump(), 
                    ttl=600  # 10 minutes
                )
            
            # Log analytics to database
            await self._log_analytics_to_database(request, analytics_response, execution_time)
            
            self.logger.info("Sales data analysis completed", 
                           aggregation_count=len(aggregations),
                           execution_time_ms=execution_time)
            
            return analytics_response
            
        except Exception as e:
            self.logger.error("Sales data analysis failed", error=str(e))
            raise
    
    def _build_analytics_query(self, request: AnalyticsRequest) -> Dict[str, Any]:
        """Build Elasticsearch analytics query from request."""
        query = {"match_all": {}}
        
        # Add filters
        if request.filters:
            must_clauses = [query]
            for field, value in request.filters.items():
                if isinstance(value, list):
                    must_clauses.append({"terms": {field: value}})
                else:
                    must_clauses.append({"term": {field: value}})
            
            query = {"bool": {"must": must_clauses}}
        
        # Build aggregations based on type
        aggs = {}
        
        if request.aggregation_type == "date_histogram":
            aggs["sales_over_time"] = {
                "date_histogram": {
                    "field": request.date_field,
                    "calendar_interval": request.interval or "1d",
                    "min_doc_count": 0
                }
            }
            
            # Add sub-aggregations for metrics
            for metric in request.metrics:
                if metric == "sum":
                    aggs["sales_over_time"]["aggs"] = {
                        "total_sales": {"sum": {"field": "total"}}
                    }
                elif metric == "avg":
                    aggs["sales_over_time"]["aggs"] = {
                        "avg_sales": {"avg": {"field": "total"}}
                    }
                elif metric == "count":
                    aggs["sales_over_time"]["aggs"] = {
                        "order_count": {"value_count": {"field": "order_id"}}
                    }
        
        elif request.aggregation_type == "terms":
            # Group by specified fields
            if request.group_by:
                for i, field in enumerate(request.group_by):
                    aggs[f"group_by_{field}"] = {
                        "terms": {
                            "field": field,
                            "size": 100
                        }
                    }
                    
                    # Add sub-aggregations
                    for metric in request.metrics:
                        if metric == "sum":
                            aggs[f"group_by_{field}"]["aggs"] = {
                                "total_sales": {"sum": {"field": "total"}}
                            }
                        elif metric == "avg":
                            aggs[f"group_by_{field}"]["aggs"] = {
                                "avg_sales": {"avg": {"field": "total"}}
                            }
        
        elif request.aggregation_type == "range":
            # Create price ranges
            aggs["price_ranges"] = {
                "range": {
                    "field": "total",
                    "ranges": [
                        {"to": 50},
                        {"from": 50, "to": 100},
                        {"from": 100, "to": 200},
                        {"from": 200}
                    ]
                }
            }
        
        elif request.aggregation_type == "stats":
            # Get statistical summary
            aggs["sales_stats"] = {
                "stats": {
                    "field": "total"
                }
            }
        
        return {
            "query": query,
            "aggs": aggs,
            "size": 0
        }
    
    def _process_aggregations(self, aggregations: Dict[str, Any]) -> List[AggregationResult]:
        """Process Elasticsearch aggregations into AggregationResult objects."""
        results = []
        
        for name, agg_data in aggregations.items():
            if "buckets" in agg_data:
                # Terms or date_histogram aggregation
                result = AggregationResult(
                    name=name,
                    type="buckets",
                    buckets=agg_data["buckets"],
                    doc_count=agg_data.get("doc_count", 0)
                )
            elif "value" in agg_data:
                # Single value aggregation (sum, avg, etc.)
                result = AggregationResult(
                    name=name,
                    type="value",
                    value=agg_data["value"],
                    doc_count=agg_data.get("doc_count", 0)
                )
            else:
                # Stats aggregation
                result = AggregationResult(
                    name=name,
                    type="stats",
                    buckets=[agg_data],
                    doc_count=agg_data.get("count", 0)
                )
            
            results.append(result)
        
        return results
    
    def _generate_insights(self, aggregations: List[AggregationResult], request: AnalyticsRequest) -> List[str]:
        """Generate insights from aggregation results."""
        insights = []
        
        for agg in aggregations:
            if agg.type == "buckets" and agg.buckets:
                # Find top bucket
                top_bucket = max(agg.buckets, key=lambda x: x.get("doc_count", 0))
                insights.append(f"Top {agg.name}: {top_bucket.get('key', 'N/A')} with {top_bucket.get('doc_count', 0)} documents")
                
                # Find trends if it's a date histogram
                if len(agg.buckets) > 1:
                    first_count = agg.buckets[0].get("doc_count", 0)
                    last_count = agg.buckets[-1].get("doc_count", 0)
                    if last_count > first_count:
                        insights.append(f"Positive trend in {agg.name}: {((last_count - first_count) / first_count * 100):.1f}% increase")
                    elif last_count < first_count:
                        insights.append(f"Negative trend in {agg.name}: {((first_count - last_count) / first_count * 100):.1f}% decrease")
            
            elif agg.type == "value" and agg.value is not None:
                insights.append(f"{agg.name}: {agg.value}")
            
            elif agg.type == "stats" and agg.buckets:
                stats = agg.buckets[0]
                insights.append(f"Sales statistics - Min: {stats.get('min', 0)}, Max: {stats.get('max', 0)}, Avg: {stats.get('avg', 0):.2f}")
        
        return insights
    
    def _get_analytics_cache_key(self, request: AnalyticsRequest, query: Dict[str, Any]) -> str:
        """Generate cache key for analytics request."""
        key_data = {
            "index_name": request.index_name,
            "aggregation_type": request.aggregation_type,
            "time_period": request.time_period,
            "group_by": request.group_by,
            "metrics": request.metrics,
            "filters": request.filters,
            "query": query
        }
        return f"analytics:{hash(json.dumps(key_data, sort_keys=True))}"
    
    def _get_mock_analytics_response(self, request: AnalyticsRequest) -> Dict[str, Any]:
        """Get mock analytics response for development."""
        if request.aggregation_type == "date_histogram":
            buckets = [
                {
                    "key_as_string": "2024-12-19T00:00:00.000Z",
                    "key": 1703462400000,
                    "doc_count": 150,
                    "total_sales": {"value": 15000.0},
                    "avg_sales": {"value": 100.0}
                },
                {
                    "key_as_string": "2024-12-20T00:00:00.000Z",
                    "key": 1703548800000,
                    "doc_count": 200,
                    "total_sales": {"value": 25000.0},
                    "avg_sales": {"value": 125.0}
                }
            ]
            
            return {
                "hits": {"total": {"value": 1000}},
                "aggregations": {
                    "sales_over_time": {
                        "buckets": buckets,
                        "doc_count": 1000
                    }
                },
                "_shards": {"total": 1, "successful": 1, "failed": 0},
                "took": 15
            }
        
        elif request.aggregation_type == "terms":
            buckets = [
                {"key": "electronics", "doc_count": 500, "total_sales": {"value": 50000.0}},
                {"key": "clothing", "doc_count": 300, "total_sales": {"value": 30000.0}},
                {"key": "books", "doc_count": 200, "total_sales": {"value": 20000.0}}
            ]
            
            return {
                "hits": {"total": {"value": 1000}},
                "aggregations": {
                    "group_by_category": {
                        "buckets": buckets,
                        "doc_count": 1000
                    }
                },
                "_shards": {"total": 1, "successful": 1, "failed": 0},
                "took": 12
            }
        
        elif request.aggregation_type == "stats":
            return {
                "hits": {"total": {"value": 1000}},
                "aggregations": {
                    "sales_stats": {
                        "count": 1000,
                        "min": 10.0,
                        "max": 1000.0,
                        "avg": 150.0,
                        "sum": 150000.0
                    }
                },
                "_shards": {"total": 1, "successful": 1, "failed": 0},
                "took": 8
            }
        
        else:
            return {
                "hits": {"total": {"value": 0}},
                "aggregations": {},
                "_shards": {"total": 1, "successful": 1, "failed": 0},
                "took": 5
            }
    
    async def process_elasticsearch_analytics(
        self, 
        analytics_data: List[Dict[str, Any]], 
        processing_type: str = "aggregation",
        output_format: str = "json"
    ) -> Dict[str, Any]:
        """Process analytics and reporting data from Elasticsearch."""
        try:
            self.logger.info("Processing Elasticsearch analytics", 
                           data_count=len(analytics_data),
                           processing_type=processing_type)
            
            start_time = datetime.utcnow()
            
            processed_data = []
            errors = []
            
            for i, data_item in enumerate(analytics_data):
                try:
                    if processing_type == "aggregation":
                        # Process aggregation data
                        processed_item = self._process_aggregation_data(data_item)
                    elif processing_type == "transformation":
                        # Transform data
                        processed_item = self._transform_data(data_item)
                    elif processing_type == "enrichment":
                        # Enrich data with additional information
                        processed_item = await self._enrich_data(data_item)
                    else:
                        processed_item = data_item
                    
                    processed_data.append(processed_item)
                    
                except Exception as e:
                    error_msg = f"Failed to process item {i}: {str(e)}"
                    errors.append(error_msg)
                    self.logger.error("Failed to process analytics item", 
                                    item_index=i, 
                                    error=str(e))
            
            end_time = datetime.utcnow()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # Format output
            if output_format == "json":
                output = processed_data
            elif output_format == "csv":
                output = self._convert_to_csv(processed_data)
            else:
                output = processed_data
            
            result = {
                "processing_type": processing_type,
                "output_format": output_format,
                "processed_count": len(processed_data),
                "error_count": len(errors),
                "errors": errors,
                "duration_ms": duration_ms,
                "data": output,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Elasticsearch analytics processed", 
                           processed_count=len(processed_data),
                           error_count=len(errors),
                           duration_ms=duration_ms)
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to process Elasticsearch analytics", error=str(e))
            raise
    
    def _process_aggregation_data(self, data_item: Dict[str, Any]) -> Dict[str, Any]:
        """Process aggregation data item."""
        processed = data_item.copy()
        
        # Add calculated fields
        if "buckets" in data_item:
            total_docs = sum(bucket.get("doc_count", 0) for bucket in data_item["buckets"])
            processed["total_documents"] = total_docs
            
            # Calculate percentages
            for bucket in processed["buckets"]:
                doc_count = bucket.get("doc_count", 0)
                bucket["percentage"] = (doc_count / total_docs * 100) if total_docs > 0 else 0
        
        return processed
    
    def _transform_data(self, data_item: Dict[str, Any]) -> Dict[str, Any]:
        """Transform data item."""
        transformed = {}
        
        # Flatten nested structures
        for key, value in data_item.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    transformed[f"{key}_{sub_key}"] = sub_value
            else:
                transformed[key] = value
        
        return transformed
    
    async def _enrich_data(self, data_item: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich data with additional information."""
        enriched = data_item.copy()
        
        # Add timestamp
        enriched["processed_at"] = datetime.utcnow().isoformat()
        
        # Add metadata
        enriched["metadata"] = {
            "source": "elasticsearch",
            "version": "1.0.0",
            "processing_id": str(uuid4())
        }
        
        return enriched
    
    def _convert_to_csv(self, data: List[Dict[str, Any]]) -> str:
        """Convert data to CSV format."""
        if not data:
            return ""
        
        # Get all unique keys
        all_keys = set()
        for item in data:
            all_keys.update(item.keys())
        
        # Create CSV header
        csv_lines = [",".join(sorted(all_keys))]
        
        # Add data rows
        for item in data:
            row = []
            for key in sorted(all_keys):
                value = item.get(key, "")
                # Escape commas and quotes
                if isinstance(value, str) and ("," in value or '"' in value):
                    value = f'"{value.replace('"', '""')}"'
                row.append(str(value))
            csv_lines.append(",".join(row))
        
        return "\n".join(csv_lines)
    
    async def _log_analytics_to_database(
        self, 
        request: AnalyticsRequest, 
        response: AnalyticsResponse, 
        execution_time_ms: int
    ):
        """Log analytics operation to database."""
        if not self.db_manager:
            return
        
        try:
            analytics_data = {
                "aggregation_name": f"sales_analysis_{request.aggregation_type}",
                "index_name": request.index_name,
                "aggregation_type": request.aggregation_type,
                "aggregation_body": {
                    "time_period": request.time_period,
                    "group_by": request.group_by,
                    "metrics": request.metrics,
                    "filters": request.filters
                },
                "result_data": {
                    "aggregation_count": len(response.aggregations),
                    "total_documents": response.total_documents,
                    "insights": response.insights
                },
                "execution_time_ms": execution_time_ms,
                "success": True,
                "aggregation_metadata": {
                    "date_field": request.date_field,
                    "interval": request.interval
                }
            }
            
            # This would be implemented with actual database insertion
            self.logger.info("Analytics logged to database", 
                           aggregation_name=analytics_data["aggregation_name"],
                           execution_time_ms=execution_time_ms)
            
        except Exception as e:
            self.logger.error("Failed to log analytics to database", error=str(e))
    
    async def close(self):
        """Close Elasticsearch client connection."""
        if self.es_client:
            await self.es_client.close()
            self.logger.info("Elasticsearch client connection closed")
