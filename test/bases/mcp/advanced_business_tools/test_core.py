"""
Unit tests for Advanced Business Tools MCP Server
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime, timezone
from uuid import uuid4

from bases.mcp.advanced_business_tools.core import AdvancedBusinessToolsMCPServer
from components.mcp.advanced_business_tools.models import (
    CrossDomainInsightRequest,
    PredictiveAnalyticsRequest,
    BusinessProcessAutomationRequest,
    AdvancedReportRequest,
    DataIntegrationRequest
)


class TestAdvancedBusinessToolsMCPServer:
    """Test cases for Advanced Business Tools MCP Server."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Mock database manager."""
        return Mock()
    
    @pytest.fixture
    def mock_cache_manager(self):
        """Mock cache manager."""
        return Mock()
    
    @pytest.fixture
    def server(self, mock_db_manager, mock_cache_manager):
        """Create server instance with mocked dependencies."""
        return AdvancedBusinessToolsMCPServer(
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager
        )
    
    def test_server_initialization(self, server):
        """Test server initialization."""
        assert server.name == "Advanced Business Tools MCP Server"
        assert server.db_manager is not None
        assert server.cache_manager is not None
        assert server.mcp is not None
        assert server.service is not None
    
    @pytest.mark.asyncio
    async def test_analyze_cross_domain_insights(self, server):
        """Test cross-domain insights analysis."""
        # Mock the service method
        mock_response = {
            "insights": [
                {
                    "id": str(uuid4()),
                    "insight_type": "correlation",
                    "domain_combination": "product_intelligence + market_intelligence",
                    "insight_title": "Test Insight",
                    "confidence_score": 0.85,
                    "impact_score": 0.75
                }
            ],
            "analysis_summary": {"total_insights": 1},
            "correlation_matrix": {},
            "trend_analysis": {},
            "recommendations": ["Test recommendation"]
        }
        
        server.service.analyze_cross_domain_insights = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["analyze_cross_domain_insights"](
            domains=["product_intelligence", "market_intelligence"],
            analysis_type="correlation",
            time_period="30d",
            confidence_threshold=0.7,
            include_forecast=False
        )
        
        assert result == mock_response
        server.service.analyze_cross_domain_insights.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_predictive_analytics(self, server):
        """Test predictive analytics generation."""
        # Mock the service method
        mock_response = {
            "model_id": str(uuid4()),
            "model_name": "test_model",
            "predictions": [
                {
                    "date": "2024-01-01",
                    "predicted_value": 100.0,
                    "confidence_interval_lower": 90.0,
                    "confidence_interval_upper": 110.0
                }
            ],
            "model_performance": {"accuracy": 0.85},
            "recommendations": ["Test recommendation"]
        }
        
        server.service.generate_predictive_analytics = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["generate_predictive_analytics"](
            target_variable="sales",
            prediction_horizon="30d",
            model_type="ensemble",
            include_confidence_intervals=True,
            feature_importance=True
        )
        
        assert result == mock_response
        server.service.generate_predictive_analytics.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_automate_business_processes(self, server):
        """Test business process automation."""
        # Mock the service method
        mock_response = {
            "workflow_id": str(uuid4()),
            "workflow_name": "Test Workflow",
            "process_type": "inventory_management",
            "automation_level": "semi_automated",
            "estimated_efficiency_gain": 0.4,
            "estimated_cost_savings": 5000.0,
            "recommendations": ["Test recommendation"]
        }
        
        server.service.automate_business_processes = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["automate_business_processes"](
            process_type="inventory_management",
            automation_level="semi_automated",
            trigger_conditions={"stock_level": "< 10"},
            workflow_steps=[
                {"action": "check_supplier", "params": {"supplier_id": "supplier_1"}}
            ],
            include_monitoring=True
        )
        
        assert result == mock_response
        server.service.automate_business_processes.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_advanced_reports(self, server):
        """Test advanced report creation."""
        # Mock the service method
        mock_response = {
            "report_id": str(uuid4()),
            "report_name": "Test Report",
            "report_type": "executive_dashboard",
            "visualizations": [
                {
                    "visualization_id": "chart_1",
                    "visualization_type": "line_chart",
                    "title": "Test Chart"
                }
            ],
            "summary_metrics": {"total_visualizations": 1},
            "recommendations": ["Test recommendation"]
        }
        
        server.service.create_advanced_reports = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["create_advanced_reports"](
            report_type="executive_dashboard",
            data_sources=["postgresql", "clickhouse"],
            visualization_types=["charts", "tables"],
            include_ai_insights=True,
            format="interactive"
        )
        
        assert result == mock_response
        server.service.create_advanced_reports.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_integrate_multi_source_data(self, server):
        """Test multi-source data integration."""
        # Mock the service method
        mock_response = {
            "integration_id": str(uuid4()),
            "integration_name": "Test Integration",
            "status": "completed",
            "records_processed": 1000,
            "records_successful": 950,
            "records_failed": 50,
            "processing_time_seconds": 45.2,
            "recommendations": ["Test recommendation"]
        }
        
        server.service.integrate_multi_source_data = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["integrate_multi_source_data"](
            source_systems=["postgresql", "clickhouse"],
            target_systems=["elasticsearch"],
            integration_type="real_time",
            data_transformation={"mapping": "test"},
            quality_checks=["completeness", "accuracy"],
            include_monitoring=True
        )
        
        assert result == mock_response
        server.service.integrate_multi_source_data.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_query_cross_domain_data(self, server):
        """Test cross-domain data querying."""
        # Mock the service method
        mock_response = {
            "query": "SELECT * FROM test",
            "results": [{"id": 1, "name": "test"}],
            "row_count": 1,
            "execution_time_ms": 45.2,
            "columns": ["id", "name"]
        }
        
        server.service.query_cross_domain_data = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["query_cross_domain_data"](
            query="SELECT * FROM test",
            domains=["product_intelligence", "market_intelligence"],
            limit=100
        )
        
        assert result == mock_response
        server.service.query_cross_domain_data.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_predictive_models(self, server):
        """Test predictive model updates."""
        # Mock the service method
        mock_response = {
            "model_id": "test_model",
            "model_name": "Test Model",
            "training_accuracy": 0.87,
            "validation_accuracy": 0.84,
            "deployment_status": "deployed",
            "recommendations": ["Test recommendation"]
        }
        
        server.service.update_predictive_models = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["update_predictive_models"](
            model_id="test_model",
            training_data={"features": [1, 2, 3]},
            model_parameters={"learning_rate": 0.01},
            validation_split=0.2
        )
        
        assert result == mock_response
        server.service.update_predictive_models.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_sync_workflow_data(self, server):
        """Test workflow data synchronization."""
        # Mock the service method
        mock_response = {
            "workflow_id": "test_workflow",
            "sync_type": "incremental",
            "status": "completed",
            "records_synced": 500,
            "sync_duration_seconds": 30.5,
            "recommendations": ["Test recommendation"]
        }
        
        server.service.sync_workflow_data = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["sync_workflow_data"](
            workflow_id="test_workflow",
            sync_type="incremental",
            target_systems=["elasticsearch", "redis"]
        )
        
        assert result == mock_response
        server.service.sync_workflow_data.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_process_advanced_analytics(self, server):
        """Test advanced analytics processing."""
        # Mock the service method
        mock_response = {
            "processing_id": str(uuid4()),
            "analytics_type": "correlation_analysis",
            "processing_time_ms": 1250.5,
            "results": {"correlation_matrix": {}},
            "insights": ["Test insight"],
            "recommendations": ["Test recommendation"]
        }
        
        server.service.process_advanced_analytics = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["process_advanced_analytics"](
            analytics_type="correlation_analysis",
            data_input={"data": [1, 2, 3]},
            processing_options={"method": "pearson"}
        )
        
        assert result == mock_response
        server.service.process_advanced_analytics.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary(self, server):
        """Test metrics summary retrieval."""
        # Mock the service method
        mock_response = {
            "duration_minutes": 60,
            "total_requests": 1250,
            "successful_requests": 1180,
            "failed_requests": 70,
            "average_response_time_ms": 85.5,
            "business_metrics": {"insights_generated": 45}
        }
        
        server.service.get_metrics_summary = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["get_metrics_summary"](duration_minutes=60)
        
        assert result == mock_response
        server.service.get_metrics_summary.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_health_status(self, server):
        """Test health status retrieval."""
        # Mock the service method
        mock_response = {
            "service": "advanced_business_tools",
            "status": "healthy",
            "components": {
                "cross_domain_analytics": "healthy",
                "predictive_analytics": "healthy"
            },
            "uptime_seconds": 86400
        }
        
        server.service.get_health_status = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["get_health_status"]()
        
        assert result == mock_response
        server.service.get_health_status.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_performance_recommendations(self, server):
        """Test performance recommendations retrieval."""
        # Mock the service method
        mock_response = [
            {
                "category": "Database",
                "priority": "high",
                "title": "Optimize queries",
                "description": "Query optimization needed",
                "expected_impact": "30% improvement"
            }
        ]
        
        server.service.get_performance_recommendations = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["get_performance_recommendations"]()
        
        assert result == mock_response
        server.service.get_performance_recommendations.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_system_status(self, server):
        """Test system status retrieval."""
        # Mock the service method
        mock_response = {
            "system_overview": {
                "name": "Advanced Business Tools MCP Server",
                "status": "healthy"
            },
            "components": {
                "database": "healthy",
                "cache": "healthy"
            },
            "performance": {
                "avg_response_time_ms": 85.5,
                "requests_per_second": 12.5
            }
        }
        
        server.service.get_system_status = AsyncMock(return_value=mock_response)
        
        # Test the tool
        result = await server.mcp.tools["get_system_status"]()
        
        assert result == mock_response
        server.service.get_system_status.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_error_handling(self, server):
        """Test error handling in tools."""
        # Mock service to raise an exception
        server.service.analyze_cross_domain_insights = AsyncMock(side_effect=Exception("Test error"))
        
        # Test that the tool handles errors gracefully
        with pytest.raises(Exception) as exc_info:
            await server.mcp.tools["analyze_cross_domain_insights"](
                domains=["product_intelligence"],
                analysis_type="correlation"
            )
        
        assert "Test error" in str(exc_info.value)
    
    def test_tool_registration(self, server):
        """Test that all tools are properly registered."""
        expected_tools = [
            "analyze_cross_domain_insights",
            "generate_predictive_analytics",
            "automate_business_processes",
            "create_advanced_reports",
            "integrate_multi_source_data",
            "query_cross_domain_data",
            "update_predictive_models",
            "sync_workflow_data",
            "process_advanced_analytics",
            "get_metrics_summary",
            "get_health_status",
            "get_performance_recommendations",
            "get_system_status"
        ]
        
        for tool_name in expected_tools:
            assert tool_name in server.mcp.tools
            assert callable(server.mcp.tools[tool_name])
    
    def test_middleware_setup(self, server):
        """Test middleware setup."""
        # FastMCP handles middleware differently, so we just verify the method exists
        assert hasattr(server, '_setup_middleware')
        assert callable(server._setup_middleware)
    
    def test_monitoring_tools_setup(self, server):
        """Test monitoring tools setup."""
        # Verify monitoring tools are set up
        assert hasattr(server, '_setup_monitoring_tools')
        assert callable(server._setup_monitoring_tools)
        
        # Check that monitoring tools are registered
        monitoring_tools = [
            "get_metrics_summary",
            "get_health_status", 
            "get_performance_recommendations",
            "get_system_status"
        ]
        
        for tool_name in monitoring_tools:
            assert tool_name in server.mcp.tools
