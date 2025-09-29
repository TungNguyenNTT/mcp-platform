"""
Tests for Dropshipping Automation Core Service
Comprehensive test suite for core business logic.
"""

import asyncio
import pytest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from components.mcp.dropshipping_automation.core import DropshippingAutomationService
from components.mcp.dropshipping_automation.database import DatabaseManager, DatabaseConfig
from components.mcp.dropshipping_automation.models import (
    WorkflowExecutionRequest,
    PlatformIntegrationRequest,
    ProcessOptimizationRequest,
    ExceptionHandlingRequest,
    PerformanceMonitoringRequest,
)


@pytest.fixture
def mock_db_manager():
    """Create a mock database manager."""
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    db_manager.postgres_pool = AsyncMock()
    db_manager.clickhouse_client = MagicMock()
    return db_manager


@pytest.fixture
def service_with_db(mock_db_manager):
    """Create a service instance with database."""
    return DropshippingAutomationService(db_manager=mock_db_manager)


@pytest.fixture
def service_without_db():
    """Create a service instance without database."""
    return DropshippingAutomationService(db_manager=None)


class TestDropshippingAutomationService:
    """Test cases for the core service."""
    
    def test_service_initialization_with_db(self, service_with_db):
        """Test service initialization with database."""
        assert service_with_db.db_manager is not None
        assert service_with_db.workflow_data_access is not None
        assert service_with_db.platform_integration_data_access is not None
        assert service_with_db.process_optimization_data_access is not None
        assert service_with_db.analytics_data_access is not None
        assert service_with_db.query_executor is not None
    
    def test_service_initialization_without_db(self, service_without_db):
        """Test service initialization without database."""
        assert service_without_db.db_manager is None
        assert service_without_db.workflow_data_access is None
        assert service_without_db.platform_integration_data_access is None
        assert service_without_db.process_optimization_data_access is None
        assert service_without_db.analytics_data_access is None
        assert service_without_db.query_executor is None


class TestWorkflowAutomation:
    """Test cases for workflow automation functionality."""
    
    @pytest.mark.asyncio
    async def test_automate_dropshipping_workflow_success(self, service_without_db):
        """Test successful workflow automation."""
        result = await service_without_db.automate_dropshipping_workflow(
            workflow_name="Test Product Management",
            workflow_type="product_management",
            execution_data={"product_id": "test_123", "category": "electronics"},
            priority=1
        )
        
        assert result["workflow_name"] == "Test Product Management"
        assert result["workflow_type"] == "product_management"
        assert result["status"] == "completed"
        assert "execution_id" in result
        assert "started_at" in result
        assert "completed_at" in result
        assert "duration_seconds" in result
        assert "steps" in result
        assert "metrics" in result
        assert "recommendations" in result
        
        # Verify workflow steps
        assert len(result["steps"]) > 0
        for step in result["steps"]:
            assert "step_number" in step
            assert "step_name" in step
            assert "step_type" in step
            assert "status" in step
            assert "duration_seconds" in step
            assert "results" in step
            assert "errors" in step
        
        # Verify metrics
        metrics = result["metrics"]
        assert "total_steps" in metrics
        assert "completed_steps" in metrics
        assert "success_rate" in metrics
        assert "total_duration_seconds" in metrics
        assert "avg_step_duration_seconds" in metrics
        assert "efficiency_score" in metrics
    
    @pytest.mark.asyncio
    async def test_automate_dropshipping_workflow_different_types(self, service_without_db):
        """Test workflow automation with different workflow types."""
        workflow_configs = [
            ("Product Management", "product_management", {"product_id": "prod_123"}),
            ("Order Processing", "order_processing", {"order_id": "order_456"}),
            ("Inventory Management", "inventory_management", {"inventory_id": "inv_789"})
        ]
        
        for workflow_name, workflow_type, execution_data in workflow_configs:
            result = await service_without_db.automate_dropshipping_workflow(
                workflow_name=workflow_name,
                workflow_type=workflow_type,
                execution_data=execution_data,
                priority=0
            )
            
            assert result["workflow_name"] == workflow_name
            assert result["workflow_type"] == workflow_type
            assert result["status"] == "completed"
            assert len(result["steps"]) > 0
    
    @pytest.mark.asyncio
    async def test_automate_dropshipping_workflow_with_priority(self, service_without_db):
        """Test workflow automation with different priority levels."""
        priorities = [0, 1, 5, 10]
        
        for priority in priorities:
            result = await service_without_db.automate_dropshipping_workflow(
                workflow_name=f"Priority {priority} Workflow",
                workflow_type="product_management",
                execution_data={"priority": priority},
                priority=priority
            )
            
            assert result["status"] == "completed"
            assert "metrics" in result
            assert result["metrics"]["efficiency_score"] >= 0
    
    @pytest.mark.asyncio
    async def test_automate_dropshipping_workflow_unknown_type(self, service_without_db):
        """Test workflow automation with unknown workflow type."""
        result = await service_without_db.automate_dropshipping_workflow(
            workflow_name="Unknown Type Workflow",
            workflow_type="unknown_type",
            execution_data={"test": "data"},
            priority=0
        )
        
        assert result["workflow_type"] == "unknown_type"
        assert result["status"] == "completed"
        # Should fall back to generic steps
        assert len(result["steps"]) == 2  # Generic fallback steps


