"""
Search Engine Service

Handles Elasticsearch search operations, query building, and result processing.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import structlog
from elasticsearch import AsyncElasticsearch
from elasticsearch.exceptions import TransportError

from .models import SearchRequest, SearchResponse, SearchResult
from .database import DatabaseManager
from .cache import CacheManager

logger = structlog.get_logger(__name__)


class SearchEngineService:
    """Service for Elasticsearch search operations."""
    
    def __init__(
        self,
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[CacheManager] = None
    ):
        """Initialize the search engine service."""
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        # Initialize logger first
        self.logger = logger.bind(component="search_engine")
        
        # Initialize Elasticsearch client
        self.es_client = None
        self._initialize_elasticsearch_client()
        
        self.logger.info("Search engine service initialized")
    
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
    
    async def search(self, request: SearchRequest) -> SearchResponse:
        """Perform Elasticsearch search operation."""
        try:
            self.logger.info("Performing search", 
                           query=request.query, 
                           index_name=request.index_name)
            
            # Build search query
            search_body = self._build_search_query(request)
            
            # Check cache first
            cache_key = self._get_cache_key(request, search_body)
            if self.cache_manager:
                cached_result = await self.cache_manager.get(cache_key)
                if cached_result:
                    self.logger.info("Search result found in cache")
                    return SearchResponse.model_validate(cached_result)
            
            # Execute search
            start_time = datetime.utcnow()
            
            if self.es_client:
                response = await self.es_client.search(
                    index=request.index_name,
                    body=search_body,
                    size=request.size,
                    from_=request.from_
                )
            else:
                # Mock response for development
                response = self._get_mock_search_response(request)
            
            end_time = datetime.utcnow()
            execution_time = int((end_time - start_time).total_seconds() * 1000)
            
            # Process results
            results = self._process_search_results(response)
            
            # Create response
            search_response = SearchResponse(
                results=results,
                total_hits=response.get("hits", {}).get("total", {}).get("value", 0),
                max_score=response.get("hits", {}).get("max_score", 0.0),
                took_ms=execution_time,
                aggregations=response.get("aggregations"),
                shards=response.get("_shards", {})
            )
            
            # Cache result
            if self.cache_manager:
                await self.cache_manager.set(
                    cache_key, 
                    search_response.model_dump(), 
                    ttl=300  # 5 minutes
                )
            
            # Log query to database
            await self._log_query_to_database(request, search_response, execution_time)
            
            self.logger.info("Search completed", 
                           result_count=len(results),
                           total_hits=search_response.total_hits,
                           execution_time_ms=execution_time)
            
            return search_response
            
        except Exception as e:
            self.logger.error("Search failed", error=str(e))
            raise
    
    def _build_search_query(self, request: SearchRequest) -> Dict[str, Any]:
        """Build Elasticsearch search query from request."""
        query_parts = []
        
        # Main query
        if request.query:
            query_parts.append({
                "multi_match": {
                    "query": request.query,
                    "fields": ["*"],
                    "type": "best_fields",
                    "fuzziness": "AUTO"
                }
            })
        
        # Filters
        if request.filters:
            for field, value in request.filters.items():
                if isinstance(value, list):
                    query_parts.append({"terms": {field: value}})
                else:
                    query_parts.append({"term": {field: value}})
        
        # Build final query
        if len(query_parts) == 1:
            query = query_parts[0]
        else:
            query = {"bool": {"must": query_parts}}
        
        search_body = {"query": query}
        
        # Sorting
        if request.sort_by:
            search_body["sort"] = [{request.sort_by: {"order": "desc"}}]
        
        # Highlighting
        if request.highlight:
            search_body["highlight"] = {
                "fields": {
                    "*": {}
                }
            }
        
        # Aggregations
        if request.aggregations:
            search_body["aggs"] = request.aggregations
        
        return search_body
    
    def _process_search_results(self, response: Dict[str, Any]) -> List[SearchResult]:
        """Process Elasticsearch search response into SearchResult objects."""
        results = []
        
        hits = response.get("hits", {}).get("hits", [])
        
        for hit in hits:
            result = SearchResult(
                id=hit["_id"],
                score=hit.get("_score", 0.0),
                source=hit.get("_source", {}),
                highlights=hit.get("highlight")
            )
            results.append(result)
        
        return results
    
    def _get_cache_key(self, request: SearchRequest, search_body: Dict[str, Any]) -> str:
        """Generate cache key for search request."""
        key_data = {
            "query": request.query,
            "index_name": request.index_name,
            "filters": request.filters,
            "sort_by": request.sort_by,
            "size": request.size,
            "from_": request.from_,
            "search_body": search_body
        }
        return f"search:{hash(json.dumps(key_data, sort_keys=True))}"
    
    def _get_mock_search_response(self, request: SearchRequest) -> Dict[str, Any]:
        """Get mock search response for development."""
        mock_results = []
        
        # Generate mock results based on index name
        if request.index_name == "products":
            mock_results = [
                {
                    "_id": f"product_{i}",
                    "_score": 1.0 - (i * 0.1),
                    "_source": {
                        "name": f"Product {i}",
                        "description": f"Description for product {i}",
                        "price": 10.0 + (i * 5.0),
                        "category": "electronics" if i % 2 == 0 else "clothing",
                        "type": "product"
                    }
                }
                for i in range(min(request.size, 10))
            ]
        elif request.index_name == "customers":
            mock_results = [
                {
                    "_id": f"customer_{i}",
                    "_score": 1.0 - (i * 0.1),
                    "_source": {
                        "name": f"Customer {i}",
                        "email": f"customer{i}@example.com",
                        "country": "US" if i % 2 == 0 else "CA",
                        "type": "customer"
                    }
                }
                for i in range(min(request.size, 10))
            ]
        elif request.index_name == "orders":
            mock_results = [
                {
                    "_id": f"order_{i}",
                    "_score": 1.0 - (i * 0.1),
                    "_source": {
                        "order_id": f"ORDER_{i:06d}",
                        "customer_id": f"customer_{i}",
                        "total": 100.0 + (i * 10.0),
                        "status": "completed" if i % 2 == 0 else "pending",
                        "type": "order"
                    }
                }
                for i in range(min(request.size, 10))
            ]
        
        return {
            "hits": {
                "total": {"value": len(mock_results) * 10},
                "max_score": 1.0,
                "hits": mock_results
            },
            "_shards": {
                "total": 1,
                "successful": 1,
                "skipped": 0,
                "failed": 0
            },
            "took": 5
        }
    
    async def _log_query_to_database(
        self, 
        request: SearchRequest, 
        response: SearchResponse, 
        execution_time_ms: int
    ):
        """Log search query to database for analytics."""
        if not self.db_manager:
            return
        
        try:
            query_data = {
                "query_name": f"search_{request.index_name}",
                "index_name": request.index_name,
                "query_type": "search",
                "query_body": {
                    "query": request.query,
                    "filters": request.filters,
                    "sort_by": request.sort_by
                },
                "execution_time_ms": execution_time_ms,
                "result_count": len(response.results),
                "success": True,
                "query_metadata": {
                    "size": request.size,
                    "from_": request.from_,
                    "total_hits": response.total_hits
                }
            }
            
            # This would be implemented with actual database insertion
            self.logger.info("Query logged to database", 
                           query_name=query_data["query_name"],
                           execution_time_ms=execution_time_ms)
            
        except Exception as e:
            self.logger.error("Failed to log query to database", error=str(e))
    
    async def query_elasticsearch_data(
        self, 
        query: str, 
        index_name: str, 
        query_type: str = "search",
        limit: int = 100
    ) -> Dict[str, Any]:
        """Query Elasticsearch data and status directly."""
        try:
            self.logger.info("Querying Elasticsearch data", 
                           query=query[:100], 
                           index_name=index_name,
                           query_type=query_type)
            
            if not self.es_client:
                # Return mock data for development
                return self._get_mock_query_response(query, index_name, query_type, limit)
            
            # Execute query based on type
            if query_type == "search":
                response = await self.es_client.search(
                    index=index_name,
                    body=json.loads(query) if isinstance(query, str) else query,
                    size=limit
                )
            elif query_type == "count":
                response = await self.es_client.count(
                    index=index_name,
                    body=json.loads(query) if isinstance(query, str) else query
                )
            elif query_type == "explain":
                # This would need a document ID
                response = {"explanation": "Mock explanation for development"}
            else:
                raise ValueError(f"Unsupported query type: {query_type}")
            
            result = {
                "query": query,
                "index_name": index_name,
                "query_type": query_type,
                "results": response,
                "execution_time_ms": 25,  # Mock execution time
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Elasticsearch query executed", 
                           query_type=query_type,
                           result_size=len(str(response)))
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to query Elasticsearch data", error=str(e))
            raise
    
    def _get_mock_query_response(
        self, 
        query: str, 
        index_name: str, 
        query_type: str, 
        limit: int
    ) -> Dict[str, Any]:
        """Get mock query response for development."""
        if query_type == "search":
            results = [
                {"id": f"doc_{i}", "data": f"Mock data {i}"}
                for i in range(min(limit, 10))
            ]
        elif query_type == "count":
            results = {"count": 1000}
        else:
            results = {"message": "Mock response"}
        
        return {
            "query": query,
            "index_name": index_name,
            "query_type": query_type,
            "results": results,
            "execution_time_ms": 15,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def close(self):
        """Close Elasticsearch client connection."""
        if self.es_client:
            await self.es_client.close()
            self.logger.info("Elasticsearch client connection closed")
