"""
Tests for Workflow Orchestration Core Service
"""

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from datetime import datetime, timezone

from components.mcp.workflow_orchestration.core import WorkflowOrchestrationService
from components.mcp.workflow_orchestration.models import (
    WorkflowDefinition, WorkflowExecution, WorkflowDependency
)


@pytest.fixture
def mock_db_manager():
    """Mock database manager."""
    manager = AsyncMock()
    manager.create_workflow_definition = AsyncMock(return_value={"success": True})
    manager.get_workflow_definition = AsyncMock(return_value=None)
    manager.update_workflow_definition = AsyncMock(return_value={"success": True})
    manager.create_workflow_execution = AsyncMock(return_value={"success": True})
    manager.update_workflow_execution = AsyncMock(return_value={"success": True})
    manager.get_workflow_execution_by_id = AsyncMock(return_value=None)
    manager.query_workflow_definitions = AsyncMock(return_value=[])
    manager.query_workflow_executions = AsyncMock(return_value=[])
    manager.query_workflow_schedules = AsyncMock(return_value=[])
    manager.query_workflow_dependencies = AsyncMock(return_value=[])
    manager.get_workflow_dependencies = AsyncMock(return_value=[])
    manager.get_recent_workflow_executions = AsyncMock(return_value=[])
    manager.sync_workflow_analytics = AsyncMock(return_value=1)
    return manager


@pytest.fixture
def mock_cache_manager():
    """Mock cache manager."""
    manager = AsyncMock()
    manager.get = AsyncMock(return_value=None)
    manager.set = AsyncMock(return_value=True)
    manager.delete = AsyncMock(return_value=True)
    return manager


@pytest.fixture
def mock_temporal_manager():
    """Mock Temporal workflow manager."""
    manager = AsyncMock()
    manager.connect = AsyncMock(return_value=True)
    manager.execute_workflow = AsyncMock(return_value={
        "success": True,
        "result": {"status": "completed"}
    })
    manager.close = AsyncMock()
    return manager


@pytest.fixture
def mock_kestra_manager():
    """Mock Kestra workflow manager."""
    manager = AsyncMock()
    manager.connect = AsyncMock(return_value=True)
    manager.execute_workflow = AsyncMock(return_value={
        "success": True,
        "result": {"status": "completed"}
    })
    manager.close = AsyncMock()
    return manager


@pytest.fixture
def service(mock_db_manager, mock_cache_manager, mock_temporal_manager, mock_kestra_manager):
    """Create service instance for testing."""
    return WorkflowOrchestrationService(
        db_manager=mock_db_manager,
        cache_manager=mock_cache_manager,
        temporal_manager=mock_temporal_manager,
        kestra_manager=mock_kestra_manager
    )


