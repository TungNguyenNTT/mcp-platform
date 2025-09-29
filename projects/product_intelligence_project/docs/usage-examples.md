# Product Intelligence MCP Server Usage Examples

## Overview

This document provides comprehensive usage examples and tutorials for the Product Intelligence MCP Server. It covers common use cases, integration patterns, and best practices.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Business Use Cases](#business-use-cases)
3. [Technical Integration](#technical-integration)
4. [Advanced Examples](#advanced-examples)
5. [Error Handling](#error-handling)
6. [Performance Optimization](#performance-optimization)
7. [Monitoring and Debugging](#monitoring-and-debugging)

## Getting Started

### Testing Integration

Before using the Product Intelligence MCP Server, ensure proper testing setup:

```bash
# Run all tests
uv run python test/run_tests.py

# Test specific functionality
uv run python test/servers/product_intelligence/server_test.py

# Manual testing with MCP Inspector
uv run python test/servers/product_intelligence/manual/start_server.py
npx @modelcontextprotocol/inspector
```

For comprehensive testing procedures, see:
- [Comprehensive Testing Guide](../../../docs/testing/COMPREHENSIVE_TESTING_GUIDE.md)
- [Manual Testing Examples](../../../docs/testing/MANUAL_TESTING_EXAMPLES.md)

### Basic Setup

```python
import httpx
import asyncio
from typing import Dict, Any

class ProductIntelligenceClient:
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    async def call_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/mcp/tools/{tool_name}",
                headers=self.headers,
                json=params
            )
            response.raise_for_status()
            return response.json()

# Initialize client
client = ProductIntelligenceClient(
    base_url="https://product-intelligence.example.com",
    token="your-jwt-token"
)
```

### Authentication

```python
# Get JWT token
async def authenticate(username: str, password: str) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://product-intelligence.example.com/auth/login",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        return response.json()["access_token"]

# Use token
token = await authenticate("user", "password")
client = ProductIntelligenceClient(base_url, token)
```

## Business Use Cases

### 1. Product Research and Analysis

#### Find High-Potential Products

```python
async def find_high_potential_products(category: str = "Electronics") -> List[Dict]:
    """Find high-potential products in a specific category."""
    
    # Get product opportunities
    opportunities = await client.call_tool("find_product_opportunities", {
        "category": category,
        "min_price": 50.0,
        "max_price": 500.0,
        "market_trend": "growing",
        "limit": 10
    })
    
    # Analyze each opportunity
    analyzed_products = []
    for opportunity in opportunities["opportunities"]:
        # Get detailed analysis
        analysis = await client.call_tool("analyze_product_performance", {
            "product_id": opportunity["name"],
            "time_period": "30d"
        })
        
        # Predict success
        prediction = await client.call_tool("predict_product_success", {
            "product_data": {
                "name": opportunity["name"],
                "category": opportunity["category"],
                "price": opportunity["investment_required"],
                "market_size": opportunity["market_size"]
            }
        })
        
        analyzed_products.append({
            "opportunity": opportunity,
            "analysis": analysis,
            "prediction": prediction
        })
    
    return analyzed_products

# Usage
products = await find_high_potential_products("Electronics")
for product in products:
    print(f"Product: {product['opportunity']['name']}")
    print(f"Success Probability: {product['prediction']['success_probability']:.2%}")
    print(f"Expected ROI: {product['opportunity']['expected_roi']:.2%}")
    print("---")
```

#### Competitive Analysis

```python
async def competitive_analysis(product_ids: List[str]) -> Dict:
    """Perform comprehensive competitive analysis."""
    
    # Compare products
    comparison = await client.call_tool("compare_products", {
        "product_ids": product_ids,
        "metrics": ["price", "conversion_rate", "market_rank", "sales"]
    })
    
    # Get individual product details
    product_details = []
    for product_id in product_ids:
        details = await client.call_tool("get_product_details", {
            "product_id": product_id
        })
        product_details.append(details)
    
    # Analyze market positioning
    market_analysis = {
        "comparison": comparison,
        "products": product_details,
        "insights": {
            "best_value": comparison["best_value"],
            "best_performance": comparison["best_performance"],
            "price_leader": min(product_details, key=lambda p: float(p["price"])),
            "market_leader": max(product_details, key=lambda p: p.get("market_rank", 0))
        }
    }
    
    return market_analysis

# Usage
competitors = ["PROD-001", "PROD-002", "PROD-003"]
analysis = await competitive_analysis(competitors)
print(f"Best Value: {analysis['insights']['best_value']}")
print(f"Best Performance: {analysis['insights']['best_performance']}")
```

### 2. Market Intelligence

#### Trend Analysis

```python
async def analyze_market_trends(category: str, time_period: str = "90d") -> Dict:
    """Analyze market trends for a specific category."""
    
    # Get trending products
    trending_products = await client.call_tool("query_product_database", {
        "query": f"""
            SELECT product_id, name, category, 
                   AVG(conversion_rate) as avg_conversion,
                   SUM(total_sales) as total_sales,
                   AVG(price) as avg_price
            FROM product_performance 
            WHERE category = '{category}' 
            AND created_at >= NOW() - INTERVAL '{time_period}'
            GROUP BY product_id, name, category
            ORDER BY total_sales DESC
            LIMIT 20
        """,
        "limit": 20
    })
    
    # Analyze performance patterns
    performance_analysis = {
        "trending_products": trending_products["data"],
        "market_insights": {
            "avg_conversion_rate": sum(p["avg_conversion"] for p in trending_products["data"]) / len(trending_products["data"]),
            "avg_price": sum(p["avg_price"] for p in trending_products["data"]) / len(trending_products["data"]),
            "total_market_sales": sum(p["total_sales"] for p in trending_products["data"])
        }
    }
    
    return performance_analysis

# Usage
trends = await analyze_market_trends("Electronics", "90d")
print(f"Average Conversion Rate: {trends['market_insights']['avg_conversion_rate']:.2%}")
print(f"Average Price: ${trends['market_insights']['avg_price']:.2f}")
```

#### Opportunity Scoring

```python
async def score_opportunities(criteria: Dict) -> List[Dict]:
    """Score product opportunities based on custom criteria."""
    
    # Get opportunities
    opportunities = await client.call_tool("find_product_opportunities", {
        "category": criteria.get("category"),
        "min_price": criteria.get("min_price"),
        "max_price": criteria.get("max_price"),
        "limit": 50
    })
    
    # Score each opportunity
    scored_opportunities = []
    for opportunity in opportunities["opportunities"]:
        # Get detailed analysis
        details = await client.call_tool("get_product_details", {
            "product_id": opportunity["name"]
        })
        
        # Calculate custom score
        score = calculate_opportunity_score(opportunity, details, criteria)
        
        scored_opportunities.append({
            **opportunity,
            "custom_score": score,
            "details": details
        })
    
    # Sort by custom score
    scored_opportunities.sort(key=lambda x: x["custom_score"], reverse=True)
    
    return scored_opportunities

def calculate_opportunity_score(opportunity: Dict, details: Dict, criteria: Dict) -> float:
    """Calculate custom opportunity score."""
    score = 0.0
    
    # Market size weight
    if opportunity.get("market_size"):
        score += opportunity["market_size"] * criteria.get("market_size_weight", 0.3)
    
    # Competition level weight
    competition_score = {"low": 1.0, "medium": 0.7, "high": 0.3}.get(
        opportunity.get("competition_level", "medium"), 0.5
    )
    score += competition_score * criteria.get("competition_weight", 0.2)
    
    # Profit margin weight
    if opportunity.get("profit_margin"):
        score += opportunity["profit_margin"] * criteria.get("profit_weight", 0.3)
    
    # Demand trend weight
    demand_score = {"growing": 1.0, "stable": 0.7, "declining": 0.3}.get(
        opportunity.get("demand_trend", "stable"), 0.5
    )
    score += demand_score * criteria.get("demand_weight", 0.2)
    
    return score

# Usage
criteria = {
    "category": "Electronics",
    "min_price": 100,
    "max_price": 1000,
    "market_size_weight": 0.4,
    "competition_weight": 0.2,
    "profit_weight": 0.3,
    "demand_weight": 0.1
}

scored_opportunities = await score_opportunities(criteria)
for opportunity in scored_opportunities[:5]:
    print(f"{opportunity['name']}: {opportunity['custom_score']:.2f}")
```

## Technical Integration

### 3. Data Pipeline Integration

#### Batch Processing

```python
async def process_product_batch(product_ids: List[str]) -> Dict:
    """Process a batch of products for analysis."""
    
    results = {
        "processed": 0,
        "failed": 0,
        "products": []
    }
    
    # Process products in parallel
    tasks = []
    for product_id in product_ids:
        task = process_single_product(product_id)
        tasks.append(task)
    
    # Wait for all tasks to complete
    product_results = await asyncio.gather(*tasks, return_exceptions=True)
    
    for i, result in enumerate(product_results):
        if isinstance(result, Exception):
            results["failed"] += 1
            print(f"Failed to process {product_ids[i]}: {result}")
        else:
            results["processed"] += 1
            results["products"].append(result)
    
    return results

async def process_single_product(product_id: str) -> Dict:
    """Process a single product."""
    try:
        # Get product details
        details = await client.call_tool("get_product_details", {
            "product_id": product_id
        })
        
        # Analyze performance
        performance = await client.call_tool("analyze_product_performance", {
            "product_id": product_id,
            "time_period": "30d"
        })
        
        # Predict success
        prediction = await client.call_tool("predict_product_success", {
            "product_data": details
        })
        
        return {
            "product_id": product_id,
            "details": details,
            "performance": performance,
            "prediction": prediction
        }
    except Exception as e:
        raise Exception(f"Failed to process {product_id}: {str(e)}")

# Usage
product_ids = ["PROD-001", "PROD-002", "PROD-003", "PROD-004", "PROD-005"]
results = await process_product_batch(product_ids)
print(f"Processed: {results['processed']}, Failed: {results['failed']}")
```

#### Real-time Updates

```python
async def update_product_metrics(product_id: str, metrics: Dict) -> Dict:
    """Update product metrics in real-time."""
    
    # Update metrics
    update_result = await client.call_tool("update_product_metrics", {
        "product_id": product_id,
        "metrics": metrics
    })
    
    # Invalidate cache for this product
    await client.call_tool("invalidate_product_cache", {
        "product_id": product_id
    })
    
    return update_result

# Usage
metrics = {
    "views": 150,
    "clicks": 25,
    "purchases": 3,
    "revenue": 299.97
}

result = await update_product_metrics("PROD-001", metrics)
print(f"Update status: {result['update_status']}")
```

### 4. API Integration Patterns

#### Retry with Exponential Backoff

```python
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential

class ResilientProductIntelligenceClient(ProductIntelligenceClient):
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def call_tool_with_retry(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Call tool with retry logic."""
        try:
            return await self.call_tool(tool_name, params)
        except httpx.HTTPStatusError as e:
            if e.response.status_code >= 500:
                # Retry on server errors
                raise
            else:
                # Don't retry on client errors
                raise
        except httpx.RequestError:
            # Retry on network errors
            raise

# Usage
resilient_client = ResilientProductIntelligenceClient(base_url, token)
result = await resilient_client.call_tool_with_retry("get_product_details", {
    "product_id": "PROD-001"
})
```

#### Caching Layer

```python
from functools import lru_cache
import time

class CachedProductIntelligenceClient(ProductIntelligenceClient):
    def __init__(self, base_url: str, token: str, cache_ttl: int = 300):
        super().__init__(base_url, token)
        self.cache_ttl = cache_ttl
        self._cache = {}
    
    async def call_tool_cached(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Call tool with caching."""
        cache_key = f"{tool_name}:{hash(str(params))}"
        
        # Check cache
        if cache_key in self._cache:
            cached_result, timestamp = self._cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                return cached_result
        
        # Call tool
        result = await self.call_tool(tool_name, params)
        
        # Cache result
        self._cache[cache_key] = (result, time.time())
        
        return result

# Usage
cached_client = CachedProductIntelligenceClient(base_url, token, cache_ttl=600)
result = await cached_client.call_tool_cached("get_product_details", {
    "product_id": "PROD-001"
})
```

## Advanced Examples

### 5. Machine Learning Integration

#### Custom ML Pipeline

```python
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

async def build_custom_ml_model(category: str) -> Dict:
    """Build custom ML model for product success prediction."""
    
    # Get training data
    training_data = await client.call_tool("query_product_database", {
        "query": f"""
            SELECT 
                price, market_size, competition_level, demand_trend,
                conversion_rate, total_sales, revenue
            FROM product_performance 
            WHERE category = '{category}'
            AND created_at >= NOW() - INTERVAL '1 year'
        """,
        "limit": 1000
    })
    
    # Prepare data
    df = pd.DataFrame(training_data["data"])
    
    # Feature engineering
    df["price_numeric"] = pd.to_numeric(df["price"], errors='coerce')
    df["market_size_numeric"] = pd.to_numeric(df["market_size"], errors='coerce')
    df["competition_numeric"] = df["competition_level"].map({
        "low": 1, "medium": 2, "high": 3
    })
    df["demand_numeric"] = df["demand_trend"].map({
        "declining": 1, "stable": 2, "growing": 3
    })
    
    # Prepare features and target
    features = ["price_numeric", "market_size_numeric", "competition_numeric", "demand_numeric"]
    target = "conversion_rate"
    
    X = df[features].fillna(0)
    y = df[target].fillna(0)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate model
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)
    
    return {
        "model": model,
        "features": features,
        "train_score": train_score,
        "test_score": test_score,
        "feature_importance": dict(zip(features, model.feature_importances_))
    }

# Usage
ml_model = await build_custom_ml_model("Electronics")
print(f"Model accuracy: {ml_model['test_score']:.2f}")
print(f"Feature importance: {ml_model['feature_importance']}")
```

### 6. Advanced Analytics

#### Cohort Analysis

```python
async def cohort_analysis(product_id: str) -> Dict:
    """Perform cohort analysis for a product."""
    
    # Get cohort data
    cohort_data = await client.call_tool("query_product_database", {
        "query": f"""
            SELECT 
                DATE_TRUNC('month', created_at) as cohort_month,
                COUNT(DISTINCT customer_id) as customers,
                SUM(total_sales) as sales,
                AVG(conversion_rate) as avg_conversion
            FROM product_performance 
            WHERE product_id = '{product_id}'
            GROUP BY DATE_TRUNC('month', created_at)
            ORDER BY cohort_month
        """,
        "limit": 24
    })
    
    # Analyze trends
    cohorts = cohort_data["data"]
    if len(cohorts) < 2:
        return {"error": "Insufficient data for cohort analysis"}
    
    # Calculate growth rates
    growth_rates = []
    for i in range(1, len(cohorts)):
        prev_sales = cohorts[i-1]["sales"]
        curr_sales = cohorts[i]["sales"]
        growth_rate = (curr_sales - prev_sales) / prev_sales if prev_sales > 0 else 0
        growth_rates.append(growth_rate)
    
    # Calculate retention
    retention_rates = []
    for i in range(1, len(cohorts)):
        prev_customers = cohorts[i-1]["customers"]
        curr_customers = cohorts[i]["customers"]
        retention_rate = curr_customers / prev_customers if prev_customers > 0 else 0
        retention_rates.append(retention_rate)
    
    return {
        "cohorts": cohorts,
        "growth_rates": growth_rates,
        "retention_rates": retention_rates,
        "avg_growth_rate": np.mean(growth_rates),
        "avg_retention_rate": np.mean(retention_rates)
    }

# Usage
cohort_analysis_result = await cohort_analysis("PROD-001")
print(f"Average growth rate: {cohort_analysis_result['avg_growth_rate']:.2%}")
print(f"Average retention rate: {cohort_analysis_result['avg_retention_rate']:.2%}")
```

## Error Handling

### 7. Comprehensive Error Handling

```python
class ProductIntelligenceError(Exception):
    """Custom exception for Product Intelligence API errors."""
    pass

async def safe_call_tool(tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """Safely call tool with comprehensive error handling."""
    try:
        result = await client.call_tool(tool_name, params)
        return result
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 400:
            raise ProductIntelligenceError(f"Bad request: {e.response.text}")
        elif e.response.status_code == 401:
            raise ProductIntelligenceError("Authentication failed")
        elif e.response.status_code == 403:
            raise ProductIntelligenceError("Access forbidden")
        elif e.response.status_code == 404:
            raise ProductIntelligenceError("Resource not found")
        elif e.response.status_code == 429:
            raise ProductIntelligenceError("Rate limit exceeded")
        elif e.response.status_code >= 500:
            raise ProductIntelligenceError(f"Server error: {e.response.status_code}")
        else:
            raise ProductIntelligenceError(f"HTTP error: {e.response.status_code}")
    except httpx.RequestError as e:
        raise ProductIntelligenceError(f"Network error: {str(e)}")
    except Exception as e:
        raise ProductIntelligenceError(f"Unexpected error: {str(e)}")

# Usage with error handling
try:
    result = await safe_call_tool("get_product_details", {"product_id": "PROD-001"})
    print(f"Product: {result['name']}")
except ProductIntelligenceError as e:
    print(f"Error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Performance Optimization

### 8. Performance Monitoring

```python
import time
from contextlib import asynccontextmanager

@asynccontextmanager
async def measure_performance(operation_name: str):
    """Context manager to measure operation performance."""
    start_time = time.time()
    try:
        yield
    finally:
        duration = time.time() - start_time
        print(f"{operation_name} took {duration:.2f} seconds")

# Usage
async def optimized_product_analysis(product_ids: List[str]):
    """Optimized product analysis with performance monitoring."""
    
    async with measure_performance("Product Analysis"):
        # Process products in parallel
        tasks = []
        for product_id in product_ids:
            task = analyze_single_product(product_id)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return results

async def analyze_single_product(product_id: str) -> Dict:
    """Analyze a single product with caching."""
    async with measure_performance(f"Analyze {product_id}"):
        # Use cached client for better performance
        result = await cached_client.call_tool_cached("get_product_details", {
            "product_id": product_id
        })
        return result
```

## Monitoring and Debugging

### 9. Health Monitoring

```python
async def monitor_system_health() -> Dict:
    """Monitor system health and performance."""
    
    # Get health status
    health = await client.call_tool("get_health_status", {})
    
    # Get metrics summary
    metrics = await client.call_tool("get_metrics_summary", {
        "duration_minutes": 60
    })
    
    # Get performance recommendations
    recommendations = await client.call_tool("get_performance_recommendations", {})
    
    return {
        "health": health,
        "metrics": metrics,
        "recommendations": recommendations,
        "timestamp": time.time()
    }

# Usage
health_status = await monitor_system_health()
print(f"Overall status: {health_status['health']['overall_status']}")
print(f"Response time P95: {health_status['metrics']['response_times']['p95']:.2f}ms")
print(f"Error rate: {health_status['metrics']['error_rates']['error_rate']:.2%}")
```

### 10. Debugging Tools

```python
async def debug_product_analysis(product_id: str) -> Dict:
    """Debug product analysis with detailed logging."""
    
    debug_info = {
        "product_id": product_id,
        "steps": [],
        "errors": [],
        "performance": {}
    }
    
    try:
        # Step 1: Get product details
        start_time = time.time()
        details = await client.call_tool("get_product_details", {
            "product_id": product_id
        })
        debug_info["steps"].append("Product details retrieved")
        debug_info["performance"]["get_details"] = time.time() - start_time
        
        # Step 2: Analyze performance
        start_time = time.time()
        performance = await client.call_tool("analyze_product_performance", {
            "product_id": product_id,
            "time_period": "30d"
        })
        debug_info["steps"].append("Performance analyzed")
        debug_info["performance"]["analyze_performance"] = time.time() - start_time
        
        # Step 3: Predict success
        start_time = time.time()
        prediction = await client.call_tool("predict_product_success", {
            "product_data": details
        })
        debug_info["steps"].append("Success predicted")
        debug_info["performance"]["predict_success"] = time.time() - start_time
        
        debug_info["result"] = {
            "details": details,
            "performance": performance,
            "prediction": prediction
        }
        
    except Exception as e:
        debug_info["errors"].append(str(e))
        debug_info["steps"].append(f"Error: {str(e)}")
    
    return debug_info

# Usage
debug_result = await debug_product_analysis("PROD-001")
print(f"Steps completed: {debug_result['steps']}")
print(f"Performance: {debug_result['performance']}")
if debug_result['errors']:
    print(f"Errors: {debug_result['errors']}")
```

## Best Practices

### 1. Use Async/Await
Always use async/await for better performance and resource utilization.

### 2. Implement Caching
Use caching to reduce API calls and improve response times.

### 3. Handle Errors Gracefully
Implement comprehensive error handling with retry logic.

### 4. Monitor Performance
Track performance metrics and optimize based on data.

### 5. Use Batch Processing
Process multiple items in parallel when possible.

### 6. Implement Rate Limiting
Respect API rate limits and implement client-side throttling.

### 7. Validate Input
Always validate input parameters before making API calls.

### 8. Use Connection Pooling
Reuse HTTP connections for better performance.

### 9. Implement Logging
Add comprehensive logging for debugging and monitoring.

### 10. Test Thoroughly
Write comprehensive tests for all integration scenarios.

## Conclusion

This guide provides comprehensive examples for integrating with the Product Intelligence MCP Server. The examples cover common use cases, advanced patterns, and best practices for building robust applications.

For more information, refer to the [API Documentation](api-documentation.md) and [Deployment Guide](deployment-guide.md).
