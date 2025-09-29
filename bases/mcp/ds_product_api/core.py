"""
DS Product API MCP Server
Provides comprehensive DS Product API integration with all 100+ endpoints across 8 controllers.
"""

import asyncio
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from contextlib import asynccontextmanager

from fastmcp import FastMCP
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import structlog

# Import business logic components
from components.mcp.ds_product_api.core import DSProductAPIService
from components.mcp.ds_product_api.database import DatabaseManager, DatabaseConfig
from components.mcp.ds_product_api.cache import CacheManager, CacheConfig
from components.mcp.ds_product_api.models import (
    ProductImportRequest,
    ProductMappingRequest,
    ProductUpdateRequest,
    BulkUpdateRequest,
    ProductListingRequest,
    AIOptimizationRequest,
    ChannelUpdateRequest,
    ProductSearchRequest,
    SourceProductRequest,
    KeywordRequest,
    ServiceRequest,
    SurveyRequest,
    SnapshotRequest,
    CampaignRequest,
    ProductInteractionRequest,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


class DSProductAPIMCPServer:
    """DS Product API MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "DS Product API MCP Server", db_manager: Optional[DatabaseManager] = None, cache_manager: Optional[CacheManager] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        self.service = DSProductAPIService(db_manager, cache_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for DS Product API."""
        
        # Product Center Controller Tools (78 endpoints)
        @self.mcp.tool()
        async def import_product_from_source(
            source: str = Field(..., description="Source platform (aliexpress, temu, etc.)"),
            product_ids: List[str] = Field(..., description="List of product IDs to import"),
            workplace_id: str = Field(..., description="Workplace ID for the import"),
            import_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Import configuration options")
        ) -> Dict[str, Any]:
            """
            Import products from various sources (AliExpress, Temu, etc.).
            
            Returns comprehensive import details including:
            - Import status and progress
            - Product details and metadata
            - Source platform information
            - Import validation results
            """
            try:
                logger.info("Importing products from source", source=source, product_count=len(product_ids), workplace_id=workplace_id)
                result = await self.service.import_product_from_source(source, product_ids, workplace_id, import_config)
                logger.info("Products imported successfully", source=source, imported_count=result.get('imported_count', 0))
                return result
            except Exception as e:
                logger.error("Failed to import products", source=source, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to import products: {str(e)}")
        
        @self.mcp.tool()
        async def map_product_group(
            product_package_id: str = Field(..., description="Product package ID to map"),
            source_product_id: str = Field(..., description="Source product ID to map from"),
            mapping_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Mapping configuration")
        ) -> Dict[str, Any]:
            """
            Map source products to product groups.
            
            Returns mapping details including:
            - Mapping status and validation
            - Product group assignment
            - Field mapping results
            - Error handling information
            """
            try:
                logger.info("Mapping product group", product_package_id=product_package_id, source_product_id=source_product_id)
                result = await self.service.map_product_group(product_package_id, source_product_id, mapping_config)
                logger.info("Product group mapped successfully", product_package_id=product_package_id)
                return result
            except Exception as e:
                logger.error("Failed to map product group", product_package_id=product_package_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to map product group: {str(e)}")
        
        @self.mcp.tool()
        async def map_product_variant(
            product_package_id: str = Field(..., description="Product package ID"),
            source_product_id: str = Field(..., description="Source product ID"),
            variant_id: str = Field(..., description="Variant ID to map"),
            variant_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Variant mapping configuration")
        ) -> Dict[str, Any]:
            """
            Map product variants to source variants.
            
            Returns variant mapping details including:
            - Variant mapping status
            - Attribute mapping results
            - Validation information
            - Error details if any
            """
            try:
                logger.info("Mapping product variant", product_package_id=product_package_id, variant_id=variant_id)
                result = await self.service.map_product_variant(product_package_id, source_product_id, variant_id, variant_config)
                logger.info("Product variant mapped successfully", product_package_id=product_package_id)
                return result
            except Exception as e:
                logger.error("Failed to map product variant", product_package_id=product_package_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to map product variant: {str(e)}")
        
        @self.mcp.tool()
        async def update_product_package(
            product_id: str = Field(..., description="Product ID to update"),
            product_data: Dict[str, Any] = Field(..., description="Product data to update"),
            update_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Update configuration")
        ) -> Dict[str, Any]:
            """
            Update product package details.
            
            Returns update details including:
            - Update status and validation
            - Updated product information
            - Change tracking information
            - Error handling details
            """
            try:
                logger.info("Updating product package", product_id=product_id, update_fields=list(product_data.keys()))
                result = await self.service.update_product_package(product_id, product_data, update_config)
                logger.info("Product package updated successfully", product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to update product package", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update product package: {str(e)}")
        
        @self.mcp.tool()
        async def bulk_update_products(
            product_updates: List[Dict[str, Any]] = Field(..., description="List of product updates"),
            bulk_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Bulk update configuration")
        ) -> Dict[str, Any]:
            """
            Bulk update multiple products.
            
            Returns bulk update details including:
            - Update status for each product
            - Success and failure counts
            - Error details for failed updates
            - Performance metrics
            """
            try:
                logger.info("Bulk updating products", product_count=len(product_updates))
                result = await self.service.bulk_update_products(product_updates, bulk_config)
                logger.info("Bulk update completed", success_count=result.get('success_count', 0), failure_count=result.get('failure_count', 0))
                return result
            except Exception as e:
                logger.error("Failed to bulk update products", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to bulk update products: {str(e)}")
        
        @self.mcp.tool()
        async def get_mapped_listings(
            filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Filter criteria"),
            pagination: Optional[Dict[str, int]] = Field(default_factory=dict, description="Pagination settings"),
            sorting: Optional[Dict[str, str]] = Field(default_factory=dict, description="Sorting configuration")
        ) -> Dict[str, Any]:
            """
            Get mapped products with filters and pagination.
            
            Returns mapped products including:
            - Product list with metadata
            - Pagination information
            - Filter and sort details
            - Performance metrics
            """
            try:
                logger.info("Getting mapped listings", filters=filters, pagination=pagination)
                result = await self.service.get_mapped_listings(filters, pagination, sorting)
                logger.info("Mapped listings retrieved successfully", product_count=len(result.get('products', [])))
                return result
            except Exception as e:
                logger.error("Failed to get mapped listings", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get mapped listings: {str(e)}")
        
        @self.mcp.tool()
        async def get_imported_listings(
            filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Filter criteria"),
            pagination: Optional[Dict[str, int]] = Field(default_factory=dict, description="Pagination settings")
        ) -> Dict[str, Any]:
            """
            Get imported products with filters.
            
            Returns imported products including:
            - Imported product list
            - Import status information
            - Source platform details
            - Pagination metadata
            """
            try:
                logger.info("Getting imported listings", filters=filters)
                result = await self.service.get_imported_listings(filters, pagination)
                logger.info("Imported listings retrieved successfully", product_count=len(result.get('products', [])))
                return result
            except Exception as e:
                logger.error("Failed to get imported listings", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get imported listings: {str(e)}")
        
        # AI-Powered Features
        @self.mcp.tool()
        async def ai_optimize_content(
            product_id: str = Field(..., description="Product ID to optimize"),
            content_type: str = Field("all", description="Type of content to optimize (title, description, all)"),
            optimization_goals: Optional[List[str]] = Field(default_factory=list, description="Optimization goals"),
            ai_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="AI optimization configuration")
        ) -> Dict[str, Any]:
            """
            AI-powered content optimization for products.
            
            Returns optimization results including:
            - Optimized content variants
            - Optimization scores and metrics
            - AI recommendations
            - Content quality analysis
            """
            try:
                logger.info("AI optimizing content", product_id=product_id, content_type=content_type)
                result = await self.service.ai_optimize_content(product_id, content_type, optimization_goals, ai_config)
                logger.info("Content optimized successfully", product_id=product_id, optimization_score=result.get('optimization_score', 0))
                return result
            except Exception as e:
                logger.error("Failed to AI optimize content", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to AI optimize content: {str(e)}")
        
        @self.mcp.tool()
        async def ai_optimize_image(
            product_id: str = Field(..., description="Product ID to optimize images for"),
            image_urls: List[str] = Field(..., description="List of image URLs to optimize"),
            optimization_type: str = Field("enhance", description="Type of image optimization"),
            ai_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="AI image optimization configuration")
        ) -> Dict[str, Any]:
            """
            AI-powered image optimization for products.
            
            Returns image optimization results including:
            - Optimized image URLs
            - Image quality improvements
            - Optimization metrics
            - AI-generated image variants
            """
            try:
                logger.info("AI optimizing images", product_id=product_id, image_count=len(image_urls))
                result = await self.service.ai_optimize_image(product_id, image_urls, optimization_type, ai_config)
                logger.info("Images optimized successfully", product_id=product_id, optimized_count=result.get('optimized_count', 0))
                return result
            except Exception as e:
                logger.error("Failed to AI optimize images", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to AI optimize images: {str(e)}")
        
        @self.mcp.tool()
        async def ai_setup_selling_price(
            product_id: str = Field(..., description="Product ID to optimize pricing for"),
            pricing_strategy: str = Field("competitive", description="Pricing strategy to use"),
            market_data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Market data for pricing"),
            ai_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="AI pricing configuration")
        ) -> Dict[str, Any]:
            """
            AI-powered pricing optimization for products.
            
            Returns pricing optimization results including:
            - Optimized price recommendations
            - Market analysis and insights
            - Pricing strategy validation
            - Profit margin analysis
            """
            try:
                logger.info("AI setting up selling price", product_id=product_id, pricing_strategy=pricing_strategy)
                result = await self.service.ai_setup_selling_price(product_id, pricing_strategy, market_data, ai_config)
                logger.info("Selling price optimized successfully", product_id=product_id, recommended_price=result.get('recommended_price', 0))
                return result
            except Exception as e:
                logger.error("Failed to AI setup selling price", product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to AI setup selling price: {str(e)}")
        
        # Multi-Channel Management
        @self.mcp.tool()
        async def update_multi_channel(
            product_package_id: str = Field(..., description="Product package ID to update"),
            channel_updates: Dict[str, Dict[str, Any]] = Field(..., description="Channel-specific updates"),
            update_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Multi-channel update configuration")
        ) -> Dict[str, Any]:
            """
            Update product across multiple channels.
            
            Returns multi-channel update results including:
            - Update status for each channel
            - Channel-specific validation results
            - Error handling for failed channels
            - Performance metrics
            """
            try:
                logger.info("Updating multi-channel", product_package_id=product_package_id, channels=list(channel_updates.keys()))
                result = await self.service.update_multi_channel(product_package_id, channel_updates, update_config)
                logger.info("Multi-channel update completed", success_channels=result.get('success_channels', []))
                return result
            except Exception as e:
                logger.error("Failed to update multi-channel", product_package_id=product_package_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update multi-channel: {str(e)}")
        
        @self.mcp.tool()
        async def search_elastic_products(
            query: str = Field(..., description="Search query"),
            filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Search filters"),
            pagination: Optional[Dict[str, int]] = Field(default_factory=dict, description="Pagination settings"),
            search_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Search configuration")
        ) -> Dict[str, Any]:
            """
            Search products using Elasticsearch.
            
            Returns search results including:
            - Matching products with relevance scores
            - Search metadata and facets
            - Pagination information
            - Search performance metrics
            """
            try:
                logger.info("Searching elastic products", query=query, filters=filters)
                result = await self.service.search_elastic_products(query, filters, pagination, search_config)
                logger.info("Elastic search completed", result_count=len(result.get('products', [])))
                return result
            except Exception as e:
                logger.error("Failed to search elastic products", query=query, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to search elastic products: {str(e)}")
        
        # Source Product Controller Tools (15 endpoints)
        @self.mcp.tool()
        async def get_source_product(
            source: str = Field(..., description="Source platform"),
            product_id: str = Field(..., description="Product ID from source"),
            source_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Source-specific configuration")
        ) -> Dict[str, Any]:
            """
            Get product details from source platform.
            
            Returns source product details including:
            - Complete product information
            - Source platform metadata
            - Availability and pricing
            - Supplier information
            """
            try:
                logger.info("Getting source product", source=source, product_id=product_id)
                result = await self.service.get_source_product(source, product_id, source_config)
                logger.info("Source product retrieved successfully", source=source, product_id=product_id)
                return result
            except Exception as e:
                logger.error("Failed to get source product", source=source, product_id=product_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get source product: {str(e)}")
        
        @self.mcp.tool()
        async def find_products_by_image(
            source: str = Field(..., description="Source platform to search"),
            image_data: str = Field(..., description="Base64 encoded image or image URL"),
            search_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Image search configuration")
        ) -> Dict[str, Any]:
            """
            Find products by image search.
            
            Returns image search results including:
            - Matching products with similarity scores
            - Visual similarity analysis
            - Search metadata
            - Product recommendations
            """
            try:
                logger.info("Finding products by image", source=source, image_type=type(image_data).__name__)
                result = await self.service.find_products_by_image(source, image_data, search_config)
                logger.info("Image search completed", match_count=len(result.get('matches', [])))
                return result
            except Exception as e:
                logger.error("Failed to find products by image", source=source, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to find products by image: {str(e)}")
        
        # Keywords Controller Tools (7 endpoints)
        @self.mcp.tool()
        async def get_trending_keywords(
            limit: int = Field(50, description="Maximum number of keywords to return"),
            renewal_flag: bool = Field(False, description="Force refresh of trending data"),
            keyword_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Keyword search configuration")
        ) -> Dict[str, Any]:
            """
            Get trending keywords for product discovery.
            
            Returns trending keywords including:
            - Keyword list with trend scores
            - Category and market analysis
            - Trend direction and velocity
            - Keyword recommendations
            """
            try:
                logger.info("Getting trending keywords", limit=limit, renewal_flag=renewal_flag)
                result = await self.service.get_trending_keywords(limit, renewal_flag, keyword_config)
                logger.info("Trending keywords retrieved successfully", keyword_count=len(result.get('keywords', [])))
                return result
            except Exception as e:
                logger.error("Failed to get trending keywords", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get trending keywords: {str(e)}")
        
        @self.mcp.tool()
        async def suggest_keywords(
            workplace_id: str = Field(..., description="Workplace ID for keyword suggestions"),
            force_refresh: bool = Field(False, description="Force refresh of suggestions"),
            suggestion_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Keyword suggestion configuration")
        ) -> Dict[str, Any]:
            """
            Suggest keywords for products based on workplace context.
            
            Returns keyword suggestions including:
            - Personalized keyword recommendations
            - Category-specific suggestions
            - Search volume and competition data
            - Implementation recommendations
            """
            try:
                logger.info("Suggesting keywords", workplace_id=workplace_id, force_refresh=force_refresh)
                result = await self.service.suggest_keywords(workplace_id, force_refresh, suggestion_config)
                logger.info("Keywords suggested successfully", suggestion_count=len(result.get('suggestions', [])))
                return result
            except Exception as e:
                logger.error("Failed to suggest keywords", workplace_id=workplace_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to suggest keywords: {str(e)}")
        
        # Service Center Controller Tools (4 endpoints)
        @self.mcp.tool()
        async def list_service_requests(
            filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Service request filters"),
            pagination: Optional[Dict[str, int]] = Field(default_factory=dict, description="Pagination settings")
        ) -> Dict[str, Any]:
            """
            List service requests with filtering and pagination.
            
            Returns service requests including:
            - Request list with status information
            - Filter and pagination metadata
            - Request categorization
            - Performance metrics
            """
            try:
                logger.info("Listing service requests", filters=filters)
                result = await self.service.list_service_requests(filters, pagination)
                logger.info("Service requests listed successfully", request_count=len(result.get('requests', [])))
                return result
            except Exception as e:
                logger.error("Failed to list service requests", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to list service requests: {str(e)}")
        
        @self.mcp.tool()
        async def create_service_request(
            service_type: str = Field(..., description="Type of service request"),
            request_data: Dict[str, Any] = Field(..., description="Service request data"),
            request_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Request configuration")
        ) -> Dict[str, Any]:
            """
            Create new service request.
            
            Returns service request creation details including:
            - Created request information
            - Request ID and tracking details
            - Validation results
            - Next steps and recommendations
            """
            try:
                logger.info("Creating service request", service_type=service_type)
                result = await self.service.create_service_request(service_type, request_data, request_config)
                logger.info("Service request created successfully", request_id=result.get('request_id'))
                return result
            except Exception as e:
                logger.error("Failed to create service request", service_type=service_type, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to create service request: {str(e)}")
        
        # Survey Controller Tools (3 endpoints)
        @self.mcp.tool()
        async def submit_survey(
            survey_choices: Dict[str, Any] = Field(..., description="Survey response choices"),
            survey_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Survey configuration")
        ) -> Dict[str, Any]:
            """
            Submit survey responses.
            
            Returns survey submission details including:
            - Submission confirmation
            - Response validation
            - Survey completion status
            - Next steps or recommendations
            """
            try:
                logger.info("Submitting survey", choice_count=len(survey_choices))
                result = await self.service.submit_survey(survey_choices, survey_config)
                logger.info("Survey submitted successfully", submission_id=result.get('submission_id'))
                return result
            except Exception as e:
                logger.error("Failed to submit survey", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to submit survey: {str(e)}")
        
        # Snapshot Controller Tools (3 endpoints)
        @self.mcp.tool()
        async def get_product_snapshot(
            product_package_id: str = Field(..., description="Product package ID to get snapshot for"),
            snapshot_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Snapshot configuration")
        ) -> Dict[str, Any]:
            """
            Get product snapshot for rollback purposes.
            
            Returns product snapshot including:
            - Complete product state at snapshot time
            - Snapshot metadata and timestamps
            - Change tracking information
            - Rollback capabilities
            """
            try:
                logger.info("Getting product snapshot", product_package_id=product_package_id)
                result = await self.service.get_product_snapshot(product_package_id, snapshot_config)
                logger.info("Product snapshot retrieved successfully", product_package_id=product_package_id)
                return result
            except Exception as e:
                logger.error("Failed to get product snapshot", product_package_id=product_package_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get product snapshot: {str(e)}")
        
        # Campaign Controller Tools (2 endpoints)
        @self.mcp.tool()
        async def get_campaign_detail(
            campaign_id: str = Field(..., description="Campaign ID to get details for"),
            campaign_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Campaign configuration")
        ) -> Dict[str, Any]:
            """
            Get campaign details by ID.
            
            Returns campaign details including:
            - Complete campaign information
            - Performance metrics and analytics
            - Target audience and settings
            - Campaign status and timeline
            """
            try:
                logger.info("Getting campaign detail", campaign_id=campaign_id)
                result = await self.service.get_campaign_detail(campaign_id, campaign_config)
                logger.info("Campaign detail retrieved successfully", campaign_id=campaign_id)
                return result
            except Exception as e:
                logger.error("Failed to get campaign detail", campaign_id=campaign_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to get campaign detail: {str(e)}")
        
        # Product Interaction Controller Tools (1 endpoint)
        @self.mcp.tool()
        async def log_product_interaction(
            interaction_data: Dict[str, Any] = Field(..., description="Product interaction data to log"),
            interaction_config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Interaction logging configuration")
        ) -> Dict[str, Any]:
            """
            Log product interactions for analytics and tracking.
            
            Returns interaction logging details including:
            - Logging confirmation and ID
            - Interaction categorization
            - Analytics metadata
            - Tracking setup confirmation
            """
            try:
                logger.info("Logging product interaction", interaction_type=interaction_data.get('type'))
                result = await self.service.log_product_interaction(interaction_data, interaction_config)
                logger.info("Product interaction logged successfully", interaction_id=result.get('interaction_id'))
                return result
            except Exception as e:
                logger.error("Failed to log product interaction", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to log product interaction: {str(e)}")
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and observability tools."""
        
        @self.mcp.tool()
        async def get_ds_api_health_status() -> Dict[str, Any]:
            """
            Get DS Product API integration health status.
            
            Returns health status including:
            - API endpoint availability
            - Response time metrics
            - Error rates and status
            - System component health
            """
            try:
                logger.info("Getting DS API health status")
                result = await self.service.get_ds_api_health_status()
                logger.info("DS API health status retrieved successfully")
                return result
            except Exception as e:
                logger.error("Failed to get DS API health status", error=str(e))
                return {"error": f"Failed to get health status: {str(e)}"}
        
        @self.mcp.tool()
        async def get_ds_api_performance_metrics(
            duration_minutes: int = Field(60, description="Time period for metrics in minutes")
        ) -> Dict[str, Any]:
            """
            Get DS Product API performance metrics.
            
            Returns performance metrics including:
            - Response time statistics
            - Throughput and request rates
            - Error rates by endpoint
            - Resource utilization
            """
            try:
                logger.info("Getting DS API performance metrics", duration_minutes=duration_minutes)
                result = await self.service.get_ds_api_performance_metrics(duration_minutes)
                logger.info("DS API performance metrics retrieved successfully")
                return result
            except Exception as e:
                logger.error("Failed to get DS API performance metrics", error=str(e))
                return {"error": f"Failed to get performance metrics: {str(e)}"}
        
        @self.mcp.tool()
        async def query_ds_api_data(
            query: str = Field(..., description="Query to execute on DS API data"),
            limit: Optional[int] = Field(100, description="Maximum number of results")
        ) -> Dict[str, Any]:
            """
            Query DS Product API data and status.
            
            Returns query results including:
            - Data query results
            - Query execution metadata
            - Performance metrics
            - Error information if any
            """
            try:
                logger.info("Querying DS API data", query=query, limit=limit)
                result = await self.service.query_ds_api_data(query, limit)
                logger.info("DS API data queried successfully", result_count=len(result.get('data', [])))
                return result
            except Exception as e:
                logger.error("Failed to query DS API data", query=query, error=str(e))
                return {"error": f"Failed to query data: {str(e)}"}
        
        @self.mcp.tool()
        async def sync_ds_api_metrics() -> Dict[str, Any]:
            """
            Synchronize performance metrics with DS Product API.
            
            Returns sync status including:
            - Metrics synchronization status
            - Data transfer statistics
            - Error handling information
            - Validation results
            """
            try:
                logger.info("Syncing DS API metrics")
                result = await self.service.sync_ds_api_metrics()
                logger.info("DS API metrics synced successfully")
                return result
            except Exception as e:
                logger.error("Failed to sync DS API metrics", error=str(e))
                return {"error": f"Failed to sync metrics: {str(e)}"}


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Initialize database manager (optional - can be None for mock mode)
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    # Initialize cache manager (optional - can be None for mock mode)
    cache_config = CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    server = DSProductAPIMCPServer(db_manager=db_manager, cache_manager=cache_manager)
    # FastMCP creates its own FastAPI app
    return server.mcp.http_app()


def main():
    """Main entry point for the MCP server."""
    import uvicorn
    
    app = create_app()
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )


if __name__ == "__main__":
    main()