class TestPlatformIntegration:
    """Test cases for platform integration functionality."""
    
    @pytest.mark.asyncio
    async def test_integrate_ecommerce_platforms_success(self, service_without_db):
        """Test successful platform integration."""
        result = await service_without_db.integrate_ecommerce_platforms(
            platform_name="Test Shopify Store",
            platform_type="ecommerce",
            integration_config={"api_version": "2023-10", "webhook_events": ["orders/create"]},
            credentials={"api_key": "test_key", "shop_domain": "test.myshopify.com"}
        )
        
        assert result["platform_name"] == "Test Shopify Store"
        assert result["platform_type"] == "ecommerce"
        assert result["status"] == "active"
        assert result["connection_status"] == "connected"
        assert "integration_id" in result
        assert "last_sync" in result
        assert "sync_frequency_minutes" in result
        assert "capabilities" in result
        assert "performance_metrics" in result
        assert "configuration" in result
        assert "created_at" in result
        
        # Verify capabilities
        capabilities = result["capabilities"]
        assert "product_sync" in capabilities
        assert "order_sync" in capabilities
        assert "inventory_sync" in capabilities
        assert "customer_sync" in capabilities
        assert "webhook_support" in capabilities
        
        # Verify performance metrics
        metrics = result["performance_metrics"]
        assert "api_response_time_ms" in metrics
        assert "sync_success_rate" in metrics
        assert "data_volume_processed" in metrics
        assert "error_rate" in metrics
    
    @pytest.mark.asyncio
    async def test_integrate_ecommerce_platforms_different_types(self, service_without_db):
        """Test platform integration with different platform types."""
        platform_configs = [
            ("Test Shopify", "ecommerce", {"api_version": "2023-10"}, {"api_key": "key1"}),
            ("Test Amazon", "marketplace", {"api_version": "v0"}, {"access_key": "key2"}),
            ("Test Stripe", "payment", {"api_version": "2023-10"}, {"secret_key": "key3"}),
            ("Test UPS", "shipping", {"api_version": "v1"}, {"api_key": "key4"})
        ]
        
        for platform_name, platform_type, config, credentials in platform_configs:
            result = await service_without_db.integrate_ecommerce_platforms(
                platform_name=platform_name,
                platform_type=platform_type,
                integration_config=config,
                credentials=credentials
            )
            
            assert result["platform_name"] == platform_name
            assert result["platform_type"] == platform_type
            assert result["status"] == "active"
            assert "capabilities" in result
            assert "performance_metrics" in result
    
    @pytest.mark.asyncio
    async def test_integrate_ecommerce_platforms_unknown_type(self, service_without_db):
        """Test platform integration with unknown platform type."""
        result = await service_without_db.integrate_ecommerce_platforms(
            platform_name="Unknown Platform",
            platform_type="unknown_type",
            integration_config={"test": "config"},
            credentials={"test": "creds"}
        )
        
        assert result["platform_name"] == "Unknown Platform"
        assert result["platform_type"] == "unknown_type"
        assert result["status"] == "active"
        # Should have default capabilities for unknown type
        assert "capabilities" in result


