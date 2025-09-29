# Customer Intelligence API Reference

## Overview

The Customer Intelligence MCP Server provides comprehensive tools for customer profiling, sentiment analysis, behavioral analysis, and support automation. This API reference documents all available MCP tools and their usage.

## Base URL

```
http://localhost:8000
```

## Authentication

All API endpoints require JWT token authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Business-Functional Tools

### 1. Get Customer 360 View

**Tool**: `get_customer_360_view`

**Description**: Get complete customer 360 view with comprehensive profile and history.

**Parameters**:
- `customer_id` (string, required): Customer ID to retrieve 360 view for

**Response**:
```json
{
  "customer_id": "uuid",
  "basic_info": {
    "id": "uuid",
    "email": "customer@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "created_at": "2024-12-19T10:00:00Z"
  },
  "profile": {
    "persona_type": "value_seeker",
    "behavior_score": 0.75,
    "engagement_level": "high",
    "lifetime_value": 1250.00
  },
  "segments": ["high_value", "frequent_buyer"],
  "behavior_patterns": [...],
  "sentiment_analysis": {...},
  "support_history": [...],
  "purchase_history": [...],
  "preferences": {...},
  "predictions": {...},
  "last_updated": "2024-12-19T10:00:00Z"
}
```

### 2. Analyze Customer Sentiment

**Tool**: `analyze_customer_sentiment`

**Description**: Analyze customer sentiment with comprehensive insights and recommendations.

**Parameters**:
- `customer_id` (string, required): Customer ID to analyze sentiment for
- `time_period` (string, optional): Time period for analysis (7d, 30d, 90d, 1y)

**Response**:
```json
{
  "customer_id": "uuid",
  "time_period": "30d",
  "sentiment_analysis": {
    "sentiment_score": 0.75,
    "sentiment_label": "positive",
    "confidence_score": 0.85
  },
  "sentiment_trends": [...],
  "sentiment_drivers": [...],
  "recommendations": [...]
}
```

### 3. Segment Customers

**Tool**: `segment_customers`

**Description**: Segment customers based on specified criteria with AI-powered analysis.

**Parameters**:
- `criteria` (object, required): Segmentation criteria and parameters

**Example Criteria**:
```json
{
  "lifetime_value": {"min": 1000},
  "purchase_frequency": {"min": 5},
  "engagement_level": "high"
}
```

**Response**:
```json
{
  "segments": [
    {
      "segment_name": "high_value_customers",
      "description": "Customers with high lifetime value",
      "customer_count": 150,
      "criteria": {...}
    }
  ],
  "assignments": [...],
  "analytics": {...},
  "total_customers": 150
}
```

### 4. Predict Customer Behavior

**Tool**: `predict_customer_behavior`

**Description**: Predict customer behavior using ML-based analysis and behavioral patterns.

**Parameters**:
- `customer_id` (string, required): Customer ID to predict behavior for
- `prediction_types` (array, required): Types of predictions to generate

**Prediction Types**:
- `next_purchase`: Next purchase probability and timing
- `churn_risk`: Churn risk assessment and factors
- `lifetime_value`: Lifetime value predictions

**Response**:
```json
{
  "customer_id": "uuid",
  "predictions": [
    {
      "prediction_type": "next_purchase",
      "prediction_value": 0.75,
      "confidence_score": 0.82,
      "prediction_horizon": 14
    }
  ],
  "confidence_scores": {...},
  "recommendations": [...]
}
```

### 5. Generate Support Tickets

**Tool**: `generate_support_tickets`

**Description**: Generate automated support tickets with intelligent categorization and recommendations.

**Parameters**:
- `customer_id` (string, required): Customer ID to generate ticket for
- `issue_description` (string, required): Description of the customer issue

**Response**:
```json
{
  "ticket": {
    "id": "uuid",
    "customer_id": "uuid",
    "ticket_number": "TICKET-20241219-ABC12345",
    "subject": "Product delivery issue",
    "priority": "high",
    "status": "open"
  },
  "recommendations": [...],
  "similar_tickets": [...]
}
```

## Technical Tools

### 6. Query Customer Data

**Tool**: `query_customer_data`

**Description**: Execute direct database queries on customer data with privacy protection.

**Parameters**:
- `query` (string, required): SQL query to execute on customer database
- `limit` (integer, optional): Maximum number of results to return (default: 100)

**Response**:
```json
{
  "query": "SELECT * FROM customers LIMIT 10",
  "execution_time": 0.045,
  "row_count": 10,
  "data": [...],
  "columns": ["id", "email", "first_name"],
  "error": null
}
```

