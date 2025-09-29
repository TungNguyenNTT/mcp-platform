# Product Intelligence MCP Server API Documentation

## Overview

The Product Intelligence MCP Server provides a comprehensive set of tools for product research, analysis, and selection. It's built on FastMCP 2.x with ASGI (Uvicorn) deployment and offers both business-functional and technical tools.

## Base URL

```
https://product-intelligence.example.com/mcp/
```

## Authentication

The API uses JWT token authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Testing API Endpoints

### MCP Inspector Testing
1. Start the MCP server: `uv run python test/servers/product_intelligence/manual/start_server.py`
2. Launch MCP Inspector: `npx @modelcontextprotocol/inspector`
3. Connect to: `http://localhost:8000/mcp`
4. Test each tool individually

### Automated Testing
```bash
# Test specific API endpoints
uv run python test/servers/product_intelligence/server_test.py

# Test with coverage
uv run python test/run_tests.py servers --coverage
```

For comprehensive testing procedures, see:
- [Comprehensive Testing Guide](../../../docs/testing/COMPREHENSIVE_TESTING_GUIDE.md)
- [Manual Testing Examples](../../../docs/testing/MANUAL_TESTING_EXAMPLES.md)

## MCP Tools

### Business-Functional Tools

These tools provide high-level business operations with complete product entities and AI-powered insights.

#### 1. Get Product Details

**Tool Name**: `get_product_details`

**Description**: Get complete product information with market context and AI-powered insights.

**Parameters**:
- `product_id` (string, required): Product ID or SKU to retrieve details for

**Response**:
```json
{
  "id": "uuid",
  "sku": "string",
  "name": "string",
  "description": "string",
  "price": "string",
  "category_id": "uuid",
  "category_name": "string",
  "created_at": "ISO 8601 timestamp",
  "updated_at": "ISO 8601 timestamp",
  "attributes": {
    "brand": "string",
    "weight": "string",
    "dimensions": "string",
    "color": "string"
  },
  "market_position": "string",
  "competitive_advantage": "string",
  "market_share": "number",
  "views": "number",
  "clicks": "number",
  "purchases": "number",
  "revenue": "string",
  "conversion_rate": "number",
  "ai_insights": {
    "trend_score": "number",
    "competition_level": "string",
    "price_competitiveness": "number",
    "market_demand": "string"
  },
  "recommendations": ["string"]
}
```

**Example**:
```bash
curl -X POST "https://product-intelligence.example.com/mcp/tools/get_product_details" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"product_id": "PROD-123"}'
```

#### 2. Analyze Product Performance

**Tool Name**: `analyze_product_performance`

**Description**: Analyze product performance metrics and provide insights.

**Parameters**:
- `product_id` (string, required): Product ID to analyze
- `time_period` (string, optional): Time period for analysis (default: "30d")

**Response**:
```json
{
  "product_id": "uuid",
  "time_period": "string",
  "start_date": "ISO 8601 date",
  "end_date": "ISO 8601 date",
  "total_sales": "number",
  "total_revenue": "string",
  "average_order_value": "string",
  "sales_growth_rate": "number",
  "total_views": "number",
  "unique_visitors": "number",
  "page_views_per_session": "number",
  "bounce_rate": "number",
  "conversion_rate": "number",
  "click_through_rate": "number",
  "add_to_cart_rate": "number",
  "checkout_completion_rate": "number",
  "customer_acquisition_cost": "string",
  "customer_lifetime_value": "string",
  "repeat_purchase_rate": "number",
  "market_rank": "number",
  "competitor_count": "number",
  "price_position": "string",
  "trends": "object",
  "seasonality": "object"
}
```

#### 3. Find Product Opportunities

**Tool Name**: `find_product_opportunities`

**Description**: Find AI-powered product opportunities based on market analysis.

**Parameters**:
- `category` (string, optional): Product category to search in
- `min_price` (number, optional): Minimum price filter
- `max_price` (number, optional): Maximum price filter
- `market_trend` (string, optional): Market trend filter
- `limit` (number, optional): Maximum number of opportunities to return (default: 10)

**Response**:
```json
{
  "opportunities": [
    {
      "name": "string",
      "description": "string",
      "category": "string",
      "market_size": "number",
      "competition_level": "string",
      "entry_barrier": "string",
      "profit_margin": "number",
      "demand_trend": "string",
      "seasonality": "string",
      "target_audience": "string",
      "key_success_factors": ["string"],
      "risks": ["string"],
      "investment_required": "number",
      "expected_roi": "number",
      "time_to_market": "string",
      "priority_score": "number",
      "status": "string"
    }
  ],
  "total_count": "number",
  "filters_applied": "object"
}
```

#### 4. Compare Products

**Tool Name**: `compare_products`

**Description**: Compare multiple products side-by-side.