class TestProcessOptimization:
    """Test cases for process optimization functionality."""
    
    @pytest.mark.asyncio
    async def test_optimize_business_processes_success(self, service_without_db):
        """Test successful process optimization."""
        current_metrics = {
            "efficiency": 0.75,
            "cost_per_transaction": 2.50,
            "processing_time_minutes": 15,
            "error_rate": 0.05
        }
        optimization_goals = ["improve_efficiency", "reduce_costs", "speed_up_processing", "reduce_errors"]
        
        result = await service_without_db.optimize_business_processes(
            process_type="order_processing",
            current_metrics=current_metrics,
            optimization_goals=optimization_goals
        )
        
        assert result["process_type"] == "order_processing"
        assert result["current_metrics"] == current_metrics
        assert result["optimization_goals"] == optimization_goals
        assert "optimization_id" in result
        assert "recommendations" in result
        assert "overall_impact" in result
        assert "next_steps" in result
        assert "created_at" in result
        
        # Verify recommendations structure
        assert len(result["recommendations"]) > 0
        for recommendation in result["recommendations"]:
            assert "recommendation_id" in recommendation
            assert "title" in recommendation
            assert "description" in recommendation
            assert "impact_score" in recommendation
            assert "effort_level" in recommendation
            assert "expected_improvement" in recommendation
            assert "implementation_steps" in recommendation
            assert "estimated_roi" in recommendation
            assert "payback_period_days" in recommendation
        
        # Verify overall impact
        overall_impact = result["overall_impact"]
        assert "total_efficiency_gain" in overall_impact
        assert "total_cost_savings" in overall_impact
        assert "total_revenue_increase" in overall_impact
        assert "implementation_timeline_days" in overall_impact
        
        # Verify next steps
        assert len(result["next_steps"]) > 0
    
    @pytest.mark.asyncio
    async def test_optimize_business_processes_different_types(self, service_without_db):
        """Test process optimization with different process types."""
        process_types = ["pricing", "inventory", "monitoring", "performance", "cost_optimization"]
        
        for process_type in process_types:
            result = await service_without_db.optimize_business_processes(
                process_type=process_type,
                current_metrics={"test_metric": 0.5, "another_metric": 1.2},
                optimization_goals=["test_goal_1", "test_goal_2"]
            )
            
            assert result["process_type"] == process_type
            assert "recommendations" in result
            assert len(result["recommendations"]) > 0
            assert "overall_impact" in result
    
    @pytest.mark.asyncio
    async def test_optimize_business_processes_empty_goals(self, service_without_db):
        """Test process optimization with empty goals list."""
        result = await service_without_db.optimize_business_processes(
            process_type="test_process",
            current_metrics={"test": 0.5},
            optimization_goals=[]
        )
        
        assert result["optimization_goals"] == []
        assert "recommendations" in result
        assert len(result["recommendations"]) > 0


