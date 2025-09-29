"""
Unit tests for Advanced Business Tools Core Service
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime, timezone
from uuid import uuid4

from components.mcp.advanced_business_tools.core import AdvancedBusinessToolsService
from components.mcp.advanced_business_tools.models import (
    CrossDomainInsightRequest,
    PredictiveAnalyticsRequest,
    BusinessProcessAutomationRequest,
    AdvancedReportRequest,
    DataIntegrationRequest
)


class TestAdvancedBusinessToolsService:
    """Test cases for Advanced Business Tools Service."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Mock database manager."""
        return Mock()
    
    @pytest.fixture
    def mock_cache_manager(self):
        """Mock cache manager."""
        return Mock()
    
    @pytest.fixture
    def mock_monitoring_service(self):
        """Mock monitoring service."""
        return Mock()
    
    @pytest.fixture
    def service(self, mock_db_manager, mock_cache_manager, mock_monitoring_service):
        """Create service instance with mocked dependencies."""
        service = AdvancedBusinessToolsService(
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager,
            monitoring_service=mock_monitoring_service
        )
        # Mock the sub-services
        service.cross_domain_service = Mock()
        service.cross_domain_service.analyze_insights = AsyncMock()
        service.predictive_analytics_service = Mock()
        service.predictive_analytics_service.generate_analytics = AsyncMock()
        service.business_process_automation_service = Mock()
        service.business_process_automation_service.automate_processes = AsyncMock()
        service.advanced_reporting_service = Mock()
        service.advanced_reporting_service.generate_report = AsyncMock()
        service.data_integration_service = Mock()
        service.data_integration_service.integrate_data = AsyncMock()
        return service
    
    def test_service_initialization(self, service):
        """Test service initialization."""
        assert service.db_manager is not None
        assert service.cache_manager is not None
        assert service.monitoring_service is not None
        assert service.cross_domain_service is not None
        assert service.predictive_service is not None
        assert service.automation_service is not None
        assert service.reporting_service is not None
        assert service.integration_service is not None
        assert service.cache == {}
    
    @pytest.mark.asyncio
    async def test_analyze_cross_domain_insights(self, service):
        """Test cross-domain insights analysis."""
        # Mock the cross-domain service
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
        
        service.cross_domain_service.analyze_insights = AsyncMock(return_value=mock_response)
        
        # Create request
        request = CrossDomainInsightRequest(
            domains=["product_intelligence", "market_intelligence"],
            analysis_type="correlation",
            time_period="30d",
            confidence_threshold=0.7,
            include_forecast=False
        )
        
        # Test the method
        result = await service.analyze_cross_domain_insights(request)
        
        assert result == mock_response
        service.cross_domain_service.analyze_insights.assert_called_once_with(request)
        service.monitoring_service.record_metric.assert_called()
    
    @pytest.mark.asyncio
    async def test_analyze_cross_domain_insights_with_cache(self, service):
        """Test cross-domain insights analysis with cache hit."""
        # Set up cache
        cache_key = "cross_domain_insights_product_intelligence_market_intelligence_correlation_30d"
        cached_response = {"cached": True, "insights": []}
        service.cache[cache_key] = cached_response
        
        # Create request
        request = CrossDomainInsightRequest(
            domains=["product_intelligence", "market_intelligence"],
            analysis_type="correlation",
            time_period="30d"
        )
        
        # Test the method
        result = await service.analyze_cross_domain_insights(request)
        
        assert result == cached_response
        # Should not call the service since we have a cache hit
        service.cross_domain_service.analyze_insights.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_generate_predictive_analytics(self, service):
        """Test predictive analytics generation."""
        # Mock the predictive service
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
        
        service.predictive_service.generate_predictions = AsyncMock(return_value=mock_response)
        
        # Create request
        request = PredictiveAnalyticsRequest(
            target_variable="sales",
            prediction_horizon="30d",
            model_type="ensemble",
            include_confidence_intervals=True,
            feature_importance=True
        )
        
        # Test the method
        result = await service.generate_predictive_analytics(request)
        
        assert result == mock_response
        service.predictive_service.generate_predictions.assert_called_once_with(request)
        service.monitoring_service.record_metric.assert_called()
    
    @pytest.mark.asyncio
    async def test_automate_business_processes(self, service):
        """Test business process automation."""
        # Mock the automation service
        mock_response = {
            "workflow_id": str(uuid4()),
            "workflow_name": "Test Workflow",
            "process_type": "inventory_management",
            "automation_level": "semi_automated",
            "estimated_efficiency_gain": 0.4,
            "estimated_cost_savings": 5000.0,
            "recommendations": ["Test recommendation"]
        }
        
        service.automation_service.create_workflow = AsyncMock(return_value=mock_response)
        
        # Create request
        request = BusinessProcessAutomationRequest(
            process_type="inventory_management",
            automation_level="semi_automated",
            trigger_conditions={"stock_level": "< 10"},
            workflow_steps=[
                {"action": "check_supplier", "params": {"supplier_id": "supplier_1"}}
            ],
            include_monitoring=True
        )
        
        # Test the method
        result = await service.automate_business_processes(request)
        
        assert result == mock_response
        service.automation_service.create_workflow.assert_called_once_with(request)
        service.monitoring_service.record_metric.assert_called()
    
    @pytest.mark.asyncio
    async def test_create_advanced_reports(self, service):
        """Test advanced report creation."""
        # Mock the reporting service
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
        
        service.reporting_service.generate_report = AsyncMock(return_value=mock_response)
        
        # Create request
        request = AdvancedReportRequest(
            report_type="executive_dashboard",
            data_sources=["postgresql", "clickhouse"],
            visualization_types=["charts", "tables"],
            include_ai_insights=True,
            format="interactive"
        )
        
        # Test the method
        result = await service.create_advanced_reports(request)
        
        assert result == mock_response
        service.reporting_service.generate_report.assert_called_once_with(request)
        service.monitoring_service.record_metric.assert_called()
    
    @pytest.mark.asyncio
    async def test_integrate_multi_source_data(self, service):
        """Test multi-source data integration."""
        # Mock the integration service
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
        
        service.integration_service.integrate_data = AsyncMock(return_value=mock_response)
        
        # Create request
        request = DataIntegrationRequest(
            source_systems=["postgresql", "clickhouse"],
            target_systems=["elasticsearch"],
            integration_type="real_time",
            data_transformation={"mapping": "test"},
            quality_checks=["completeness", "accuracy"],
            include_monitoring=True
        )
        
        # Test the method
        result = await service.integrate_multi_source_data(request)
        
        assert result == mock_response
        service.integration_service.integrate_data.assert_called_once_with(request)
        service.monitoring_service.record_metric.assert_called()
    
    @pytest.mark.asyncio
    async def test_query_cross_domain_data(self, service):
        """Test cross-domain data querying."""
        # Test the method
        result = await service.query_cross_domain_data(
            query="SELECT * FROM test",
            domains=["product_intelligence", "market_intelligence"],
            limit=100
        )
        
        assert result is not None
        assert "query" in result
        assert "results" in result
        assert "row_count" in result
        assert result.query == "SELECT * FROM test"
        assert result.row_count == 2  # Mock returns 2 domains
    
    @pytest.mark.asyncio
    async def test_update_predictive_models(self, service):
        """Test predictive model updates."""
        # Test the method
        result = await service.update_predictive_models(
            model_id="test_model",
            training_data={"features": [1, 2, 3]},
            model_parameters={"learning_rate": 0.01},
            validation_split=0.2
        )
        
        assert result is not None
        assert "model_id" in result
        assert "model_name" in result
        assert "training_accuracy" in result
        assert result.model_id == "test_model"
        assert result.training_accuracy == 0.87  # Mock value
    
    @pytest.mark.asyncio
    async def test_sync_workflow_data(self, service):
        """Test workflow data synchronization."""
        # Test the method
        result = await service.sync_workflow_data(
            workflow_id="test_workflow",
            sync_type="incremental",
            target_systems=["elasticsearch", "redis"]
        )
        
        assert result is not None
        assert "workflow_id" in result
        assert "sync_type" in result
        assert "status" in result
        assert result.workflow_id == "test_workflow"
        assert result.sync_type == "incremental"
        assert result.status == "completed"
    
    @pytest.mark.asyncio
    async def test_process_advanced_analytics(self, service):
        """Test advanced analytics processing."""
        # Test the method
        result = await service.process_advanced_analytics(
            analytics_type="correlation_analysis",
            data_input={"data": [1, 2, 3]},
            processing_options={"method": "pearson"}
        )
        
        assert result is not None
        assert "analytics_type" in result
        assert "processing_time_ms" in result
        assert "results" in result
        assert result.analytics_type == "correlation_analysis"
        assert result.processing_time_ms == 1250.5  # Mock value
    
    @pytest.mark.asyncio
    async def test_get_health_status(self, service):
        """Test health status retrieval."""
        # Test the method
        result = await service.get_health_status()
        
        assert result is not None
        assert "service" in result
        assert "status" in result
        assert "components" in result
        assert result.service == "advanced_business_tools"
        assert result.status == "healthy"
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary(self, service):
        """Test metrics summary retrieval."""
        # Test the method
        result = await service.get_metrics_summary(duration_minutes=60)
        
        assert result is not None
        assert "time_period_minutes" in result
        assert "total_requests" in result
        assert "successful_requests" in result
        assert "failed_requests" in result
        assert result.time_period_minutes == 60
        assert result.total_requests == 1250  # Mock value
    
    @pytest.mark.asyncio
    async def test_get_performance_recommendations(self, service):
        """Test performance recommendations retrieval."""
        # Test the method
        result = await service.get_performance_recommendations()
        
        assert result is not None
        assert isinstance(result, list)
        assert len(result) > 0
        assert "category" in result[0]
        assert "priority" in result[0]
        assert "title" in result[0]
    
    @pytest.mark.asyncio
    async def test_get_system_status(self, service):
        """Test system status retrieval."""
        # Test the method
        result = await service.get_system_status()
        
        assert result is not None
        assert "system_overview" in result
        assert "components" in result
        assert "performance" in result
        assert "configuration" in result
        assert result.system_overview["name"] == "Advanced Business Tools MCP Server"
    
    def test_cache_management(self, service):
        """Test cache management methods."""
        # Test cache clearing
        service.cache["test_key"] = "test_value"
        assert "test_key" in service.cache
        
        service.clear_all_cache()
        assert len(service.cache) == 0
        
        # Test specific cache clearing
        service.cache["predictive_test"] = "value1"
        service.cache["cross_domain_test"] = "value2"
        service.cache["report_test"] = "value3"
        
        service._clear_predictive_cache()
        assert "predictive_test" not in service.cache
        assert "cross_domain_test" in service.cache
        assert "report_test" in service.cache
        
        service._clear_cross_domain_cache()
        assert "cross_domain_test" not in service.cache
        assert "report_test" in service.cache
        
        service._clear_reporting_cache()
        assert "report_test" not in service.cache
    
    @pytest.mark.asyncio
    async def test_error_handling(self, service):
        """Test error handling in service methods."""
        # Mock service to raise an exception
        service.cross_domain_service.analyze_insights = AsyncMock(side_effect=Exception("Test error"))
        
        # Create request
        request = CrossDomainInsightRequest(
            domains=["product_intelligence"],
            analysis_type="correlation"
        )
        
        # Test that the method handles errors gracefully
        with pytest.raises(Exception) as exc_info:
            await service.analyze_cross_domain_insights(request)
        
        assert "Test error" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_retry_mechanism(self, service):
        """Test retry mechanism in service methods."""
        # Mock service to fail twice then succeed
        call_count = 0
        async def mock_analyze_insights(request):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("Temporary error")
            return {"insights": []}
        
        service.cross_domain_service.analyze_insights = mock_analyze_insights
        
        # Create request
        request = CrossDomainInsightRequest(
            domains=["product_intelligence"],
            analysis_type="correlation"
        )
        
        # Test that the method retries and eventually succeeds
        result = await service.analyze_cross_domain_insights(request)
        
        assert result == {"insights": []}
        assert call_count == 3  # Should have retried twice
    
    def test_service_dependencies(self, service):
        """Test that all service dependencies are properly initialized."""
        assert service.cross_domain_service is not None
        assert service.predictive_service is not None
        assert service.automation_service is not None
        assert service.reporting_service is not None
        assert service.integration_service is not None
        
        # Test that dependencies have the correct managers
        assert service.cross_domain_service.db_manager == service.db_manager
        assert service.cross_domain_service.cache_manager == service.cache_manager
        assert service.predictive_service.db_manager == service.db_manager
        assert service.predictive_service.cache_manager == service.cache_manager