**Parameters**:
- `product_ids` (array, required): List of product IDs to compare
- `metrics` (array, optional): Specific metrics to compare

**Response**:
```json
{
  "products": [
    {
      "id": "uuid",
      "sku": "string",
      "name": "string",
      "price": "string",
      "category": "string",
      "brand": "string",
      "rating": "number",
      "sales": "number",
      "conversion_rate": "number",
      "market_rank": "number"
    }
  ],
  "comparison_metrics": ["string"],
  "comparison_date": "ISO 8601 timestamp",
  "feature_matrix": "object",
  "performance_ranking": "object",
  "price_analysis": "object",
  "value_assessment": "object",
  "best_overall": "uuid",
  "best_value": "uuid",
  "best_performance": "uuid",
  "recommendations": "object"
}
```

#### 5. Predict Product Success

**Tool Name**: `predict_product_success`

**Description**: Predict product success using ML models.

**Parameters**:
- `product_data` (object, required): Product data for prediction

**Response**:
```json
{
  "product_id": "uuid",
  "product_data": "object",
  "prediction_date": "ISO 8601 timestamp",
  "success_probability": "number",
  "confidence_interval": ["number", "number"],
  "prediction_horizon": "number",
  "top_success_factors": [
    {
      "factor": "string",
      "importance": "number",
      "score": "number"
    }
  ],
  "risk_factors": [
    {
      "factor": "string",
      "risk_level": "string",
      "impact": "number"
    }
  ],
  "predicted_sales": "number",
  "predicted_revenue": "string",
  "predicted_conversion_rate": "number",
  "optimization_opportunities": [
    {
      "area": "string",
      "potential_improvement": "number",
      "impact": "string"
    }
  ],
  "recommended_improvements": ["string"],
  "model_version": "string",
  "model_accuracy": "number",
  "last_trained": "ISO 8601 timestamp"
}
```

### Technical Tools

These tools provide low-level technical operations for direct database access and data management.

#### 6. Query Product Database

**Tool Name**: `query_product_database`

**Description**: Execute direct database queries for advanced analysis.

**Parameters**:
- `query` (string, required): SQL query to execute
- `limit` (number, optional): Maximum number of rows to return (default: 100)

**Response**:
```json
{
  "query": "string",
  "execution_time": "number",
  "row_count": "number",
  "data": ["object"],
  "columns": ["string"],
  "error": "string|null",
  "cache_hit": "boolean"
}
```

#### 7. Update Product Metrics

**Tool Name**: `update_product_metrics`

**Description**: Update real-time product metrics.

**Parameters**:
- `product_id` (string, required): Product ID to update
- `metrics` (object, required): Metrics to update

**Response**:
```json
{
  "product_id": "uuid",
  "update_status": "string",
  "updated_metrics": "object",
  "timestamp": "ISO 8601 timestamp"
}
```

#### 8. Sync Product Data

**Tool Name**: `sync_product_data`

**Description**: Synchronize product data between systems.

**Parameters**:
- `source_system` (string, required): Source system name
- `target_system` (string, required): Target system name
- `product_ids` (array, required): List of product IDs to sync

**Response**:
```json
{
  "sync_id": "uuid",
  "source": "string",
  "target": "string",
  "total_records": "number",
  "successful_records": "number",
  "failed_records": "number",
  "duration_seconds": "number",
  "status": "string"
}
```

### Monitoring Tools

These tools provide monitoring and observability capabilities.

#### 9. Get Metrics Summary

**Tool Name**: `get_metrics_summary`

**Description**: Get comprehensive metrics summary for monitoring.

**Parameters**:
- `duration_minutes` (number, optional): Time period for metrics (default: 60)

**Response**:
```json
{
  "time_range": {
    "start": "ISO 8601 timestamp",
    "end": "ISO 8601 timestamp"
  },
  "response_times": {
    "p50": "number",
    "p95": "number",
    "p99": "number",
    "average": "number"
  },
  "error_rates": {
    "total_requests": "number",
    "error_requests": "number",
    "error_rate": "number",
    "errors_by_type": "object"
  },
  "business_metrics": {
    "product_analysis_requests": "number",
    "opportunity_identifications": "number",
    "success_predictions": "number"
  },
  "system_metrics": {
    "cpu_usage": "number",
    "memory_usage": "number",
    "database_connections": "number"
  }
}
```

#### 10. Get Health Status

**Tool Name**: `get_health_status`

**Description**: Get current health status of all system components.

**Response**:
```json
{
  "overall_status": "string",
  "timestamp": "ISO 8601 timestamp",
  "components": {
    "database": {
      "status": "string",
      "response_time": "number",
      "last_check": "ISO 8601 timestamp"
    },
    "cache": {
      "status": "string",
      "hit_rate": "number",
      "last_check": "ISO 8601 timestamp"
    },
    "service": {
      "status": "string",
      "uptime": "number",
      "last_check": "ISO 8601 timestamp"
    }
  }
}
```