class TestExceptionHandling:
    """Test cases for exception handling functionality."""
    
    @pytest.mark.asyncio
    async def test_handle_exceptions_success(self, service_without_db):
        """Test successful exception handling."""
        exception_data = {
            "error_code": "API_RATE_LIMIT",
            "retry_after": 60,
            "request_id": "req_123",
            "endpoint": "/api/products"
        }
        
        result = await service_without_db.handle_exceptions(
            exception_type="API Rate Limit Exception",
            exception_data=exception_data,
            handling_strategy="auto"
        )
        
        assert result["exception_type"] == "API Rate Limit Exception"
        assert result["handling_strategy"] == "auto"
        assert result["status"] == "resolved"
        assert result["auto_resolved"] is True
        assert "exception_id" in result
        assert "resolution_time_seconds" in result
        assert "handling_actions" in result
        assert "resolution_details" in result
        assert "prevention_measures" in result
        assert "escalation_level" in result
        assert "notifications_sent" in result
        assert "created_at" in result
        assert "resolved_at" in result
        
        # Verify handling actions
        assert len(result["handling_actions"]) > 0
        for action in result["handling_actions"]:
            assert "action" in action
            assert "status" in action
            assert "duration_seconds" in action
            assert "result" in action
        
        # Verify resolution details
        resolution_details = result["resolution_details"]
        assert "root_cause" in resolution_details
        assert "resolution_method" in resolution_details
        assert "retry_count" in resolution_details
        assert "final_status" in resolution_details
        
        # Verify prevention measures
        assert len(result["prevention_measures"]) > 0
    
    @pytest.mark.asyncio
    async def test_handle_exceptions_different_strategies(self, service_without_db):
        """Test exception handling with different strategies."""
        strategies = ["auto", "manual", "hybrid"]
        
        for strategy in strategies:
            result = await service_without_db.handle_exceptions(
                exception_type="Test Exception",
                exception_data={"test": "data", "strategy": strategy},
                handling_strategy=strategy
            )
            
            assert result["handling_strategy"] == strategy
            assert result["status"] == "resolved"
            assert result["auto_resolved"] == (strategy == "auto")
    
    @pytest.mark.asyncio
    async def test_handle_exceptions_different_types(self, service_without_db):
        """Test exception handling with different exception types."""
        exception_types = [
            "API Rate Limit Exception",
            "Database Connection Exception",
            "Validation Exception",
            "Authentication Exception",
            "Timeout Exception"
        ]
        
        for exception_type in exception_types:
            result = await service_without_db.handle_exceptions(
                exception_type=exception_type,
                exception_data={"error_type": exception_type, "test": "data"},
                handling_strategy="auto"
            )
            
            assert result["exception_type"] == exception_type
            assert result["status"] == "resolved"
            assert "handling_actions" in result
            assert len(result["handling_actions"]) > 0


class TestPerformanceMonitoring:
    """Test cases for performance monitoring functionality."""
    
    @pytest.mark.asyncio
    async def test_monitor_automation_performance_success(self, service_without_db):
        """Test successful performance monitoring."""
        result = await service_without_db.monitor_automation_performance(
            monitoring_scope="all",
            time_period_hours=24
        )
        
        assert result["scope"] == "all"
        assert result["time_period_hours"] == 24
        assert result["overall_health"] == "healthy"
        assert "monitoring_id" in result
        assert "monitoring_start" in result
        assert "monitoring_end" in result
        assert "performance_metrics" in result
        assert "alerts" in result
        assert "recommendations" in result
        assert "trends" in result
        
        # Verify performance metrics structure
        metrics = result["performance_metrics"]
        assert "workflow_execution" in metrics
        assert "platform_integrations" in metrics
        assert "process_optimization" in metrics
        assert "exception_handling" in metrics
        
        # Verify workflow execution metrics
        workflow_metrics = metrics["workflow_execution"]
        assert "total_executions" in workflow_metrics
        assert "success_rate" in workflow_metrics
        assert "avg_execution_time_seconds" in workflow_metrics
        assert "failed_executions" in workflow_metrics
        assert "retry_rate" in workflow_metrics
        
        # Verify platform integration metrics
        platform_metrics = metrics["platform_integrations"]
        assert "active_integrations" in platform_metrics
        assert "sync_success_rate" in platform_metrics
        assert "avg_sync_time_seconds" in platform_metrics
        assert "failed_syncs" in platform_metrics
        assert "data_volume_processed" in platform_metrics
        
        # Verify process optimization metrics
        optimization_metrics = metrics["process_optimization"]
        assert "rules_active" in optimization_metrics
        assert "optimizations_applied" in optimization_metrics
        assert "avg_improvement_percent" in optimization_metrics
        assert "cost_savings" in optimization_metrics
        assert "time_savings_hours" in optimization_metrics
        
        # Verify exception handling metrics
        exception_metrics = metrics["exception_handling"]
        assert "exceptions_handled" in exception_metrics
        assert "auto_resolution_rate" in exception_metrics
        assert "avg_resolution_time_seconds" in exception_metrics
        assert "escalated_exceptions" in exception_metrics
        
        # Verify alerts structure
        assert len(result["alerts"]) >= 0  # May have alerts or not
        for alert in result["alerts"]:
            assert "alert_id" in alert
            assert "severity" in alert
            assert "title" in alert
            assert "description" in alert
            assert "metric" in alert
            assert "current_value" in alert
            assert "threshold" in alert
            assert "timestamp" in alert
            assert "status" in alert
        
        # Verify recommendations structure
        assert len(result["recommendations"]) > 0
        for recommendation in result["recommendations"]:
            assert "recommendation_id" in recommendation
            assert "priority" in recommendation
            assert "title" in recommendation
            assert "description" in recommendation
            assert "expected_impact" in recommendation
            assert "effort_required" in recommendation
        
        # Verify trends structure
        trends = result["trends"]
        assert "performance_trend" in trends
        assert "error_trend" in trends
        assert "efficiency_trend" in trends
        assert "cost_trend" in trends
    
    @pytest.mark.asyncio
    async def test_monitor_automation_performance_different_scopes(self, service_without_db):
        """Test performance monitoring with different scopes."""
        scopes = ["all", "workflows", "integrations", "processes"]
        
        for scope in scopes:
            result = await service_without_db.monitor_automation_performance(
                monitoring_scope=scope,
                time_period_hours=12
            )
            
            assert result["scope"] == scope
            assert result["time_period_hours"] == 12
            assert "performance_metrics" in result
            assert "alerts" in result
            assert "recommendations" in result
    
    @pytest.mark.asyncio
    async def test_monitor_automation_performance_different_time_periods(self, service_without_db):
        """Test performance monitoring with different time periods."""
        time_periods = [1, 6, 12, 24, 48, 168]  # 1h, 6h, 12h, 24h, 48h, 1 week
        
        for time_period in time_periods:
            result = await service_without_db.monitor_automation_performance(
                monitoring_scope="all",
                time_period_hours=time_period
            )
            
            assert result["time_period_hours"] == time_period
            assert "performance_metrics" in result