class TestWorkflowOrchestrationService:
    """Test cases for Workflow Orchestration Service."""
    
    @pytest.mark.asyncio
    async def test_create_workflow_success(self, service):
        """Test successful workflow creation."""
        result = await service.create_workflow(
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_description="Test workflow",
            workflow_config={"steps": ["step1", "step2"]},
            created_by=uuid4()
        )
        
        assert result.success is True
        assert "workflow_id" in result.data
        assert result.data["workflow_name"] == "test_workflow"
    
    @pytest.mark.asyncio
    async def test_create_workflow_validation_error(self, service):
        """Test workflow creation with validation error."""
        result = await service.create_workflow(
            workflow_name="",  # Empty name should cause validation error
            workflow_type="product_management"
        )
        
        assert result.success is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_execute_workflow_success(self, service):
        """Test successful workflow execution."""
        workflow_id = uuid4()
        
        # Mock workflow definition
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.dependency_manager.check_dependencies = AsyncMock(return_value=True)
        service.workflow_manager.create_execution = AsyncMock(return_value={"success": True})
        service.workflow_manager.update_execution = AsyncMock(return_value={"success": True})
        
        result = await service.execute_workflow(
            workflow_id=workflow_id,
            execution_data={"test": "data"}
        )
        
        assert "execution_id" in result
        assert result.workflow_id == workflow_id
        assert result.status in ["completed", "failed"]
    
    @pytest.mark.asyncio
    async def test_execute_workflow_not_found(self, service):
        """Test workflow execution with non-existent workflow."""
        service.workflow_manager.get_workflow = AsyncMock(return_value=None)
        
        result = await service.execute_workflow(
            workflow_id=uuid4(),
            execution_data={"test": "data"}
        )
        
        assert result.status == "failed"
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_execute_workflow_dependency_failure(self, service):
        """Test workflow execution with dependency failure."""
        workflow_id = uuid4()
        
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.dependency_manager.check_dependencies = AsyncMock(return_value=False)
        
        result = await service.execute_workflow(
            workflow_id=workflow_id,
            execution_data={"test": "data"}
        )
        
        assert result.status == "failed"
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_manage_workflow_dependencies_success(self, service):
        """Test successful dependency management."""
        workflow_id = uuid4()
        dependencies = [
            {
                "depends_on_workflow_id": str(uuid4()),
                "dependency_type": "sequential",
                "dependency_conditions": {}
            }
        ]
        
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.dependency_manager.create_dependency = AsyncMock(return_value={"success": True})
        
        result = await service.manage_workflow_dependencies(
            workflow_id=workflow_id,
            dependencies=dependencies
        )
        
        assert result.success is True
        assert "dependencies_created" in result.data
    
    @pytest.mark.asyncio
    async def test_manage_workflow_dependencies_workflow_not_found(self, service):
        """Test dependency management with non-existent workflow."""
        service.workflow_manager.get_workflow = AsyncMock(return_value=None)
        
        result = await service.manage_workflow_dependencies(
            workflow_id=uuid4(),
            dependencies=[]
        )
        
        assert result.success is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_monitor_workflow_execution_success(self, service):
        """Test successful workflow execution monitoring."""
        execution_id = "test_execution_123"
        workflow_id = uuid4()
        
        execution_data = {
            "id": uuid4(),
            "workflow_id": workflow_id,
            "execution_id": execution_id,
            "execution_status": "completed",
            "execution_started_at": datetime.now(timezone.utc),
            "execution_completed_at": datetime.now(timezone.utc),
            "execution_duration_seconds": 30,
            "created_by": uuid4(),
            "execution_data": {}
        }
        
        execution = WorkflowExecution(**execution_data)
        
        service.workflow_manager.get_execution_by_id = AsyncMock(return_value=execution)
        service.monitoring_service.get_execution_monitoring = AsyncMock(return_value={"status": "completed"})
        service.monitoring_service.get_execution_alerts = AsyncMock(return_value=[])
        service.monitoring_service.get_execution_recommendations = AsyncMock(return_value=["Good performance"])
        
        result = await service.monitor_workflow_execution(
            execution_id=execution_id,
            include_metrics=True
        )
        
        assert result.execution_id == execution_id
        assert result.workflow_id == workflow_id
        assert "monitoring_data" in result
        assert "alerts" in result
        assert "recommendations" in result
    
    @pytest.mark.asyncio
    async def test_monitor_workflow_execution_not_found(self, service):
        """Test monitoring with non-existent execution."""
        service.workflow_manager.get_execution_by_id = AsyncMock(return_value=None)
        
        result = await service.monitor_workflow_execution(
            execution_id="nonexistent",
            include_metrics=True
        )
        
        assert result.execution_id == "nonexistent"
        assert "error" in result.monitoring_data
    
    @pytest.mark.asyncio
    async def test_debug_workflow_issues_success(self, service):
        """Test successful workflow debugging."""
        workflow_id = uuid4()
        
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.monitoring_service.debug_workflow_issues = AsyncMock(return_value={
            "issues": [],
            "recommendations": ["No issues found"],
            "metrics": {}
        })
        
        result = await service.debug_workflow_issues(
            workflow_id=workflow_id
        )
        
        assert result.success is True
        assert "issues" in result.data
        assert "recommendations" in result.data
    
    @pytest.mark.asyncio
    async def test_debug_workflow_issues_not_found(self, service):
        """Test debugging with non-existent workflow."""
        service.workflow_manager.get_workflow = AsyncMock(return_value=None)
        
        result = await service.debug_workflow_issues(
            workflow_id=uuid4()
        )
        
        assert result.success is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_query_workflow_data_success(self, service):
        """Test successful workflow data querying."""
        service.workflow_manager.query_workflows = AsyncMock(return_value=[
            {"id": str(uuid4()), "name": "test_workflow"}
        ])
        
        result = await service.query_workflow_data(
            query_type="workflows",
            filters={"status": "active"},
            limit=50
        )
        
        assert result.success is True
        assert "data" in result
        assert len(result.data) == 1
    
    @pytest.mark.asyncio
    async def test_query_workflow_data_invalid_type(self, service):
        """Test querying with invalid query type."""
        result = await service.query_workflow_data(
            query_type="invalid_type",
            filters={}
        )
        
        assert result.success is False
        assert "data" in result
        assert len(result.data) == 0
    
    @pytest.mark.asyncio
    async def test_update_workflow_config_success(self, service):
        """Test successful workflow configuration update."""
        workflow_id = uuid4()
        config_updates = {"timeout_seconds": 300}
        
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.workflow_manager.update_workflow = AsyncMock(return_value={"success": True})
        
        result = await service.update_workflow_config(
            workflow_id=workflow_id,
            config_updates=config_updates
        )
        
        assert result.success is True
        assert "workflow_id" in result.data
    
    @pytest.mark.asyncio
    async def test_update_workflow_config_not_found(self, service):
        """Test configuration update with non-existent workflow."""
        service.workflow_manager.get_workflow = AsyncMock(return_value=None)
        
        result = await service.update_workflow_config(
            workflow_id=uuid4(),
            config_updates={"timeout_seconds": 300}
        )
        
        assert result.success is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_sync_workflow_metrics_success(self, service):
        """Test successful workflow metrics synchronization."""
        workflow_id = uuid4()
        execution_id = "test_execution_123"
        
        service.monitoring_service.sync_execution_metrics = AsyncMock(return_value=1)
        
        result = await service.sync_workflow_metrics(
            workflow_id=workflow_id,
            execution_id=execution_id
        )
        
        assert result.success is True
        assert result.synced_count == 1
    
    @pytest.mark.asyncio
    async def test_process_workflow_analytics_success(self, service):
        """Test successful workflow analytics processing."""
        service.monitoring_service.get_execution_performance_analytics = AsyncMock(return_value={
            "total_executions": 100,
            "success_rate": 0.95
        })
        service.monitoring_service.generate_analytics_summary = AsyncMock(return_value={
            "total_executions": 100,
            "success_rate": 0.95
        })
        
        result = await service.process_workflow_analytics(
            analytics_type="execution_performance",
            time_period="30d"
        )
        
        assert result.analytics_type == "execution_performance"
        assert "data" in result
        assert "summary" in result
    
    @pytest.mark.asyncio
    async def test_process_workflow_analytics_invalid_type(self, service):
        """Test analytics processing with invalid type."""
        result = await service.process_workflow_analytics(
            analytics_type="invalid_type",
            time_period="30d"
        )
        
        assert result.analytics_type == "invalid_type"
        assert "error" in result.data
    
    @pytest.mark.asyncio
    async def test_temporal_workflow_execution(self, service):
        """Test workflow execution with Temporal integration."""
        workflow_id = uuid4()
        
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
            temporal_workflow_id="temporal_workflow_123"
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.dependency_manager.check_dependencies = AsyncMock(return_value=True)
        service.workflow_manager.create_execution = AsyncMock(return_value={"success": True})
        service.workflow_manager.update_execution = AsyncMock(return_value={"success": True})
        
        result = await service.execute_workflow(
            workflow_id=workflow_id,
            execution_data={"test": "data"}
        )
        
        assert "execution_id" in result
        assert result.workflow_id == workflow_id
    
    @pytest.mark.asyncio
    async def test_kestra_workflow_execution(self, service):
        """Test workflow execution with Kestra integration."""
        workflow_id = uuid4()
        
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
            kestra_flow_id="kestra_flow_123"
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.dependency_manager.check_dependencies = AsyncMock(return_value=True)
        service.workflow_manager.create_execution = AsyncMock(return_value={"success": True})
        service.workflow_manager.update_execution = AsyncMock(return_value={"success": True})
        
        result = await service.execute_workflow(
            workflow_id=workflow_id,
            execution_data={"test": "data"}
        )
        
        assert "execution_id" in result
        assert result.workflow_id == workflow_id
    
    @pytest.mark.asyncio
    async def test_internal_workflow_execution(self, service):
        """Test workflow execution with internal workflow engine."""
        workflow_id = uuid4()
        
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.dependency_manager.check_dependencies = AsyncMock(return_value=True)
        service.workflow_manager.create_execution = AsyncMock(return_value={"success": True})
        service.workflow_manager.update_execution = AsyncMock(return_value={"success": True})
        
        result = await service.execute_workflow(
            workflow_id=workflow_id,
            execution_data={"test": "data"}
        )
        
        assert "execution_id" in result
        assert result.workflow_id == workflow_id
    
    @pytest.mark.asyncio
    async def test_error_handling_and_recovery(self, service):
        """Test error handling and recovery mechanisms."""
        # Test with service that raises exceptions
        service.workflow_manager.get_workflow = AsyncMock(side_effect=Exception("Database error"))
        
        result = await service.create_workflow(
            workflow_name="test_workflow",
            workflow_type="product_management"
        )
        
        # Should handle the error gracefully
        assert result.success is False
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_concurrent_operations(self, service):
        """Test concurrent workflow operations."""
        workflow_id = uuid4()
        
        # Mock successful operations
        workflow_def = WorkflowDefinition(
            id=workflow_id,
            workflow_name="test_workflow",
            workflow_type="product_management",
            workflow_status="active",
            is_active=True,
            created_by=uuid4(),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        
        service.workflow_manager.get_workflow = AsyncMock(return_value=workflow_def)
        service.workflow_manager.update_workflow = AsyncMock(return_value={"success": True})
        
        # Run multiple operations concurrently
        tasks = [
            service.update_workflow_config(
                workflow_id=workflow_id,
                config_updates={"timeout_seconds": 300}
            )
            for _ in range(5)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All operations should succeed
        for result in results:
            assert not isinstance(result, Exception)
            assert result.success is True
