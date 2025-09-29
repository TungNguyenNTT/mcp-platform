# DS Product API - API Deep Dive & LangGraph/MCP Mapping

## Executive Summary

This document provides a comprehensive analysis of all existing APIs in the DS Product API system and maps them to the new LangGraph & MCP architecture. The current system has 100+ API endpoints across 15+ controllers, handling complex e-commerce operations, AI-powered features, and multi-platform integrations.

## Current API Architecture Overview

### API Structure
- **Base URL**: `/api/v1/`
- **Authentication**: Laravel Sanctum (Bearer Token)
- **Response Format**: Standardized JSON with `status`, `success`, `data` fields
- **Error Handling**: Centralized error codes and messages
- **Rate Limiting**: Per-user and per-endpoint limits

### Controllers & Endpoints Analysis

## 1. Product Center Controller (78 endpoints)

### Core Product Management APIs

#### 1.1 Product Import & Creation
- **`POST /api/v1/product-center/import/{source}`**
  - **Current Logic**: Import products from various sources (AliExpress, Temu, etc.)
  - **Request**: `source`, `product_ids`, `workplace_id`
  - **Response**: Import status, product details
  - **LangGraph Mapping**: `ProductImportAgent` → `ImportWorkflow`
  - **MCP Server**: `ProductSourceMCP` (AliExpress, Temu, etc.)

#### 1.2 Product Mapping & Variants
- **`POST /api/v1/product-center/map-group/{productPackageId}`**
  - **Current Logic**: Map source products to product groups
  - **Request**: `source_product_id`, `product_package_id`
  - **Response**: Mapping status, product details
  - **LangGraph Mapping**: `ProductMappingAgent` → `MappingWorkflow`
  - **MCP Server**: `ProductMappingMCP`

- **`POST /api/v1/product-center/map-variant/{productPackageId}`**
  - **Current Logic**: Map product variants to source variants
  - **Request**: `source_product_id`, `variant_id`
  - **Response**: Variant mapping status
  - **LangGraph Mapping**: `VariantMappingAgent` → `VariantMappingWorkflow`
  - **MCP Server**: `VariantMappingMCP`

#### 1.3 Product Updates & Management
- **`PUT /api/v1/product-center/{productId}`**
  - **Current Logic**: Update product package details
  - **Request**: Product data, pricing, descriptions
  - **Response**: Updated product details
  - **LangGraph Mapping**: `ProductUpdateAgent` → `UpdateWorkflow`
  - **MCP Server**: `ProductUpdateMCP`

- **`POST /api/v1/product-center/bulk-update`**
  - **Current Logic**: Bulk update multiple products
  - **Request**: Array of product updates
  - **Response**: Bulk update status
  - **LangGraph Mapping**: `BulkUpdateAgent` → `BulkUpdateWorkflow`
  - **MCP Server**: `BulkUpdateMCP`

#### 1.4 Product Listing & Filtering
- **`GET /api/v1/product-center/listings-mapped`**
  - **Current Logic**: Get mapped products with filters
  - **Request**: Filters, pagination, sorting
  - **Response**: Paginated product list
  - **LangGraph Mapping**: `ProductListingAgent` → `ListingWorkflow`
  - **MCP Server**: `ProductListingMCP`

- **`GET /api/v1/product-center/listings-imported`**
  - **Current Logic**: Get imported products
  - **Request**: Filters, pagination
  - **Response**: Imported products list
  - **LangGraph Mapping**: `ImportedProductAgent` → `ImportedListingWorkflow`
  - **MCP Server**: `ImportedProductMCP`

#### 1.5 Product Duplication & Splitting
- **`POST /api/v1/product-center/duplicate-product/{productPackageId}`**
  - **Current Logic**: Duplicate existing product
  - **Request**: Duplication settings
  - **Response**: New product details
  - **LangGraph Mapping**: `ProductDuplicationAgent` → `DuplicationWorkflow`
  - **MCP Server**: `ProductDuplicationMCP`

- **`POST /api/v1/product-center/split-product/{productPackageId}`**
  - **Current Logic**: Split product into multiple variants
  - **Request**: Split configuration
  - **Response**: Split status, new products
  - **LangGraph Mapping**: `ProductSplitAgent` → `SplitWorkflow`
  - **MCP Server**: `ProductSplitMCP`

