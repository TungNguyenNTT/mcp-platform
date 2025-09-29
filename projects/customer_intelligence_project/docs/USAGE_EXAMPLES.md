# Customer Intelligence Usage Examples

This document provides practical examples of how to use the Customer Intelligence MCP Server tools for common business scenarios.

## Prerequisites

Before using these examples, ensure you have:
1. Customer Intelligence MCP Server running on `http://localhost:8000`
2. Valid JWT authentication token
3. Customer data in your database

## Example 1: Complete Customer Analysis

### Scenario
You want to get a comprehensive view of a customer to understand their behavior, sentiment, and value.

### Code Example

```python
import httpx
import asyncio

async def analyze_customer_completely(customer_id: str, auth_token: str):
    """Get complete customer analysis including 360 view, sentiment, and predictions."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    async with httpx.AsyncClient() as client:
        # 1. Get customer 360 view
        response = await client.post(
            "http://localhost:8000/mcp/tools/get_customer_360_view",
            headers=headers,
            json={"customer_id": customer_id}
        )
        customer_360 = response.json()
        
        # 2. Analyze customer sentiment
        response = await client.post(
            "http://localhost:8000/mcp/tools/analyze_customer_sentiment",
            headers=headers,
            json={
                "customer_id": customer_id,
                "time_period": "30d"
            }
        )
        sentiment_analysis = response.json()
        
        # 3. Predict customer behavior
        response = await client.post(
            "http://localhost:8000/mcp/tools/predict_customer_behavior",
            headers=headers,
            json={
                "customer_id": customer_id,
                "prediction_types": ["next_purchase", "churn_risk", "lifetime_value"]
            }
        )
        behavior_predictions = response.json()
        
        return {
            "customer_360": customer_360,
            "sentiment": sentiment_analysis,
            "predictions": behavior_predictions
        }

# Usage
customer_analysis = await analyze_customer_completely("customer_123", "your_jwt_token")
print(f"Customer persona: {customer_analysis['customer_360']['profile']['persona_type']}")
print(f"Sentiment score: {customer_analysis['sentiment']['sentiment_analysis']['sentiment_score']}")
print(f"Next purchase probability: {customer_analysis['predictions']['predictions'][0]['prediction_value']}")
```

## Example 2: Customer Segmentation Campaign

### Scenario
You want to create targeted marketing campaigns by segmenting customers based on their behavior and value.

### Code Example

```python
async def create_customer_segments(auth_token: str):
    """Create customer segments for targeted marketing."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Define segmentation criteria
    segmentation_criteria = {
        "lifetime_value": {"min": 1000},
        "purchase_frequency": {"min": 3},
        "engagement_level": "high"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/mcp/tools/segment_customers",
            headers=headers,
            json={"criteria": segmentation_criteria}
        )
        segments = response.json()
        
        # Process each segment
        for segment in segments["segments"]:
            print(f"Segment: {segment['segment_name']}")
            print(f"Description: {segment['description']}")
            print(f"Customer count: {segment['customer_count']}")
            print("---")
        
        return segments

# Usage
segments = await create_customer_segments("your_jwt_token")
```

## Example 3: Automated Support Ticket Generation

### Scenario
You want to automatically generate and categorize support tickets based on customer issues.

### Code Example

```python
async def handle_customer_support_issue(customer_id: str, issue_description: str, auth_token: str):
    """Generate and process support ticket for customer issue."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    async with httpx.AsyncClient() as client:
        # Generate support ticket
        response = await client.post(
            "http://localhost:8000/mcp/tools/generate_support_tickets",
            headers=headers,
            json={
                "customer_id": customer_id,
                "issue_description": issue_description
            }
        )
        ticket_data = response.json()
        
        ticket = ticket_data["ticket"]
        print(f"Generated ticket: {ticket['ticket_number']}")
        print(f"Priority: {ticket['priority']}")
        print(f"Category: {ticket['tags']}")
        
        # Process recommendations
        for recommendation in ticket_data["recommendations"]:
            print(f"Recommendation: {recommendation['title']}")
            print(f"Action: {recommendation['action']}")
            print(f"Priority: {recommendation['priority']}")
            print("---")
        
        return ticket_data

# Usage examples
await handle_customer_support_issue(
    "customer_123",
    "My order is late and I need it urgently",
    "your_jwt_token"
)

await handle_customer_support_issue(
    "customer_456",
    "I have a question about product features",
    "your_jwt_token"
)
```

## Example 4: Customer Sentiment Monitoring

### Scenario
You want to monitor customer sentiment trends and take proactive action based on sentiment analysis.