#### 11. Get Alerts

**Tool Name**: `get_alerts`

**Description**: Get current active alerts and alert configuration.

**Response**:
```json
{
  "active_alerts": [
    {
      "id": "string",
      "severity": "string",
      "message": "string",
      "timestamp": "ISO 8601 timestamp",
      "component": "string"
    }
  ],
  "alert_thresholds": "object",
  "total_alerts": "number"
}
```

#### 12. Get System Status

**Tool Name**: `get_system_status`

**Description**: Get comprehensive system status including metrics, health, and alerts.

**Response**:
```json
{
  "metrics": "object",
  "health": "object",
  "alerts": "object",
  "timestamp": "ISO 8601 timestamp"
}
```

#### 13. Get Performance Recommendations

**Tool Name**: `get_performance_recommendations`

**Description**: Get performance optimization recommendations based on current metrics.

**Response**:
```json
{
  "recommendations": [
    {
      "area": "string",
      "issue": "string",
      "current_value": "string",
      "recommendation": "string",
      "priority": "string"
    }
  ],
  "total_recommendations": "number",
  "high_priority": "number",
  "medium_priority": "number",
  "low_priority": "number",
  "timestamp": "ISO 8601 timestamp"
}
```

## Error Handling

### Error Response Format

All errors follow a consistent format:

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": {
      "field": "string",
      "value": "any",
      "timestamp": "ISO 8601 timestamp",
      "request_id": "string"
    }
  }
}
```

### Common Error Codes

- `VALIDATION_ERROR`: Input validation failed
- `PRODUCT_NOT_FOUND`: Product with specified ID not found
- `DATABASE_ERROR`: Database operation failed
- `CACHE_ERROR`: Cache operation failed
- `AUTHENTICATION_ERROR`: Authentication failed
- `AUTHORIZATION_ERROR`: Insufficient permissions
- `RATE_LIMIT_EXCEEDED`: Rate limit exceeded
- `SERVICE_UNAVAILABLE`: Service temporarily unavailable
- `INTERNAL_ERROR`: Internal server error

### HTTP Status Codes

- `200 OK`: Request successful
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error
- `503 Service Unavailable`: Service temporarily unavailable

## Rate Limiting

The API implements rate limiting to ensure fair usage:

- **Default limit**: 100 requests per minute per client
- **Burst limit**: 10 requests per second
- **Headers**: Rate limit information is included in response headers:
  - `X-RateLimit-Limit`: Request limit per window
  - `X-RateLimit-Remaining`: Remaining requests in current window
  - `X-RateLimit-Reset`: Time when the rate limit resets

## Caching

The API implements intelligent caching:

- **Product details**: 30 minutes TTL
- **Product performance**: 15 minutes TTL
- **Product opportunities**: 1 hour TTL
- **Product comparisons**: 30 minutes TTL
- **Product predictions**: 2 hours TTL

Cache headers:
- `X-Cache-Status`: HIT, MISS, or BYPASS
- `X-Cache-TTL`: Time to live in seconds

## Monitoring and Observability

### Health Checks

- `GET /health`: Basic health check
- `GET /health/ready`: Readiness probe
- `GET /health/live`: Liveness probe

### Metrics Endpoint

- `GET /metrics`: Prometheus metrics (port 9090)

### Logging

Structured JSON logging with correlation IDs for request tracing.

## SDKs and Examples

### Python Example

```python
import httpx
import asyncio

async def get_product_details(product_id: str, token: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://product-intelligence.example.com/mcp/tools/get_product_details",
            headers={"Authorization": f"Bearer {token}"},
            json={"product_id": product_id}
        )
        return response.json()

# Usage
product = await get_product_details("PROD-123", "your-jwt-token")
print(product["name"])
```

### JavaScript Example

```javascript
async function getProductDetails(productId, token) {
    const response = await fetch('https://product-intelligence.example.com/mcp/tools/get_product_details', {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ product_id: productId })
    });
    return await response.json();
}

// Usage
const product = await getProductDetails('PROD-123', 'your-jwt-token');
console.log(product.name);
```

### cURL Examples

```bash
# Get product details
curl -X POST "https://product-intelligence.example.com/mcp/tools/get_product_details" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"product_id": "PROD-123"}'

# Analyze product performance
curl -X POST "https://product-intelligence.example.com/mcp/tools/analyze_product_performance" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"product_id": "PROD-123", "time_period": "30d"}'

# Find product opportunities
curl -X POST "https://product-intelligence.example.com/mcp/tools/find_product_opportunities" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"category": "Electronics", "limit": 5}'
```

## Changelog

### Version 1.0.0
- Initial release with 13 MCP tools
- Business-functional and technical tools
- Comprehensive monitoring and observability
- Redis caching and query optimization
- Error handling and resilience patterns