class TestWorkflowSteps:
    """Test cases for workflow step execution."""
    
    def test_get_workflow_steps_product_management(self, service_without_db):
        """Test getting workflow steps for product management."""
        steps = service_without_db._get_workflow_steps("product_management")
        
        assert len(steps) == 5
        assert steps[0]["name"] == "Validate Product Data"
        assert steps[0]["type"] == "validation"
        assert steps[0]["timeout"] == 30
        assert steps[1]["name"] == "Check Competitor Pricing"
        assert steps[1]["type"] == "analysis"
        assert steps[1]["timeout"] == 60
    
    def test_get_workflow_steps_order_processing(self, service_without_db):
        """Test getting workflow steps for order processing."""
        steps = service_without_db._get_workflow_steps("order_processing")
        
        assert len(steps) == 5
        assert steps[0]["name"] == "Receive Order"
        assert steps[0]["type"] == "reception"
        assert steps[0]["timeout"] == 15
        assert steps[1]["name"] == "Validate Inventory"
        assert steps[1]["type"] == "validation"
        assert steps[1]["timeout"] == 30
    
    def test_get_workflow_steps_inventory_management(self, service_without_db):
        """Test getting workflow steps for inventory management."""
        steps = service_without_db._get_workflow_steps("inventory_management")
        
        assert len(steps) == 4
        assert steps[0]["name"] == "Fetch Inventory Data"
        assert steps[0]["type"] == "data_fetch"
        assert steps[0]["timeout"] == 45
        assert steps[1]["name"] == "Compare Stock Levels"
        assert steps[1]["type"] == "comparison"
        assert steps[1]["timeout"] == 30
    
    def test_get_workflow_steps_unknown_type(self, service_without_db):
        """Test getting workflow steps for unknown type."""
        steps = service_without_db._get_workflow_steps("unknown_type")
        
        assert len(steps) == 2  # Generic fallback
        assert steps[0]["name"] == "Generic Step 1"
        assert steps[0]["type"] == "generic"
        assert steps[0]["timeout"] == 30
        assert steps[1]["name"] == "Generic Step 2"
        assert steps[1]["type"] == "generic"
        assert steps[1]["timeout"] == 30


