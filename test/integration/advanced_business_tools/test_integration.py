"""
Integration tests for Advanced Business Tools MCP Server
"""

import pytest
import asyncio
import json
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


class TestAdvancedBusinessToolsIntegration:
    """Integration tests for Advanced Business Tools MCP Server."""
    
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
    
    @pytest.mark.asyncio
    async def test_end_to_end_cross_domain_analysis(self, server):
        """Test end-to-end cross-domain analysis workflow."""
        # Mock the service response
        mock_response = {
            "insights": [
                {
                    "id": str(uuid4()),
                    "insight_type": "correlation",
                    "domain_combination": "product_intelligence + market_intelligence",
                    "insight_title": "Product-Market Correlation Analysis",
                    "insight_description": "Strong correlation between product performance and market trends",
                    "confidence_score": 0.85,
                    "impact_score": 0.75,
                    "data_sources": ["product_intelligence", "market_intelligence"],
                    "insight_data": {
                        "correlation_strength": 0.78,
                        "data_points": 1500,
                        "time_span": "30d",
                        "key_findings": [
                            "Strong correlation detected between product and market intelligence",
                            "Trend analysis shows correlation patterns in 30d",
                            "Data quality score: 0.87"
                        ]
                    }
                }
            ],
            "analysis_summary": {
                "total_insights": 1,
                "high_confidence_insights": 1,
                "high_impact_insights": 1,
                "average_confidence": 0.85,
                "average_impact": 0.75
            },
            "correlation_matrix": {
                "product_intelligence": {
                    "market_intelligence": 0.78,
                    "customer_intelligence": 0.65
                },
                "market_intelligence": {
                    "customer_intelligence": 0.72
                }
            },
            "trend_analysis": {
                "overall_trend": "upward",
                "trend_strength": 0.78,
                "seasonality": "moderate"
            },
            "recommendations": [
                "Focus on 1 high-confidence insights for immediate action",
                "Leverage 1 strong domain correlations for predictive modeling",
                "Strong trend detected - consider trend-following strategies"
            ],
            "processing_time_ms": 1250,
            "data_quality_score": 0.92
        }
        
        server.service.analyze_cross_domain_insights = AsyncMock(return_value=mock_response)
        
        # Test the complete workflow
        result = await server.mcp.tools["analyze_cross_domain_insights"](
            domains=["product_intelligence", "market_intelligence"],
            analysis_type="correlation",
            time_period="30d",
            confidence_threshold=0.7,
            include_forecast=False
        )
        
        # Verify the result
        assert result == mock_response
        assert len(result["insights"]) == 1
        assert result["insights"][0]["confidence_score"] == 0.85
        assert result["analysis_summary"]["total_insights"] == 1
        assert len(result["recommendations"]) > 0
        
        # Verify service was called correctly
        server.service.analyze_cross_domain_insights.assert_called_once()
        call_args = server.service.analyze_cross_domain_insights.call_args[0][0]
        assert call_args.domains == ["product_intelligence", "market_intelligence"]
        assert call_args.analysis_type == "correlation"
        assert call_args.time_period == "30d"
    
    @pytest.mark.asyncio
    async def test_end_to_end_predictive_analytics(self, server):
        """Test end-to-end predictive analytics workflow."""
        # Mock the service response
        mock_response = {
            "model_id": str(uuid4()),
            "model_name": "sales_ensemble_model",
            "model_type": "ensemble",
            "target_variable": "sales",
            "predictions": [
                {
                    "date": "2024-01-01",
                    "predicted_value": 120.5,
                    "confidence_interval_lower": 108.5,
                    "confidence_interval_upper": 132.5,
                    "actual_value": None,
                    "prediction_accuracy": None
                },
                {
                    "date": "2024-01-02",
                    "predicted_value": 125.2,
                    "confidence_interval_lower": 112.7,
                    "confidence_interval_upper": 137.7,
                    "actual_value": 123.8,
                    "prediction_accuracy": 0.989
                }
            ],
            "model_performance": {
                "accuracy": 0.87,
                "precision": 0.85,
                "recall": 0.89,
                "f1_score": 0.87,
                "auc": 0.91
            },
            "feature_importance": [
                {
                    "feature_name": "price",
                    "importance_score": 0.35,
                    "rank": 1
                },
                {
                    "feature_name": "marketing_spend",
                    "importance_score": 0.28,
                    "rank": 2
                }
            ],
            "model_accuracy": 0.87,
            "training_samples": 10000,
            "validation_metrics": {
                "cross_validation_score": 0.83,
                "holdout_accuracy": 0.81
            },
            "recommendations": [
                "Excellent model performance - consider deploying to production",
                "Ensemble model provides robust predictions - maintain model diversity"
            ],
            "processing_time_ms": 2500
        }
        
        server.service.generate_predictive_analytics = AsyncMock(return_value=mock_response)
        
        # Test the complete workflow
        result = await server.mcp.tools["generate_predictive_analytics"](
            target_variable="sales",
            prediction_horizon="30d",
            model_type="ensemble",
            include_confidence_intervals=True,
            feature_importance=True
        )
        
        # Verify the result
        assert result == mock_response
        assert result["model_type"] == "ensemble"
        assert result["target_variable"] == "sales"
        assert len(result["predictions"]) == 2
        assert result["model_accuracy"] == 0.87
        assert len(result["feature_importance"]) == 2
        assert len(result["recommendations"]) > 0
        
        # Verify service was called correctly
        server.service.generate_predictive_analytics.assert_called_once()
        call_args = server.service.generate_predictive_analytics.call_args[0][0]
        assert call_args.target_variable == "sales"
        assert call_args.prediction_horizon == "30d"
        assert call_args.model_type == "ensemble"
    
    @pytest.mark.asyncio
    async def test_end_to_end_business_process_automation(self, server):
        """Test end-to-end business process automation workflow."""
        # Mock the service response
        mock_response = {
            "workflow_id": str(uuid4()),
            "workflow_name": "Semi-Automated Inventory Management Workflow",
            "process_type": "inventory_management",
            "automation_level": "semi_automated",
            "workflow_steps": [
                {
                    "step_id": "step_1",
                    "step_name": "Check Stock Levels",
                    "step_type": "action",
                    "parameters": {"threshold": 10},
                    "dependencies": [],
                    "timeout_seconds": 300,
                    "retry_count": 0
                },
                {
                    "step_id": "step_2",
                    "step_name": "Notify Supplier",
                    "step_type": "action",
                    "parameters": {"supplier_id": "supplier_1"},
                    "dependencies": ["step_1"],
                    "timeout_seconds": 300,
                    "retry_count": 0
                }
            ],
            "trigger_conditions": {"stock_level": "< 10"},
            "monitoring_config": {
                "monitoring_enabled": True,
                "alert_conditions": [
                    {
                        "condition": "step_failure_rate > 5%",
                        "severity": "warning",
                        "action": "notify_team"
                    }
                ]
            },
            "estimated_efficiency_gain": 0.4,
            "estimated_cost_savings": 5000.0,
            "deployment_status": "configured",
            "recommendations": [
                "High efficiency gain expected - consider full deployment",
                "Define clear human intervention points",
                "Implement approval workflows for critical decisions"
            ]
        }
        
        server.service.automate_business_processes = AsyncMock(return_value=mock_response)
        
        # Test the complete workflow
        result = await server.mcp.tools["automate_business_processes"](
            process_type="inventory_management",
            automation_level="semi_automated",
            trigger_conditions={"stock_level": "< 10"},
            workflow_steps=[
                {"action": "check_supplier", "params": {"supplier_id": "supplier_1"}}
            ],
            include_monitoring=True
        )
        
        # Verify the result
        assert result == mock_response
        assert result["process_type"] == "inventory_management"
        assert result["automation_level"] == "semi_automated"
        assert len(result["workflow_steps"]) == 2
        assert result["estimated_efficiency_gain"] == 0.4
        assert result["estimated_cost_savings"] == 5000.0
        assert len(result["recommendations"]) > 0
        
        # Verify service was called correctly
        server.service.automate_business_processes.assert_called_once()
        call_args = server.service.automate_business_processes.call_args[0][0]
        assert call_args.process_type == "inventory_management"
        assert call_args.automation_level == "semi_automated"
    
    @pytest.mark.asyncio
    async def test_end_to_end_advanced_reporting(self, server):
        """Test end-to-end advanced reporting workflow."""
        # Mock the service response
        mock_response = {
            "report_id": str(uuid4()),
            "report_name": "Executive Dashboard - postgresql + clickhouse (2024-01-15)",
            "report_type": "executive_dashboard",
            "data_sources": ["postgresql", "clickhouse"],
            "visualizations": [
                {
                    "visualization_id": "chart_1",
                    "visualization_type": "line_chart",
                    "title": "Revenue Trend Analysis",
                    "data": {
                        "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
                        "datasets": [
                            {
                                "label": "Revenue",
                                "data": [120000, 135000, 142000, 138000, 155000, 168000],
                                "borderColor": "#3B82F6"
                            }
                        ]
                    },
                    "position": {"x": 0, "y": 0, "width": 6, "height": 4}
                }
            ],
            "ai_insights": [
                {
                    "insight_id": "insight_1",
                    "insight_type": "trend_analysis",
                    "title": "Strong Revenue Growth Detected",
                    "description": "Revenue has shown consistent growth over the past 6 months with a 12.5% increase.",
                    "confidence_score": 0.92,
                    "supporting_data": {
                        "trend_direction": "upward",
                        "growth_rate": 12.5
                    },
                    "recommendations": [
                        "Continue focusing on high-value customer acquisition",
                        "Accelerate new product development pipeline"
                    ]
                }
            ],
            "summary_metrics": {
                "total_visualizations": 1,
                "data_sources_analyzed": 2,
                "key_metrics": {
                    "total_revenue": 168000,
                    "active_customers": 2450,
                    "conversion_rate": 3.2
                }
            },
            "report_url": "https://reports.mcp-platform.com/advanced/test-report-id",
            "file_path": None,
            "file_size_bytes": None,
            "status": "completed",
            "recommendations": [
                "Schedule regular executive review sessions",
                "Implement real-time alerting for critical metrics"
            ]
        }
        
        server.service.create_advanced_reports = AsyncMock(return_value=mock_response)
        
        # Test the complete workflow
        result = await server.mcp.tools["create_advanced_reports"](
            report_type="executive_dashboard",
            data_sources=["postgresql", "clickhouse"],
            visualization_types=["charts", "tables"],
            include_ai_insights=True,
            format="interactive"
        )
        
        # Verify the result
        assert result == mock_response
        assert result["report_type"] == "executive_dashboard"
        assert len(result["data_sources"]) == 2
        assert len(result["visualizations"]) == 1
        assert len(result["ai_insights"]) == 1
        assert result["status"] == "completed"
        assert result["report_url"] is not None
        assert len(result["recommendations"]) > 0
        
        # Verify service was called correctly
        server.service.create_advanced_reports.assert_called_once()
        call_args = server.service.create_advanced_reports.call_args[0][0]
        assert call_args.report_type == "executive_dashboard"
        assert call_args.data_sources == ["postgresql", "clickhouse"]
        assert call_args.include_ai_insights == True
    
    @pytest.mark.asyncio
    async def test_end_to_end_data_integration(self, server):
        """Test end-to-end data integration workflow."""
        # Mock the service response
        mock_response = {
            "integration_id": str(uuid4()),
            "integration_name": "Real Time Integration: 2 Sources → 1 Targets",
            "source_systems": ["postgresql", "clickhouse"],
            "target_systems": ["elasticsearch"],
            "integration_type": "real_time",
            "status": "completed",
            "records_processed": 1000,
            "records_successful": 950,
            "records_failed": 50,
            "data_quality_results": [
                {
                    "check_type": "completeness",
                    "passed": True,
                    "score": 0.95,
                    "details": {
                        "total_records": 1000,
                        "complete_records": 950,
                        "completeness_rate": 0.95
                    },
                    "recommendations": [
                        "Implement data validation at source systems",
                        "Add default values for optional fields"
                    ]
                }
            ],
            "processing_time_seconds": 45.2,
            "throughput_records_per_second": 22.1,
            "error_details": [
                {
                    "source_system": "postgresql",
                    "error_count": 30,
                    "error_types": ["validation_error", "connection_timeout"],
                    "sample_errors": [
                        "Validation failed for record 1: Invalid data format",
                        "Validation failed for record 2: Invalid data format"
                    ]
                }
            ],
            "recommendations": [
                "Good integration success rate - monitor for improvements",
                "High data quality achieved - implement quality monitoring",
                "Optimize PostgreSQL queries for better extraction performance"
            ]
        }
        
        server.service.integrate_multi_source_data = AsyncMock(return_value=mock_response)
        
        # Test the complete workflow
        result = await server.mcp.tools["integrate_multi_source_data"](
            source_systems=["postgresql", "clickhouse"],
            target_systems=["elasticsearch"],
            integration_type="real_time",
            data_transformation={"mapping": "test"},
            quality_checks=["completeness", "accuracy"],
            include_monitoring=True
        )
        
        # Verify the result
        assert result == mock_response
        assert result["integration_type"] == "real_time"
        assert len(result["source_systems"]) == 2
        assert len(result["target_systems"]) == 1
        assert result["status"] == "completed"
        assert result["records_processed"] == 1000
        assert result["records_successful"] == 950
        assert result["records_failed"] == 50
        assert len(result["data_quality_results"]) == 1
        assert len(result["recommendations"]) > 0
        
        # Verify service was called correctly
        server.service.integrate_multi_source_data.assert_called_once()
        call_args = server.service.integrate_multi_source_data.call_args[0][0]
        assert call_args.source_systems == ["postgresql", "clickhouse"]
        assert call_args.target_systems == ["elasticsearch"]
        assert call_args.integration_type == "real_time"
    
    @pytest.mark.asyncio
    async def test_monitoring_and_health_checks(self, server):
        """Test monitoring and health check integration."""
        # Mock health status response
        health_response = {
            "service": "advanced_business_tools",
            "status": "healthy",
            "components": {
                "cross_domain_analytics": "healthy",
                "predictive_analytics": "healthy",
                "business_process_automation": "healthy",
                "advanced_reporting": "healthy",
                "data_integration": "healthy"
            },
            "dependencies": {
                "postgresql": "healthy",
                "clickhouse": "healthy",
                "redis": "healthy",
                "elasticsearch": "healthy"
            },
            "uptime_seconds": 86400,
            "version": "1.0.0"
        }
        
        server.service.get_health_status = AsyncMock(return_value=health_response)
        
        # Test health check
        result = await server.mcp.tools["get_health_status"]()
        
        assert result == health_response
        assert result["status"] == "healthy"
        assert len(result["components"]) == 5
        assert len(result["dependencies"]) == 4
        
        # Mock metrics summary response
        metrics_response = {
            "time_period_minutes": 60,
            "total_requests": 1250,
            "successful_requests": 1180,
            "failed_requests": 70,
            "average_response_time_ms": 85.5,
            "p95_response_time_ms": 150.2,
            "p99_response_time_ms": 300.8,
            "error_rate_percent": 5.6,
            "throughput_requests_per_second": 12.5,
            "business_metrics": {
                "cross_domain_insights_generated": 45,
                "predictive_models_trained": 3,
                "workflows_automated": 12,
                "reports_generated": 8,
                "data_integration_jobs": 5
            }
        }
        
        server.service.get_metrics_summary = AsyncMock(return_value=metrics_response)
        
        # Test metrics summary
        result = await server.mcp.tools["get_metrics_summary"](duration_minutes=60)
        
        assert result == metrics_response
        assert result["total_requests"] == 1250
        assert result["successful_requests"] == 1180
        assert result["failed_requests"] == 70
        assert result["error_rate_percent"] == 5.6
        assert len(result["business_metrics"]) == 5
    
    @pytest.mark.asyncio
    async def test_error_handling_and_recovery(self, server):
        """Test error handling and recovery mechanisms."""
        # Test service error handling
        server.service.analyze_cross_domain_insights = AsyncMock(side_effect=Exception("Database connection failed"))
        
        with pytest.raises(Exception) as exc_info:
            await server.mcp.tools["analyze_cross_domain_insights"](
                domains=["product_intelligence"],
                analysis_type="correlation"
            )
        
        assert "Database connection failed" in str(exc_info.value)
        
        # Test retry mechanism
        call_count = 0
        async def mock_with_retry(request):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("Temporary network error")
            return {"insights": [], "status": "success"}
        
        server.service.analyze_cross_domain_insights = mock_with_retry
        
        result = await server.mcp.tools["analyze_cross_domain_insights"](
            domains=["product_intelligence"],
            analysis_type="correlation"
        )
        
        assert result["status"] == "success"
        assert call_count == 3  # Should have retried twice
    
    @pytest.mark.asyncio
    async def test_concurrent_operations(self, server):
        """Test concurrent operations handling."""
        # Mock service responses
        server.service.analyze_cross_domain_insights = AsyncMock(return_value={"insights": []})
        server.service.generate_predictive_analytics = AsyncMock(return_value={"predictions": []})
        server.service.create_advanced_reports = AsyncMock(return_value={"visualizations": []})
        
        # Run concurrent operations
        tasks = [
            server.mcp.tools["analyze_cross_domain_insights"](
                domains=["product_intelligence"],
                analysis_type="correlation"
            ),
            server.mcp.tools["generate_predictive_analytics"](
                target_variable="sales",
                prediction_horizon="30d"
            ),
            server.mcp.tools["create_advanced_reports"](
                report_type="executive_dashboard",
                data_sources=["postgresql"]
            )
        ]
        
        results = await asyncio.gather(*tasks)
        
        # Verify all operations completed
        assert len(results) == 3
        assert all(result is not None for result in results)
        
        # Verify all services were called
        server.service.analyze_cross_domain_insights.assert_called_once()
        server.service.generate_predictive_analytics.assert_called_once()
        server.service.create_advanced_reports.assert_called_once()
    
    def test_tool_parameter_validation(self, server):
        """Test tool parameter validation."""
        # Test required parameters
        with pytest.raises(TypeError):
            server.mcp.tools["analyze_cross_domain_insights"]()
        
        with pytest.raises(TypeError):
            server.mcp.tools["generate_predictive_analytics"]()
        
        with pytest.raises(TypeError):
            server.mcp.tools["automate_business_processes"]()
        
        # Test parameter types
        with pytest.raises(TypeError):
            server.mcp.tools["analyze_cross_domain_insights"](
                domains="invalid_type",  # Should be list
                analysis_type="correlation"
            )
        
        with pytest.raises(TypeError):
            server.mcp.tools["generate_predictive_analytics"](
                target_variable="sales",
                prediction_horizon="30d",
                model_type="ensemble",
                include_confidence_intervals="invalid_type"  # Should be bool
            )
    
    def test_tool_registration_completeness(self, server):
        """Test that all required tools are registered."""
        required_tools = [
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
        
        for tool_name in required_tools:
            assert tool_name in server.mcp.tools
            assert callable(server.mcp.tools[tool_name])
            
            # Test that tool has proper signature
            tool = server.mcp.tools[tool_name]
            assert hasattr(tool, '__call__')