### Code Example

```python
async def monitor_customer_sentiment(customer_id: str, auth_token: str):
    """Monitor customer sentiment and get actionable insights."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    async with httpx.AsyncClient() as client:
        # Analyze sentiment for different time periods
        time_periods = ["7d", "30d", "90d"]
        sentiment_data = {}
        
        for period in time_periods:
            response = await client.post(
                "http://localhost:8000/mcp/tools/analyze_customer_sentiment",
                headers=headers,
                json={
                    "customer_id": customer_id,
                    "time_period": period
                }
            )
            sentiment_data[period] = response.json()
        
        # Analyze trends
        print(f"Customer {customer_id} Sentiment Analysis:")
        for period, data in sentiment_data.items():
            sentiment = data["sentiment_analysis"]
            print(f"{period}: {sentiment['sentiment_label']} ({sentiment['sentiment_score']:.2f})")
        
        # Get recommendations
        latest_sentiment = sentiment_data["30d"]
        for recommendation in latest_sentiment["recommendations"]:
            print(f"Recommendation: {recommendation['title']}")
            print(f"Action: {recommendation['action']}")
            print(f"Priority: {recommendation['priority']}")
            print("---")
        
        return sentiment_data

# Usage
sentiment_data = await monitor_customer_sentiment("customer_123", "your_jwt_token")
```

## Example 5: Customer Behavior Prediction

### Scenario
You want to predict customer behavior to optimize marketing campaigns and retention strategies.

### Code Example

```python
async def predict_customer_behavior(customer_id: str, auth_token: str):
    """Predict customer behavior and get actionable insights."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/mcp/tools/predict_customer_behavior",
            headers=headers,
            json={
                "customer_id": customer_id,
                "prediction_types": ["next_purchase", "churn_risk", "lifetime_value"]
            }
        )
        predictions = response.json()
        
        print(f"Customer {customer_id} Behavior Predictions:")
        
        for prediction in predictions["predictions"]:
            print(f"Type: {prediction['prediction_type']}")
            print(f"Value: {prediction['prediction_value']}")
            print(f"Confidence: {prediction['confidence_score']}")
            print(f"Horizon: {prediction['prediction_horizon']} days")
            print("---")
        
        # Process recommendations
        for recommendation in predictions["recommendations"]:
            print(f"Recommendation: {recommendation['title']}")
            print(f"Action: {recommendation['action']}")
            print(f"Expected Impact: {recommendation['expected_impact']}")
            print("---")
        
        return predictions

# Usage
predictions = await predict_customer_behavior("customer_123", "your_jwt_token")
```

## Example 6: Customer Data Query and Analysis

### Scenario
You want to query customer data directly and perform custom analysis.

### Code Example

```python
async def query_customer_data(auth_token: str):
    """Query customer data and perform analysis."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    queries = [
        "SELECT customer_id, email, created_at FROM customers WHERE created_at > '2024-01-01'",
        "SELECT customer_id, COUNT(*) as order_count FROM orders GROUP BY customer_id HAVING COUNT(*) > 5",
        "SELECT customer_id, AVG(order_value) as avg_order_value FROM orders GROUP BY customer_id"
    ]
    
    async with httpx.AsyncClient() as client:
        results = {}
        
        for i, query in enumerate(queries):
            response = await client.post(
                "http://localhost:8000/mcp/tools/query_customer_data",
                headers=headers,
                json={
                    "query": query,
                    "limit": 100
                }
            )
            results[f"query_{i+1}"] = response.json()
        
        # Analyze results
        for query_name, result in results.items():
            print(f"{query_name}:")
            print(f"  Rows: {result['row_count']}")
            print(f"  Execution time: {result['execution_time']}s")
            print(f"  Data: {result['data'][:3]}...")  # Show first 3 rows
            print("---")
        
        return results

# Usage
query_results = await query_customer_data("your_jwt_token")
```

## Example 7: System Monitoring and Health Checks

### Scenario
You want to monitor system health and performance to ensure optimal operation.

### Code Example