### AI-Powered Features

#### 1.6 AI Content Optimization
- **`POST /api/v1/product-center/ai-enhancer-optimize-content`**
  - **Current Logic**: AI-powered content optimization
  - **Request**: Product content, optimization settings
  - **Response**: Optimized content
  - **LangGraph Mapping**: `AIContentAgent` → `ContentOptimizationWorkflow`
  - **MCP Server**: `AIContentMCP` (OpenAI, Claude)

- **`POST /api/v1/product-center/ai-enhancer-optimize-image`**
  - **Current Logic**: AI-powered image optimization
  - **Request**: Image data, optimization settings
  - **Response**: Optimized images
  - **LangGraph Mapping**: `AIImageAgent` → `ImageOptimizationWorkflow`
  - **MCP Server**: `AIImageMCP` (OpenAI Vision, DALL-E)

- **`POST /api/v1/product-center/ai-enhancer-setup-selling-price`**
  - **Current Logic**: AI-powered pricing optimization
  - **Request**: Product data, pricing rules
  - **Response**: Optimized pricing
  - **LangGraph Mapping**: `AIPricingAgent` → `PricingWorkflow`
  - **MCP Server**: `AIPricingMCP`

- **`POST /api/v1/product-center/ai-enhancer-generate-meta-description`**
  - **Current Logic**: AI-generated meta descriptions
  - **Request**: Product data, style preferences
  - **Response**: Generated meta descriptions
  - **LangGraph Mapping**: `AIMetaAgent` → `MetaGenerationWorkflow`
  - **MCP Server**: `AIMetaMCP`

#### 1.7 Bulk AI Operations
- **`POST /api/v1/product-center/bulk-enhancer-optimize-image`**
  - **Current Logic**: Bulk image optimization
  - **Request**: Array of product IDs
  - **Response**: Bulk optimization status
  - **LangGraph Mapping**: `BulkAIImageAgent` → `BulkImageWorkflow`
  - **MCP Server**: `BulkAIImageMCP`

- **`POST /api/v1/product-center/bulk-enhancer-optimize-content`**
  - **Current Logic**: Bulk content optimization
  - **Request**: Array of product IDs
  - **Response**: Bulk optimization status
  - **LangGraph Mapping**: `BulkAIContentAgent` → `BulkContentWorkflow`
  - **MCP Server**: `BulkAIContentMCP`

### Channel Integration APIs

#### 1.8 Multi-Channel Management
- **`POST /api/v1/product-center/update-center-and-multiple-channel/{productPackageId}`**
  - **Current Logic**: Update product across multiple channels
  - **Request**: Channel-specific updates
  - **Response**: Update status per channel
  - **LangGraph Mapping**: `MultiChannelAgent` → `MultiChannelWorkflow`
  - **MCP Server**: `MultiChannelMCP` (Shopify, TikTok, Facebook, Google)

- **`POST /api/v1/product-center/bulk-update-and-push-multiple-channel`**
  - **Current Logic**: Bulk update and push to multiple channels
  - **Request**: Bulk channel updates
  - **Response**: Bulk update status
  - **LangGraph Mapping**: `BulkMultiChannelAgent` → `BulkMultiChannelWorkflow`
  - **MCP Server**: `BulkMultiChannelMCP`

#### 1.9 Channel-Specific Operations
- **`GET /api/v1/product-center/shopify-product-detail`**
  - **Current Logic**: Get Shopify product details
  - **Request**: Product link
  - **Response**: Shopify product data
  - **LangGraph Mapping**: `ShopifyAgent` → `ShopifyWorkflow`
  - **MCP Server**: `ShopifyMCP`

- **`POST /api/v1/product-center/bulk-update-mapped-on-channel/{channel}`**
  - **Current Logic**: Bulk update products on specific channel
  - **Request**: Channel-specific updates
  - **Response**: Channel update status
  - **LangGraph Mapping**: `ChannelSpecificAgent` → `ChannelSpecificWorkflow`
  - **MCP Server**: `ChannelSpecificMCP`

