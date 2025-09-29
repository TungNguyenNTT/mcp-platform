"""
Tests for Customer Intelligence MCP Server
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from uuid import uuid4

from bases.mcp.customer_intelligence.core import CustomerIntelligenceMCPServer
from components.mcp.customer_intelligence.database import DatabaseManager, DatabaseConfig
from components.mcp.customer_intelligence.cache import CacheManager, CacheConfig


@pytest.fixture
def sample_customer_id():
    """Sample customer ID for testing."""
    return str(uuid4())


@pytest.fixture
def customer_intelligence_server():
    """Create a Customer Intelligence MCP Server instance for testing."""
    # Create mock database and cache managers
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    cache_config = CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    # Create server instance
    server = CustomerIntelligenceMCPServer(
        name="Test Customer Intelligence Server",
        db_manager=db_manager,
        cache_manager=cache_manager
    )
    
    return server


class TestCustomerIntelligenceMCPServer:
    """Test cases for Customer Intelligence MCP Server."""
    
    def test_server_initialization(self, customer_intelligence_server):
        """Test server initialization."""
        assert customer_intelligence_server.name == "Test Customer Intelligence Server"
        assert customer_intelligence_server.db_manager is not None
        assert customer_intelligence_server.cache_manager is not None
        assert customer_intelligence_server.service is not None
        assert customer_intelligence_server.mcp is not None
    
    @pytest.mark.asyncio
    async def test_get_customer_360_view(self, customer_intelligence_server, sample_customer_id):
        """Test get customer 360 view tool."""
        with patch.object(customer_intelligence_server.service, 'get_customer_360_view') as mock_get_360:
            mock_get_360.return_value = {
                "customer_id": sample_customer_id,
                "basic_info": {"id": sample_customer_id, "email": "test@example.com"},
                "profile": {"persona_type": "value_seeker", "behavior_score": 0.75},
                "segments": ["high_value"],
                "behavior_patterns": [],
                "sentiment_analysis": {"sentiment_score": 0.75, "sentiment_label": "positive"},
                "support_history": [],
                "purchase_history": [],
                "preferences": {},
                "predictions": None
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("get_customer_360_view")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(customer_id=sample_customer_id)
            else:
                pytest.fail("Tool not found")
            
            assert result["customer_id"] == sample_customer_id
            assert "basic_info" in result
            assert "profile" in result
            assert "segments" in result
            mock_get_360.assert_called_once_with(sample_customer_id)
    
    @pytest.mark.asyncio
    async def test_analyze_customer_sentiment(self, customer_intelligence_server, sample_customer_id):
        """Test analyze customer sentiment tool."""
        with patch.object(customer_intelligence_server.service, 'analyze_customer_sentiment') as mock_analyze:
            mock_analyze.return_value = {
                "customer_id": sample_customer_id,
                "time_period": "30d",
                "sentiment_analysis": {
                    "sentiment_score": 0.75,
                    "sentiment_label": "positive",
                    "confidence_score": 0.85
                },
                "sentiment_trends": [],
                "sentiment_drivers": [],
                "recommendations": []
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("analyze_customer_sentiment")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(customer_id=sample_customer_id, time_period="30d")
            else:
                pytest.fail("Tool not found")
            
            assert result["customer_id"] == sample_customer_id
            assert result["time_period"] == "30d"
            assert "sentiment_analysis" in result
            mock_analyze.assert_called_once_with(sample_customer_id, "30d")
    
    @pytest.mark.asyncio
    async def test_segment_customers(self, customer_intelligence_server):
        """Test segment customers tool."""
        criteria = {
            "behavior_score_min": 0.7,
            "lifetime_value_min": 1000,
            "engagement_level": "high"
        }
        
        with patch.object(customer_intelligence_server.service, 'segment_customers') as mock_segment:
            mock_segment.return_value = {
                "segments": [
                    {
                        "id": str(uuid4()),
                        "name": "high_value_customers",
                        "criteria": criteria,
                        "customer_count": 25
                    }
                ],
                "assignments": [
                    {
                        "segment_id": str(uuid4()),
                        "customer_ids": [str(uuid4()) for _ in range(25)],
                        "customer_count": 25
                    }
                ],
                "analytics": {
                    "total_segments": 1,
                    "total_customers": 25,
                    "average_behavior_score": 0.85
                },
                "total_customers": 25
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("segment_customers")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(criteria=criteria)
            else:
                pytest.fail("Tool not found")
            
            assert "segments" in result
            assert "assignments" in result
            assert "analytics" in result
            assert result["total_customers"] == 25
            mock_segment.assert_called_once_with(criteria)
    
    @pytest.mark.asyncio
    async def test_predict_customer_behavior(self, customer_intelligence_server, sample_customer_id):
        """Test predict customer behavior tool."""
        prediction_types = ["next_purchase", "churn_risk", "lifetime_value"]
        
        with patch.object(customer_intelligence_server.service, 'predict_customer_behavior') as mock_predict:
            mock_predict.return_value = {
                "customer_id": sample_customer_id,
                "predictions": [
                    {
                        "prediction_type": "next_purchase",
                        "prediction_value": 0.75,
                        "confidence_score": 0.82,
                        "prediction_horizon": 14
                    }
                ],
                "confidence_scores": {"next_purchase": 0.82},
                "recommendations": ["Consider offering personalized discounts"]
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("predict_customer_behavior")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(customer_id=sample_customer_id, prediction_types=prediction_types)
            else:
                pytest.fail("Tool not found")
            
            assert result["customer_id"] == sample_customer_id
            assert "predictions" in result
            assert "confidence_scores" in result
            assert "recommendations" in result
            mock_predict.assert_called_once_with(sample_customer_id, prediction_types)
    
    @pytest.mark.asyncio
    async def test_generate_support_tickets(self, customer_intelligence_server, sample_customer_id):
        """Test generate support tickets tool."""
        issue_description = "Product delivery issue"
        
        with patch.object(customer_intelligence_server.service, 'generate_support_tickets') as mock_generate:
            mock_generate.return_value = {
                "ticket": {
                    "id": str(uuid4()),
                    "customer_id": sample_customer_id,
                    "subject": "Product delivery issue",
                    "description": issue_description,
                    "priority": "medium",
                    "status": "open"
                },
                "recommendations": ["Check shipping status", "Contact logistics team"],
                "similar_tickets": []
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("generate_support_tickets")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(customer_id=sample_customer_id, issue_description=issue_description)
            else:
                pytest.fail("Tool not found")
            
            assert "ticket" in result
            assert "recommendations" in result
            assert "similar_tickets" in result
            mock_generate.assert_called_once_with(sample_customer_id, issue_description)
    
    @pytest.mark.asyncio
    async def test_query_customer_data(self, customer_intelligence_server):
        """Test query customer data tool."""
        query = "SELECT * FROM customers WHERE created_at > '2024-01-01'"
        limit = 50
        
        with patch.object(customer_intelligence_server.service, 'query_customer_data') as mock_query:
            mock_query.return_value = {
                "query": query,
                "data": [
                    {"id": str(uuid4()), "email": "test@example.com", "created_at": "2024-01-15"},
                    {"id": str(uuid4()), "email": "test2@example.com", "created_at": "2024-01-20"}
                ],
                "total_rows": 2,
                "execution_time": 0.05,
                "limit": limit
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("query_customer_data")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(query=query, limit=limit)
            else:
                pytest.fail("Tool not found")
            
            assert "query" in result
            assert "data" in result
            assert "total_rows" in result
            assert result["total_rows"] == 2
            mock_query.assert_called_once_with(query, limit)
    
    @pytest.mark.asyncio
    async def test_update_customer_profile(self, customer_intelligence_server, sample_customer_id):
        """Test update customer profile tool."""
        profile_data = {"persona_type": "loyal_customer", "behavior_score": 0.9}
        
        with patch.object(customer_intelligence_server.service, 'update_customer_profile') as mock_update:
            mock_update.return_value = {
                "customer_id": sample_customer_id,
                "updated_profile": {
                    "id": str(uuid4()),
                    "customer_id": sample_customer_id,
                    "persona_type": "loyal_customer",
                    "behavior_score": 0.9
                },
                "validation_results": {"valid": True, "errors": [], "warnings": []},
                "status": "success",
                "success": True
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("update_customer_profile")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(customer_id=sample_customer_id, profile_data=profile_data)
            else:
                pytest.fail("Tool not found")
            
            assert result["customer_id"] == sample_customer_id
            assert result["status"] == "success"
            assert result["success"] is True
            mock_update.assert_called_once_with(sample_customer_id, profile_data)
    
    @pytest.mark.asyncio
    async def test_sync_customer_feedback(self, customer_intelligence_server):
        """Test sync customer feedback tool."""
        source = "external_api"
        target = "database"
        customer_ids = [str(uuid4()), str(uuid4())]
        
        with patch.object(customer_intelligence_server.service, 'sync_customer_feedback') as mock_sync:
            mock_sync.return_value = {
                "source": source,
                "target": target,
                "sync_type": "incremental",
                "total_records": 150,
                "successful_records": 148,
                "synced_count": 148,
                "failed_records": 2,
                "duration": 5.0
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("sync_customer_feedback")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(source=source, target=target, customer_ids=customer_ids)
            else:
                pytest.fail("Tool not found")
            
            assert result["source"] == source
            assert result["target"] == target
            assert "synced_count" in result
            assert result["synced_count"] == 148
            mock_sync.assert_called_once_with(source, target, customer_ids)
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary(self, customer_intelligence_server):
        """Test get metrics summary tool."""
        with patch.object(customer_intelligence_server.service.monitoring_service, 'get_metrics_summary') as mock_metrics:
            mock_metrics.return_value = {
                "total_requests": 1000,
                "success_rate": 0.95,
                "average_response_time": 0.25,
                "error_rate": 0.05,
                "business_metrics": {
                    "customers_analyzed": 500,
                    "sentiment_analyses": 750,
                    "behavior_predictions": 300
                }
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("get_metrics_summary")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func(duration_minutes=60)
            else:
                pytest.fail("Tool not found")
            
            assert "total_requests" in result
            assert "success_rate" in result
            assert "business_metrics" in result
            mock_metrics.assert_called_once_with(60)
    
    @pytest.mark.asyncio
    async def test_get_health_status(self, customer_intelligence_server):
        """Test get health status tool."""
        with patch.object(customer_intelligence_server.service.monitoring_service, 'get_health_status') as mock_health:
            mock_health.return_value = {
                "overall_status": "healthy",
                "components": {
                    "database": {"status": "healthy", "response_time": 0.05},
                    "cache": {"status": "healthy", "hit_rate": 0.85},
                    "ml_models": {"status": "healthy", "accuracy": 0.92}
                },
                "uptime_seconds": 86400
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("get_health_status")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func()
            else:
                pytest.fail("Tool not found")
            
            assert result["overall_status"] == "healthy"
            assert "components" in result
            assert "uptime_seconds" in result
            mock_health.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_performance_recommendations(self, customer_intelligence_server):
        """Test get performance recommendations tool."""
        # Get the tool function
        tools = await customer_intelligence_server.mcp.get_tools()
        tool_func = tools.get("get_performance_recommendations")
        if tool_func:
            tool_func = tool_func.fn
            result = await tool_func()
        else:
            pytest.fail("Tool not found")
        
        assert "recommendations" in result
        assert "total_recommendations" in result
        assert "high_priority" in result
        assert "medium_priority" in result
        assert "low_priority" in result
    
    @pytest.mark.asyncio
    async def test_get_alerts(self, customer_intelligence_server):
        """Test get alerts tool."""
        with patch.object(customer_intelligence_server.service.monitoring_service, 'get_alerts') as mock_alerts:
            mock_alerts.return_value = {
                "active_alerts": [
                    {
                        "id": "alert_1",
                        "type": "high_error_rate",
                        "severity": "warning",
                        "message": "Error rate above threshold",
                        "timestamp": "2024-01-15T10:30:00Z"
                    }
                ],
                "alert_configuration": {
                    "error_rate_threshold": 0.05,
                    "response_time_threshold": 1.0
                }
            }
            
            # Get the tool function
            tools = await customer_intelligence_server.mcp.get_tools()
            tool_func = tools.get("get_alerts")
            if tool_func:
                tool_func = tool_func.fn
                result = await tool_func()
            else:
                pytest.fail("Tool not found")
            
            assert "active_alerts" in result
            assert "alert_configuration" in result
            mock_alerts.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_system_status(self, customer_intelligence_server):
        """Test get system status tool."""
        with patch.object(customer_intelligence_server.service.monitoring_service, 'get_health_status') as mock_health:
            with patch.object(customer_intelligence_server.service.monitoring_service, 'get_metrics_summary') as mock_metrics:
                mock_health.return_value = {
                    "overall_status": "healthy",
                    "components": {"database": {"status": "healthy"}}
                }
                mock_metrics.return_value = {"total_requests": 1000}
                
                # Get the tool function
                tools = await customer_intelligence_server.mcp.get_tools()
                tool_func = tools.get("get_system_status")
                if tool_func:
                    tool_func = tool_func.fn
                    result = await tool_func()
                else:
                    pytest.fail("Tool not found")
                
                assert "system_overview" in result
                assert "components" in result
                assert "metrics" in result
                assert "cache_info" in result
    
    @pytest.mark.asyncio
    async def test_tool_count(self, customer_intelligence_server):
        """Test that all expected tools are registered."""
        # Expected tools
        business_tools = [
            "get_customer_360_view",
            "analyze_customer_sentiment",
            "segment_customers",
            "predict_customer_behavior",
            "generate_support_tickets"
        ]
        
        technical_tools = [
            "query_customer_data",
            "update_customer_profile",
            "sync_customer_feedback"
        ]
        
        monitoring_tools = [
            "get_metrics_summary",
            "get_performance_recommendations",
            "get_health_status",
            "get_alerts",
            "get_system_status"
        ]
        
        all_tools = business_tools + technical_tools + monitoring_tools
        
        tools = await customer_intelligence_server.mcp.get_tools()
        registered_tools = list(tools.keys())
        
        for tool_name in all_tools:
            assert tool_name in registered_tools, f"Tool {tool_name} not registered"
        
        assert len(registered_tools) == len(all_tools), f"Expected {len(all_tools)} tools, got {len(registered_tools)}"