```python
async def monitor_system_health(auth_token: str):
    """Monitor system health and performance."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    async with httpx.AsyncClient() as client:
        # Get health status
        response = await client.post(
            "http://localhost:8000/mcp/tools/get_health_status",
            headers=headers,
            json={}
        )
        health_status = response.json()
        
        print("System Health Status:")
        print(f"Overall: {health_status['overall_status']}")
        print(f"Status Code: {health_status['status_code']}")
        
        for component, status in health_status["components"].items():
            print(f"{component}: {status['status']}")
        
        # Get metrics summary
        response = await client.post(
            "http://localhost:8000/mcp/tools/get_metrics_summary",
            headers=headers,
            json={"duration_minutes": 60}
        )
        metrics = response.json()
        
        print("\nPerformance Metrics:")
        print(f"Average response time: {metrics['response_times']['average_seconds']}s")
        print(f"P95 response time: {metrics['response_times']['p95_seconds']}s")
        print(f"Error rate: {metrics['operations']['error_rate_percent']}%")
        
        # Get performance recommendations
        response = await client.post(
            "http://localhost:8000/mcp/tools/get_performance_recommendations",
            headers=headers,
            json={}
        )
        recommendations = response.json()
        
        print("\nPerformance Recommendations:")
        for rec in recommendations["recommendations"]:
            print(f"- {rec['area']}: {rec['issue']} ({rec['priority']} priority)")
            print(f"  Recommendation: {rec['recommendation']}")
        
        return {
            "health": health_status,
            "metrics": metrics,
            "recommendations": recommendations
        }

# Usage
system_status = await monitor_system_health("your_jwt_token")
```

## Example 8: Batch Customer Processing

### Scenario
You want to process multiple customers in batch for analysis or updates.

### Code Example

```python
async def batch_customer_processing(customer_ids: list, auth_token: str):
    """Process multiple customers in batch."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    async with httpx.AsyncClient() as client:
        results = {}
        
        # Process each customer
        for customer_id in customer_ids:
            try:
                # Get customer 360 view
                response = await client.post(
                    "http://localhost:8000/mcp/tools/get_customer_360_view",
                    headers=headers,
                    json={"customer_id": customer_id}
                )
                customer_360 = response.json()
                
                # Analyze sentiment
                response = await client.post(
                    "http://localhost:8000/mcp/tools/analyze_customer_sentiment",
                    headers=headers,
                    json={"customer_id": customer_id, "time_period": "30d"}
                )
                sentiment = response.json()
                
                # Predict behavior
                response = await client.post(
                    "http://localhost:8000/mcp/tools/predict_customer_behavior",
                    headers=headers,
                    json={
                        "customer_id": customer_id,
                        "prediction_types": ["churn_risk", "lifetime_value"]
                    }
                )
                predictions = response.json()
                
                results[customer_id] = {
                    "profile": customer_360["profile"],
                    "sentiment": sentiment["sentiment_analysis"],
                    "predictions": predictions["predictions"]
                }
                
                print(f"Processed customer {customer_id}")
                
            except Exception as e:
                print(f"Error processing customer {customer_id}: {e}")
                results[customer_id] = {"error": str(e)}
        
        return results

# Usage
customer_ids = ["customer_123", "customer_456", "customer_789"]
batch_results = await batch_customer_processing(customer_ids, "your_jwt_token")

# Analyze results
for customer_id, data in batch_results.items():
    if "error" not in data:
        print(f"Customer {customer_id}:")
        print(f"  Persona: {data['profile']['persona_type']}")
        print(f"  Sentiment: {data['sentiment']['sentiment_label']}")
        print(f"  Churn Risk: {data['predictions'][0]['prediction_value']}")
        print("---")
```

## Error Handling

All examples include proper error handling. Here's a comprehensive error handling pattern:

```python
async def robust_api_call(tool_name: str, payload: dict, auth_token: str):
    """Make robust API call with error handling."""
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"http://localhost:8000/mcp/tools/{tool_name}",
                headers=headers,
                json=payload
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                raise Exception("Authentication failed - check your token")
            elif response.status_code == 429:
                raise Exception("Rate limit exceeded - try again later")
            elif response.status_code == 500:
                raise Exception("Server error - check server logs")
            else:
                raise Exception(f"Unexpected error: {response.status_code}")
                
    except httpx.TimeoutException:
        raise Exception("Request timeout - server may be overloaded")
    except httpx.ConnectError:
        raise Exception("Connection failed - check if server is running")
    except Exception as e:
        raise Exception(f"API call failed: {str(e)}")
```

## Best Practices

1. **Authentication**: Always use secure JWT tokens and rotate them regularly
2. **Rate Limiting**: Implement exponential backoff for rate-limited requests
3. **Error Handling**: Always handle errors gracefully and provide meaningful feedback
4. **Data Privacy**: Ensure customer data is handled according to privacy regulations
5. **Monitoring**: Use the monitoring tools to track system health and performance
6. **Caching**: Cache frequently accessed data to improve performance
7. **Batch Processing**: Use batch processing for multiple customers to improve efficiency