### Product Search & Discovery

#### 1.10 Elasticsearch Integration
- **`GET /api/v1/product-center/elastic-products`**
  - **Current Logic**: Search products using Elasticsearch
  - **Request**: Search query, filters
  - **Response**: Search results
  - **LangGraph Mapping**: `ProductSearchAgent` → `SearchWorkflow`
  - **MCP Server**: `ElasticsearchMCP`

- **`GET /api/v1/product-center/elastic-product-detail/{esProductId}`**
  - **Current Logic**: Get detailed product from Elasticsearch
  - **Request**: Elasticsearch product ID
  - **Response**: Detailed product data
  - **LangGraph Mapping**: `ProductDetailAgent` → `DetailWorkflow`
  - **MCP Server**: `ElasticsearchDetailMCP`

#### 1.11 Product Comparison & Analysis
- **`GET /api/v1/product-center/compare-products/{productId}`**
  - **Current Logic**: Compare products for analysis
  - **Request**: Product ID
  - **Response**: Comparison data
  - **LangGraph Mapping**: `ProductComparisonAgent` → `ComparisonWorkflow`
  - **MCP Server**: `ProductComparisonMCP`

- **`GET /api/v1/product-center/find-suppliers`**
  - **Current Logic**: Find product suppliers
  - **Request**: Product criteria
  - **Response**: Supplier list
  - **LangGraph Mapping**: `SupplierAgent` → `SupplierWorkflow`
  - **MCP Server**: `SupplierMCP`

## 2. Source Product Controller (15 endpoints)

### Product Source Management

#### 2.1 Source Product Operations
- **`GET /api/v1/source-product/{source}/{productId}`**
  - **Current Logic**: Get product details from source
  - **Request**: Source type, product ID
  - **Response**: Source product data
  - **LangGraph Mapping**: `SourceProductAgent` → `SourceProductWorkflow`
  - **MCP Server**: `SourceProductMCP`

- **`POST /api/v1/source-product/{source}/{productId}`**
  - **Current Logic**: Create product from source
  - **Request**: Source product data
  - **Response**: Created product
  - **LangGraph Mapping**: `SourceProductCreationAgent` → `SourceCreationWorkflow`
  - **MCP Server**: `SourceProductCreationMCP`

#### 2.2 Image & Visual Search
- **`POST /api/v1/source-product/{source}/find-by-images`**
  - **Current Logic**: Find products by image search
  - **Request**: Image file or base64
  - **Response**: Matching products
  - **LangGraph Mapping**: `ImageSearchAgent` → `ImageSearchWorkflow`
  - **MCP Server**: `ImageSearchMCP`

- **`POST /api/v1/source-product/{source}/new-find-related-images`**
  - **Current Logic**: Find related product images
  - **Request**: Product image, search parameters
  - **Response**: Related images
  - **LangGraph Mapping**: `RelatedImageAgent` → `RelatedImageWorkflow`
  - **MCP Server**: `RelatedImageMCP`

#### 2.3 Logistics & Shipping
- **`GET /api/v1/source-product/{source}/{productId}/logistics`**
  - **Current Logic**: Get shipping and logistics info
  - **Request**: Country code, quantity, SKU
  - **Response**: Logistics data
  - **LangGraph Mapping**: `LogisticsAgent` → `LogisticsWorkflow`
  - **MCP Server**: `LogisticsMCP`

#### 2.4 Product Validation
- **`POST /api/v1/source-product/validate-prohibited-product`**
  - **Current Logic**: Validate products against prohibited items
  - **Request**: Product titles
  - **Response**: Validation results
  - **LangGraph Mapping**: `ProductValidationAgent` → `ValidationWorkflow`
  - **MCP Server**: `ProductValidationMCP`

## 3. Keywords Controller (7 endpoints)

### Keyword Management & Discovery

#### 3.1 Keyword Discovery
- **`GET /api/v1/keywords/trending`**
  - **Current Logic**: Get trending keywords
  - **Request**: Limit, renewal flag
  - **Response**: Trending keywords list
  - **LangGraph Mapping**: `TrendingKeywordAgent` → `TrendingKeywordWorkflow`
  - **MCP Server**: `TrendingKeywordMCP`

