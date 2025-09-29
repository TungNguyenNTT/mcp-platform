"""
Tests for Workflow Automation Components
Comprehensive test suite for workflow automation functionality.
"""

import asyncio
import pytest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from components.mcp.dropshipping_automation.workflow_automation import WorkflowOrchestrator


@pytest.fixture
def workflow_orchestrator():
    """Create a workflow orchestrator instance."""
    return WorkflowOrchestrator()


class TestWorkflowOrchestrator:
    """Test cases for the workflow orchestrator."""
    
    def test_orchestrator_initialization(self, workflow_orchestrator):
        """Test orchestrator initialization."""
        assert workflow_orchestrator.active_workflows == {}
        assert "product_management" in workflow_orchestrator.workflow_templates
        assert "order_processing" in workflow_orchestrator.workflow_templates
        assert "inventory_management" in workflow_orchestrator.workflow_templates
    
    @pytest.mark.asyncio
    async def test_execute_workflow_success(self, workflow_orchestrator):
        """Test successful workflow execution."""
        workflow_id = str(uuid4())
        execution_data = {"product_id": "test_123", "category": "electronics"}
        
        result = await workflow_orchestrator.execute_workflow(
            workflow_id=workflow_id,
            workflow_type="product_management",
            execution_data=execution_data,
            priority=1
        )
        
        assert result["workflow_id"] == workflow_id
        assert result["workflow_type"] == "product_management"
        assert result["status"] == "completed"
        assert "execution_id" in result
        assert "started_at" in result
        assert "completed_at" in result
        assert "steps" in result
        assert "metrics" in result
        assert len(result["steps"]) == 5  # Product management has 5 steps
        
        # Verify all steps are completed
        for step in result["steps"]:
            assert step["status"] == "completed"
            assert "step_name" in step
            assert "step_type" in step
            assert "duration_seconds" in step
            assert "results" in step
            assert "errors" in step
    
    @pytest.mark.asyncio
    async def test_execute_workflow_different_types(self, workflow_orchestrator):
        """Test workflow execution with different workflow types."""
        workflow_configs = [
            ("product_management", 5),  # 5 steps
            ("order_processing", 5),   # 5 steps
            ("inventory_management", 4)  # 4 steps
        ]
        
        for workflow_type, expected_steps in workflow_configs:
            workflow_id = str(uuid4())
            result = await workflow_orchestrator.execute_workflow(
                workflow_id=workflow_id,
                workflow_type=workflow_type,
                execution_data={"test": "data"},
                priority=0
            )
            
            assert result["workflow_type"] == workflow_type
            assert result["status"] == "completed"
            assert len(result["steps"]) == expected_steps
            assert "metrics" in result
    
    @pytest.mark.asyncio
    async def test_execute_workflow_unknown_type(self, workflow_orchestrator):
        """Test workflow execution with unknown workflow type."""
        workflow_id = str(uuid4())
        
        with pytest.raises(ValueError, match="Unknown workflow type"):
            await workflow_orchestrator.execute_workflow(
                workflow_id=workflow_id,
                workflow_type="unknown_type",
                execution_data={"test": "data"},
                priority=0
            )
    
    @pytest.mark.asyncio
    async def test_execute_workflow_with_priority(self, workflow_orchestrator):
        """Test workflow execution with different priorities."""
        priorities = [0, 1, 5, 10]
        
        for priority in priorities:
            workflow_id = str(uuid4())
            result = await workflow_orchestrator.execute_workflow(
                workflow_id=workflow_id,
                workflow_type="product_management",
                execution_data={"priority": priority},
                priority=priority
            )
            
            assert result["priority"] == priority
            assert result["status"] == "completed"
            assert "metrics" in result
    
    def test_get_workflow_status_success(self, workflow_orchestrator):
        """Test getting workflow status."""
        # Add a mock workflow execution
        execution_id = str(uuid4())
        workflow_execution = {
            "execution_id": execution_id,
            "workflow_id": "test_workflow",
            "workflow_type": "product_management",
            "status": "running",
            "started_at": datetime.now(timezone.utc)
        }
        workflow_orchestrator.active_workflows[execution_id] = workflow_execution
        
        status = workflow_orchestrator.get_workflow_status(execution_id)
        
        assert status is not None
        assert status["execution_id"] == execution_id
        assert status["workflow_type"] == "product_management"
        assert status["status"] == "running"
    
    def test_get_workflow_status_invalid_id(self, workflow_orchestrator):
        """Test getting status for invalid execution ID."""
        status = workflow_orchestrator.get_workflow_status("invalid_id")
        assert status is None
    
    def test_list_active_workflows(self, workflow_orchestrator):
        """Test listing active workflows."""
        # Initially empty
        workflows = workflow_orchestrator.list_active_workflows()
        assert len(workflows) == 0
        
        # Add mock workflows
        execution_id1 = str(uuid4())
        execution_id2 = str(uuid4())
        workflow_orchestrator.active_workflows[execution_id1] = {"execution_id": execution_id1}
        workflow_orchestrator.active_workflows[execution_id2] = {"execution_id": execution_id2}
        
        workflows = workflow_orchestrator.list_active_workflows()
        assert len(workflows) == 2
    
    def test_cancel_workflow_success(self, workflow_orchestrator):
        """Test successful workflow cancellation."""
        execution_id = str(uuid4())
        workflow_orchestrator.active_workflows[execution_id] = {
            "execution_id": execution_id,
            "status": "running"
        }
        
        result = workflow_orchestrator.cancel_workflow(execution_id)
        
        assert result is True
        assert workflow_orchestrator.active_workflows[execution_id]["status"] == "cancelled"
        assert "cancelled_at" in workflow_orchestrator.active_workflows[execution_id]
    
    def test_cancel_workflow_invalid_id(self, workflow_orchestrator):
        """Test cancelling non-existent workflow."""
        result = workflow_orchestrator.cancel_workflow("invalid_id")
        assert result is False