### 7. Update Customer Profile

**Tool**: `update_customer_profile`

**Description**: Update customer profile with new data and validation.

**Parameters**:
- `customer_id` (string, required): Customer ID to update profile for
- `profile_data` (object, required): Profile data to update

**Example Profile Data**:
```json
{
  "persona_type": "value_seeker",
  "behavior_score": 0.75,
  "engagement_level": "high",
  "lifetime_value": 1250.00
}
```

**Response**:
```json
{
  "customer_id": "uuid",
  "updated_profile": {...},
  "validation_results": {
    "valid": true,
    "errors": [],
    "warnings": []
  },
  "status": "success"
}
```

### 8. Sync Customer Feedback

**Tool**: `sync_customer_feedback`

**Description**: Synchronize customer feedback data across systems with data validation.

**Parameters**:
- `source` (string, required): Data source to sync from
- `target` (string, required): Target system to sync to
- `customer_ids` (array, optional): Specific customer IDs to sync

**Response**:
```json
{
  "source": "external_system",
  "target": "internal_database",
  "sync_type": "incremental",
  "total_records": 150,
  "successful_records": 148,
  "failed_records": 2,
  "errors": [...],
  "status": "completed"
}
```

## Monitoring Tools

### 9. Get Metrics Summary

**Tool**: `get_metrics_summary`

**Description**: Get comprehensive metrics summary for monitoring and observability.

**Parameters**:
- `duration_minutes` (integer, optional): Time period for metrics summary (default: 60)

**Response**:
```json
{
  "duration_minutes": 60,
  "response_times": {
    "average_seconds": 0.085,
    "p95_seconds": 0.150,
    "p99_seconds": 0.300
  },
  "operations": {
    "total": 100,
    "successful": 95,
    "failed": 5,
    "error_rate_percent": 5.0
  },
  "business_metrics": {...}
}
```

### 10. Get Performance Recommendations

**Tool**: `get_performance_recommendations`

**Description**: Get performance optimization recommendations based on current metrics.

**Response**:
```json
{
  "recommendations": [
    {
      "area": "Database",
      "issue": "Slow query execution",
      "current_value": "0.250s",
      "recommendation": "Consider adding database indexes",
      "priority": "high"
    }
  ],
  "total_recommendations": 5,
  "high_priority": 2,
  "medium_priority": 2,
  "low_priority": 1
}
```

### 11. Get Health Status

**Tool**: `get_health_status`

**Description**: Get current health status of all system components.

**Response**:
```json
{
  "overall_status": "healthy",
  "status_code": 200,
  "components": {
    "database": {"status": "healthy", "response_time_ms": 25},
    "cache": {"status": "healthy", "hit_rate_percent": 85.2}
  },
  "dependencies": {
    "postgresql": "healthy",
    "clickhouse": "healthy",
    "redis": "healthy"
  }
}
```

### 12. Get Alerts

**Tool**: `get_alerts`

**Description**: Get current active alerts and alert configuration.

**Response**:
```json
{
  "active_alerts": [],
  "recent_alerts": [...],
  "alert_configuration": {
    "response_time_threshold_ms": 200,
    "error_rate_threshold_percent": 5
  }
}
```

### 13. Get System Status

**Tool**: `get_system_status`

**Description**: Get comprehensive system status including metrics, health, and alerts.

**Response**:
```json
{
  "system_overview": {
    "name": "Customer Intelligence MCP Server",
    "version": "1.0.0",
    "status": "operational"
  },
  "components": {...},
  "metrics": {...},
  "cache_info": {...}
}
```

## Error Responses

All tools return standardized error responses:

```json
{
  "error": {
    "code": "CUSTOMER_NOT_FOUND",
    "message": "Customer with ID 'abc123' not found",
    "details": {
      "customer_id": "abc123",
      "timestamp": "2024-12-19T10:30:00Z",
      "request_id": "req_123456"
    }
  }
}
```

## Rate Limiting

API endpoints are rate limited to prevent abuse:
- 100 requests per minute per IP address
- 1000 requests per hour per authenticated user

Rate limit headers are included in responses:
- `X-RateLimit-Limit`: Request limit per window
- `X-RateLimit-Remaining`: Requests remaining in current window
- `X-RateLimit-Reset`: Time when the rate limit window resets

## Data Privacy

All customer data is handled with strict privacy controls:
- Personal Identifiable Information (PII) is anonymized in logs
- Customer data is encrypted at rest using AES-256
- Data transmission uses TLS 1.3
- GDPR and CCPA compliance is enforced