- **`GET /api/v1/keywords/suggest`**
  - **Current Logic**: Suggest keywords for products
  - **Request**: Workplace ID, force refresh
  - **Response**: Suggested keywords
  - **LangGraph Mapping**: `KeywordSuggestionAgent` → `KeywordSuggestionWorkflow`
  - **MCP Server**: `KeywordSuggestionMCP`

#### 3.2 Product Recommendations
- **`GET /api/v1/keywords/inspired`**
  - **Current Logic**: Get inspired product recommendations
  - **Request**: Workplace ID, refresh flag
  - **Response**: Inspired products
  - **LangGraph Mapping**: `InspiredProductAgent` → `InspiredProductWorkflow`
  - **MCP Server**: `InspiredProductMCP`

- **`GET /api/v1/keywords/personalize`**
  - **Current Logic**: Get personalized product recommendations
  - **Request**: Workplace ID, pagination
  - **Response**: Personalized recommendations
  - **LangGraph Mapping**: `PersonalizedRecommendationAgent` → `PersonalizedWorkflow`
  - **MCP Server**: `PersonalizedRecommendationMCP`

#### 3.3 Onboarding & Related Keywords
- **`GET /api/v1/keywords/onboarding-suggestion/{collectionPath}`**
  - **Current Logic**: Get onboarding product suggestions
  - **Request**: Collection path
  - **Response**: Onboarding suggestions
  - **LangGraph Mapping**: `OnboardingAgent` → `OnboardingWorkflow`
  - **MCP Server**: `OnboardingMCP`

- **`GET /api/v1/keywords/related-keywords-from-search`**
  - **Current Logic**: Get related keywords from search
  - **Request**: Search keyword
  - **Response**: Related keywords
  - **LangGraph Mapping**: `RelatedKeywordAgent` → `RelatedKeywordWorkflow`
  - **MCP Server**: `RelatedKeywordMCP`

## 4. Service Center Controller (4 endpoints)

### Service Request Management

#### 4.1 Service Requests
- **`GET /api/v1/service-center/list-request`**
  - **Current Logic**: List service requests
  - **Request**: Filters, pagination
  - **Response**: Service requests list
  - **LangGraph Mapping**: `ServiceRequestAgent` → `ServiceRequestWorkflow`
  - **MCP Server**: `ServiceRequestMCP`

- **`POST /api/v1/service-center/create-request/{serviceType}`**
  - **Current Logic**: Create new service request
  - **Request**: Service type, request data
  - **Response**: Created request
  - **LangGraph Mapping**: `ServiceCreationAgent` → `ServiceCreationWorkflow`
  - **MCP Server**: `ServiceCreationMCP`

- **`GET /api/v1/service-center/detail/{requestId}`**
  - **Current Logic**: Get service request details
  - **Request**: Request ID
  - **Response**: Request details
  - **LangGraph Mapping**: `ServiceDetailAgent` → `ServiceDetailWorkflow`
  - **MCP Server**: `ServiceDetailMCP`

- **`POST /api/v1/service-center/comment/{id}`**
  - **Current Logic**: Add comment to service request
  - **Request**: Comment data
  - **Response**: Comment status
  - **LangGraph Mapping**: `ServiceCommentAgent` → `ServiceCommentWorkflow`
  - **MCP Server**: `ServiceCommentMCP`

## 5. Survey Controller (3 endpoints)

### Survey & Feedback Management

#### 5.1 Survey Operations
- **`POST /api/v1/survey/submit`**
  - **Current Logic**: Submit survey responses
  - **Request**: Survey choices
  - **Response**: Submission status
  - **LangGraph Mapping**: `SurveySubmissionAgent` → `SurveySubmissionWorkflow`
  - **MCP Server**: `SurveyMCP`

- **`GET /api/v1/survey/detail`**
  - **Current Logic**: Get survey details
  - **Request**: None
  - **Response**: Survey data
  - **LangGraph Mapping**: `SurveyDetailAgent` → `SurveyDetailWorkflow`
  - **MCP Server**: `SurveyDetailMCP`