class TestWorkflowMetrics:
    """Test cases for workflow metrics calculation."""
    
    def test_calculate_workflow_metrics_all_completed(self, service_without_db):
        """Test workflow metrics calculation with all steps completed."""
        steps = [
            {"status": "completed", "duration_seconds": 10.0},
            {"status": "completed", "duration_seconds": 15.0},
            {"status": "completed", "duration_seconds": 20.0}
        ]
        
        metrics = service_without_db._calculate_workflow_metrics(steps)
        
        assert metrics["total_steps"] == 3
        assert metrics["completed_steps"] == 3
        assert metrics["success_rate"] == 1.0
        assert metrics["total_duration_seconds"] == 45.0
        assert metrics["avg_step_duration_seconds"] == 15.0
        assert metrics["efficiency_score"] == 1.0
    
    def test_calculate_workflow_metrics_some_failed(self, service_without_db):
        """Test workflow metrics calculation with some steps failed."""
        steps = [
            {"status": "completed", "duration_seconds": 10.0},
            {"status": "failed", "duration_seconds": 5.0},
            {"status": "completed", "duration_seconds": 20.0}
        ]
        
        metrics = service_without_db._calculate_workflow_metrics(steps)
        
        assert metrics["total_steps"] == 3
        assert metrics["completed_steps"] == 2
        assert metrics["success_rate"] == 2/3
        assert metrics["total_duration_seconds"] == 35.0
        assert metrics["avg_step_duration_seconds"] == round(35.0/3, 2)
        assert metrics["efficiency_score"] == 2/3
    
    def test_calculate_workflow_metrics_empty_steps(self, service_without_db):
        """Test workflow metrics calculation with empty steps."""
        steps = []
        
        metrics = service_without_db._calculate_workflow_metrics(steps)
        
        assert metrics["total_steps"] == 0
        assert metrics["completed_steps"] == 0
        assert metrics["success_rate"] == 0
        assert metrics["total_duration_seconds"] == 0
        assert metrics["avg_step_duration_seconds"] == 0
        assert metrics["efficiency_score"] == 0


class TestWorkflowRecommendations:
    """Test cases for workflow recommendations generation."""
    
    def test_generate_workflow_recommendations_good_performance(self, service_without_db):
        """Test workflow recommendations with good performance."""
        execution_results = {
            "metrics": {
                "success_rate": 0.95,
                "avg_step_duration_seconds": 30.0
            }
        }
        
        recommendations = service_without_db._generate_workflow_recommendations(execution_results)
        
        # Should have no recommendations for good performance
        assert len(recommendations) == 0
    
    def test_generate_workflow_recommendations_low_success_rate(self, service_without_db):
        """Test workflow recommendations with low success rate."""
        execution_results = {
            "metrics": {
                "success_rate": 0.85,  # Below 90% threshold
                "avg_step_duration_seconds": 30.0
            }
        }
        
        recommendations = service_without_db._generate_workflow_recommendations(execution_results)
        
        assert len(recommendations) == 1
        assert recommendations[0]["type"] == "reliability"
        assert recommendations[0]["title"] == "Improve Workflow Reliability"
        assert recommendations[0]["priority"] == "high"
    
    def test_generate_workflow_recommendations_slow_steps(self, service_without_db):
        """Test workflow recommendations with slow steps."""
        execution_results = {
            "metrics": {
                "success_rate": 0.95,
                "avg_step_duration_seconds": 90.0  # Above 60s threshold
            }
        }
        
        recommendations = service_without_db._generate_workflow_recommendations(execution_results)
        
        assert len(recommendations) == 1
        assert recommendations[0]["type"] == "performance"
        assert recommendations[0]["title"] == "Optimize Step Performance"
        assert recommendations[0]["priority"] == "medium"
    
    def test_generate_workflow_recommendations_both_issues(self, service_without_db):
        """Test workflow recommendations with both issues."""
        execution_results = {
            "metrics": {
                "success_rate": 0.80,  # Below 90% threshold
                "avg_step_duration_seconds": 120.0  # Above 60s threshold
            }
        }
        
        recommendations = service_without_db._generate_workflow_recommendations(execution_results)
        
        assert len(recommendations) == 2
        
        # Check reliability recommendation
        reliability_rec = next(r for r in recommendations if r["type"] == "reliability")
        assert reliability_rec["priority"] == "high"
        
        # Check performance recommendation
        performance_rec = next(r for r in recommendations if r["type"] == "performance")
        assert performance_rec["priority"] == "medium"


if __name__ == "__main__":
    pytest.main([__file__])