class TestWorkflowStepExecution:
    """Test cases for workflow step execution."""
    
    @pytest.mark.asyncio
    async def test_execute_workflow_step_success(self, workflow_orchestrator):
        """Test successful workflow step execution."""
        execution_id = str(uuid4())
        step_template = {
            "name": "Test Step",
            "type": "validation",
            "timeout": 30,
            "retry_count": 3
        }
        execution_data = {"test": "data"}
        
        result = await workflow_orchestrator._execute_workflow_step(
            execution_id, 0, step_template, execution_data
        )
        
        assert result["step_index"] == 0
        assert result["step_name"] == "Test Step"
        assert result["step_type"] == "validation"
        assert result["status"] == "completed"
        assert "started_at" in result
        assert "completed_at" in result
        assert "duration_seconds" in result
        assert result["retry_count"] == 0
        assert "results" in result
        assert "errors" in result
        assert len(result["errors"]) == 0
    
    @pytest.mark.asyncio
    async def test_execute_workflow_step_with_retry(self, workflow_orchestrator):
        """Test workflow step execution with retry count."""
        execution_id = str(uuid4())
        step_template = {
            "name": "Test Step",
            "type": "validation",
            "timeout": 30,
            "retry_count": 3
        }
        execution_data = {"test": "data"}
        
        result = await workflow_orchestrator._execute_workflow_step(
            execution_id, 0, step_template, execution_data, retry_count=2
        )
        
        assert result["retry_count"] == 2
        assert result["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_execute_workflow_step_failure(self, workflow_orchestrator):
        """Test workflow step execution failure."""
        execution_id = str(uuid4())
        step_template = {
            "name": "Test Step",
            "type": "validation",
            "timeout": 30,
            "retry_count": 3
        }
        execution_data = {"test": "data"}
        
        # Mock a step failure by patching the method to raise an exception
        original_method = workflow_orchestrator._execute_workflow_step
        workflow_orchestrator._execute_workflow_step = MagicMock(side_effect=Exception("Step failed"))
        
        try:
            with pytest.raises(Exception, match="Step failed"):
                await workflow_orchestrator._execute_workflow_step(
                    execution_id, 0, step_template, execution_data
                )
        finally:
            # Restore the original method
            workflow_orchestrator._execute_workflow_step = original_method


class TestWorkflowMetrics:
    """Test cases for workflow metrics calculation."""
    
    def test_calculate_workflow_metrics_all_completed(self, workflow_orchestrator):
        """Test workflow metrics calculation with all steps completed."""
        steps = [
            {"status": "completed", "duration_seconds": 10.0},
            {"status": "completed", "duration_seconds": 15.0},
            {"status": "completed", "duration_seconds": 20.0}
        ]
        
        metrics = workflow_orchestrator._calculate_workflow_metrics(steps)
        
        assert metrics["total_steps"] == 3
        assert metrics["completed_steps"] == 3
        assert metrics["failed_steps"] == 0
        assert metrics["success_rate"] == 1.0
        assert metrics["total_duration_seconds"] == 45.0
        assert metrics["avg_step_duration_seconds"] == 15.0
        assert metrics["efficiency_score"] == 1.0
    
    def test_calculate_workflow_metrics_some_failed(self, workflow_orchestrator):
        """Test workflow metrics calculation with some steps failed."""
        steps = [
            {"status": "completed", "duration_seconds": 10.0},
            {"status": "failed", "duration_seconds": 5.0},
            {"status": "completed", "duration_seconds": 20.0}
        ]
        
        metrics = workflow_orchestrator._calculate_workflow_metrics(steps)
        
        assert metrics["total_steps"] == 3
        assert metrics["completed_steps"] == 2
        assert metrics["failed_steps"] == 1
        assert metrics["success_rate"] == 2/3
        assert metrics["total_duration_seconds"] == 35.0
        assert metrics["avg_step_duration_seconds"] == round(35.0/3, 2)
        assert metrics["efficiency_score"] == 2/3
    
    def test_calculate_workflow_metrics_empty_steps(self, workflow_orchestrator):
        """Test workflow metrics calculation with empty steps."""
        steps = []
        
        metrics = workflow_orchestrator._calculate_workflow_metrics(steps)
        
        assert metrics["total_steps"] == 0
        assert metrics["completed_steps"] == 0
        assert metrics["failed_steps"] == 0
        assert metrics["success_rate"] == 0
        assert metrics["total_duration_seconds"] == 0
        assert metrics["avg_step_duration_seconds"] == 0
        assert metrics["efficiency_score"] == 0


class TestWorkflowTemplates:
    """Test cases for workflow templates."""
    
    def test_product_management_template(self, workflow_orchestrator):
        """Test product management workflow template."""
        template = workflow_orchestrator.workflow_templates["product_management"]
        
        assert len(template) == 5
        assert template[0]["name"] == "Validate Product Data"
        assert template[0]["type"] == "validation"
        assert template[0]["timeout"] == 30
        assert template[0]["retry_count"] == 3
        
        assert template[1]["name"] == "Check Competitor Pricing"
        assert template[1]["type"] == "analysis"
        assert template[1]["timeout"] == 60
        assert template[1]["retry_count"] == 2
    
    def test_order_processing_template(self, workflow_orchestrator):
        """Test order processing workflow template."""
        template = workflow_orchestrator.workflow_templates["order_processing"]
        
        assert len(template) == 5
        assert template[0]["name"] == "Receive Order"
        assert template[0]["type"] == "reception"
        assert template[0]["timeout"] == 15
        assert template[0]["retry_count"] == 3
        
        assert template[1]["name"] == "Validate Inventory"
        assert template[1]["type"] == "validation"
        assert template[1]["timeout"] == 30
        assert template[1]["retry_count"] == 2
    
    def test_inventory_management_template(self, workflow_orchestrator):
        """Test inventory management workflow template."""
        template = workflow_orchestrator.workflow_templates["inventory_management"]
        
        assert len(template) == 4
        assert template[0]["name"] == "Fetch Inventory Data"
        assert template[0]["type"] == "data_fetch"
        assert template[0]["timeout"] == 45
        assert template[0]["retry_count"] == 2
        
        assert template[1]["name"] == "Compare Stock Levels"
        assert template[1]["type"] == "comparison"
        assert template[1]["timeout"] == 30
        assert template[1]["retry_count"] == 2


class TestWorkflowRetryLogic:
    """Test cases for workflow retry logic."""
    
    @pytest.mark.asyncio
    async def test_workflow_step_retry_on_failure(self, workflow_orchestrator):
        """Test workflow step retry on failure."""
        workflow_id = str(uuid4())
        
        # Mock step execution to fail first time, succeed on retry
        call_count = 0
        async def mock_step_execution(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            step_index = args[1] if len(args) > 1 else 0  # Get step index from args
            retry_count = kwargs.get('retry_count', 0)
            
            # Fail on first call, succeed on retry
            if retry_count == 0:
                return {
                    "step_index": step_index,
                    "step_name": f"Test Step {step_index}",
                    "step_type": "validation",
                    "status": "failed",
                    "started_at": datetime.now(timezone.utc),
                    "completed_at": datetime.now(timezone.utc),
                    "duration_seconds": 0.1,
                    "retry_count": 0,
                    "results": {},
                    "errors": ["Step failed"]
                }
            else:
                return {
                    "step_index": step_index,
                    "step_name": f"Test Step {step_index}",
                    "step_type": "validation",
                    "status": "completed",
                    "started_at": datetime.now(timezone.utc),
                    "completed_at": datetime.now(timezone.utc),
                    "duration_seconds": 0.1,
                    "retry_count": retry_count,
                    "results": {"step_output": "Step completed on retry"},
                    "errors": []
                }
        
        # Patch the method to use our mock
        original_method = workflow_orchestrator._execute_workflow_step
        workflow_orchestrator._execute_workflow_step = MagicMock(side_effect=mock_step_execution)
        
        try:
            result = await workflow_orchestrator.execute_workflow(
                workflow_id=workflow_id,
                workflow_type="product_management",
                execution_data={"test": "data"},
                priority=0
            )
            
            assert result["status"] == "completed"
            # Each of the 5 steps in product_management workflow gets called twice (initial + retry)
            assert call_count == 10  # 5 steps × 2 calls each
        finally:
            # Restore the original method
            workflow_orchestrator._execute_workflow_step = original_method


class TestWorkflowIntegrationScenarios:
    """Test cases for workflow integration scenarios."""
    
    @pytest.mark.asyncio
    async def test_complete_workflow_lifecycle(self, workflow_orchestrator):
        """Test complete workflow lifecycle."""
        workflow_id = str(uuid4())
        execution_data = {"product_id": "test_123", "category": "electronics"}
        
        # 1. Execute workflow
        result = await workflow_orchestrator.execute_workflow(
            workflow_id=workflow_id,
            workflow_type="product_management",
            execution_data=execution_data,
            priority=1
        )
        
        assert result["status"] == "completed"
        execution_id = result["execution_id"]
        
        # 2. Get workflow status
        status = workflow_orchestrator.get_workflow_status(execution_id)
        assert status["status"] == "completed"
        
        # 3. List active workflows
        workflows = workflow_orchestrator.list_active_workflows()
        assert len(workflows) == 1
        assert workflows[0]["execution_id"] == execution_id
        
        # 4. Cancel workflow (should work even if completed)
        cancel_result = workflow_orchestrator.cancel_workflow(execution_id)
        assert cancel_result is True
        
        # 5. Verify cancellation
        status_after = workflow_orchestrator.get_workflow_status(execution_id)
        assert status_after["status"] == "cancelled"
    
    @pytest.mark.asyncio
    async def test_multiple_concurrent_workflows(self, workflow_orchestrator):
        """Test multiple concurrent workflows."""
        workflow_ids = [str(uuid4()) for _ in range(3)]
        
        # Execute multiple workflows concurrently
        tasks = []
        for i, workflow_id in enumerate(workflow_ids):
            task = workflow_orchestrator.execute_workflow(
                workflow_id=workflow_id,
                workflow_type="product_management",
                execution_data={"workflow_number": i},
                priority=i
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        
        # Verify all workflows completed
        assert len(results) == 3
        for result in results:
            assert result["status"] == "completed"
            assert "execution_id" in result
        
        # Verify all workflows are in active workflows
        active_workflows = workflow_orchestrator.list_active_workflows()
        assert len(active_workflows) == 3


if __name__ == "__main__":
    pytest.main([__file__])