- **`POST /api/v1/survey/quick-scan`**
  - **Current Logic**: Quick product scan
  - **Request**: Product data
  - **Response**: Scan results
  - **LangGraph Mapping**: `QuickScanAgent` → `QuickScanWorkflow`
  - **MCP Server**: `QuickScanMCP`

## 6. Snapshot Controller (3 endpoints)

### Product Snapshot Management

#### 6.1 Snapshot Operations
- **`POST /api/v1/snapshot/clear-snapshot`**
  - **Current Logic**: Clear product snapshots
  - **Request**: Product package IDs
  - **Response**: Clear status
  - **LangGraph Mapping**: `SnapshotClearAgent` → `SnapshotClearWorkflow`
  - **MCP Server**: `SnapshotMCP`

- **`GET /api/v1/snapshot/{productPackageId}`**
  - **Current Logic**: Get product snapshot
  - **Request**: Product package ID
  - **Response**: Snapshot data
  - **LangGraph Mapping**: `SnapshotGetAgent` → `SnapshotGetWorkflow`
  - **MCP Server**: `SnapshotGetMCP`

- **`POST /api/v1/snapshot/rollback/{productPackageId}`**
  - **Current Logic**: Rollback product to snapshot
  - **Request**: Product package ID
  - **Response**: Rollback status
  - **LangGraph Mapping**: `SnapshotRollbackAgent` → `SnapshotRollbackWorkflow`
  - **MCP Server**: `SnapshotRollbackMCP`

## 7. Campaign Controller (2 endpoints)

### Campaign Management

#### 7.1 Campaign Operations
- **`GET /api/v1/campaign/{id}`**
  - **Current Logic**: Get campaign by ID
  - **Request**: Campaign ID
  - **Response**: Campaign details
  - **LangGraph Mapping**: `CampaignDetailAgent` → `CampaignDetailWorkflow`
  - **MCP Server**: `CampaignMCP`

- **`GET /api/v1/campaign/campaigns-by-place`**
  - **Current Logic**: Get campaigns by place
  - **Request**: Place parameter
  - **Response**: Campaigns list
  - **LangGraph Mapping**: `CampaignByPlaceAgent` → `CampaignByPlaceWorkflow`
  - **MCP Server**: `CampaignByPlaceMCP`

## 8. Product Interaction Controller (1 endpoint)

### Product Interaction Tracking

#### 8.1 Interaction Logging
- **`POST /api/v1/product-interaction/create`**
  - **Current Logic**: Log product interactions
  - **Request**: Interaction data
  - **Response**: Logging status
  - **LangGraph Mapping**: `InteractionLoggingAgent` → `InteractionLoggingWorkflow`
  - **MCP Server**: `InteractionLoggingMCP`

## LangGraph & MCP Architecture Mapping

### 1. Agent-Based Architecture

#### 1.1 Core Product Agents
- **ProductManagementAgent**: Handles all product CRUD operations
- **ProductImportAgent**: Manages product import workflows
- **ProductMappingAgent**: Handles product mapping and variants
- **ProductUpdateAgent**: Manages product updates and modifications
- **ProductSearchAgent**: Handles product search and discovery

#### 1.2 AI-Powered Agents
- **AIContentAgent**: Content optimization and generation
- **AIImageAgent**: Image processing and optimization
- **AIPricingAgent**: Pricing optimization and analysis
- **AIMetaAgent**: Meta description generation
- **BulkAIAgent**: Bulk AI operations

#### 1.3 Channel Integration Agents
- **MultiChannelAgent**: Multi-channel product management
- **ShopifyAgent**: Shopify-specific operations
- **TikTokAgent**: TikTok-specific operations
- **FacebookAgent**: Facebook-specific operations
- **GoogleAgent**: Google-specific operations

#### 1.4 Data Processing Agents
- **ElasticsearchAgent**: Search and analytics
- **SourceProductAgent**: Source product management
- **KeywordAgent**: Keyword discovery and management
- **RecommendationAgent**: Product recommendations
- **LogisticsAgent**: Shipping and logistics

### 2. MCP Server Architecture

#### 2.1 Core MCP Servers
- **ProductMCP**: Product management operations
- **SourceProductMCP**: Source product operations
- **ElasticsearchMCP**: Search and analytics
- **AIMCP**: AI-powered features
- **ChannelMCP**: Channel integrations

#### 2.2 Specialized MCP Servers
- **ShopifyMCP**: Shopify API integration
- **TikTokMCP**: TikTok API integration
- **FacebookMCP**: Facebook API integration
- **GoogleMCP**: Google API integration
- **LogisticsMCP**: Shipping and logistics
- **KeywordMCP**: Keyword management
- **RecommendationMCP**: Product recommendations

### 3. Workflow Orchestration

#### 3.1 Product Lifecycle Workflows
- **ProductImportWorkflow**: Complete product import process
- **ProductMappingWorkflow**: Product mapping and variant management
- **ProductUpdateWorkflow**: Product updates and modifications
- **ProductPublishWorkflow**: Product publishing to channels

#### 3.2 AI-Powered Workflows
- **ContentOptimizationWorkflow**: AI content optimization
- **ImageOptimizationWorkflow**: AI image processing
- **PricingOptimizationWorkflow**: AI pricing analysis
- **MetaGenerationWorkflow**: AI meta description generation

#### 3.3 Multi-Channel Workflows
- **MultiChannelUpdateWorkflow**: Update products across channels
- **ChannelSyncWorkflow**: Synchronize products with channels
- **ChannelPublishWorkflow**: Publish products to channels

### 4. Data Flow Architecture

#### 4.1 Input Processing
- **API Gateway**: Route requests to appropriate agents
- **Request Validation**: Validate and sanitize inputs
- **Authentication**: Verify user permissions
- **Rate Limiting**: Apply rate limits

#### 4.2 Agent Processing
- **Agent Selection**: Route to appropriate agent
- **Workflow Execution**: Execute LangGraph workflows
- **MCP Integration**: Call MCP servers for external operations
- **State Management**: Maintain workflow state

#### 4.3 Output Processing
- **Response Formatting**: Format responses consistently
- **Error Handling**: Handle and format errors
- **Logging**: Log operations and results
- **Monitoring**: Track performance and usage

### 5. Migration Strategy

#### 5.1 Phase 1: Core Agent Implementation
- Implement core product management agents
- Set up basic LangGraph workflows
- Create essential MCP servers
- Migrate critical APIs

#### 5.2 Phase 2: AI Integration
- Implement AI-powered agents
- Set up AI workflows
- Integrate AI MCP servers
- Migrate AI-related APIs

#### 5.3 Phase 3: Channel Integration
- Implement channel-specific agents
- Set up multi-channel workflows
- Integrate channel MCP servers
- Migrate channel APIs

#### 5.4 Phase 4: Advanced Features
- Implement advanced agents
- Set up complex workflows
- Integrate specialized MCP servers
- Migrate remaining APIs

### 6. Benefits of New Architecture

#### 6.1 Scalability
- **Agent-based scaling**: Scale individual agents independently
- **Workflow optimization**: Optimize workflows for performance
- **MCP server scaling**: Scale external integrations separately

#### 6.2 Maintainability
- **Modular design**: Easy to modify and extend
- **Clear separation**: Clear boundaries between components
- **Standardized interfaces**: Consistent MCP server interfaces

#### 6.3 AI Integration
- **Native AI support**: Built-in AI agent capabilities
- **Workflow orchestration**: Complex AI workflows
- **MCP AI integration**: Standardized AI service integration

#### 6.4 Performance
- **Parallel processing**: Concurrent agent execution
- **Workflow optimization**: Optimized workflow execution
- **Caching**: Built-in caching strategies

## Conclusion

The current DS Product API system has a complex monolithic architecture with 100+ endpoints across 15+ controllers. The proposed LangGraph & MCP architecture provides a modern, scalable, and maintainable solution that:

1. **Transforms monolithic controllers into specialized agents**
2. **Replaces direct service calls with MCP server integrations**
3. **Introduces workflow orchestration for complex operations**
4. **Provides native AI integration capabilities**
5. **Enables independent scaling of components**

This architecture will significantly improve the system's scalability, maintainability, and AI capabilities while maintaining compatibility with existing e-commerce integrations.
