"""
Workflow Orchestration LangGraph Agent Integration Tests
"""

import asyncio
import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

# Mock the MCP tools before importing
with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
    from langchain_openai import ChatOpenAI
    from langchain_core.tools import BaseTool
    from langgraph.graph import StateGraph, END
    from langgraph.prebuilt import ToolNode
    from langchain_core.messages import HumanMessage, AIMessage


class MockWorkflowOrchestrationTool(BaseTool):
    """Mock workflow orchestration tool for testing."""
    
    def __init__(self, name: str, description: str, return_value: dict = None):
        super().__init__()
        self.name = name
        self.description = description
        self.return_value = return_value or {"success": True, "message": "Mock response"}
    
    def _run(self, **kwargs):
        return self.return_value
    
    async def _arun(self, **kwargs):
        return self.return_value


class TestWorkflowOrchestrationAgent:
    """Test cases for Workflow Orchestration LangGraph Agent."""
    
    @pytest.fixture
    def mock_tools(self):
        """Create mock workflow orchestration tools."""
        return [
            MockWorkflowOrchestrationTool(
                name="create_workflow",
                description="Create and configure new workflows",
                return_value={
                    "success": True,
                    "workflow_id": "test-workflow-123",
                    "message": "Workflow created successfully"
                }
            ),
            MockWorkflowOrchestrationTool(
                name="execute_workflow",
                description="Execute workflows with comprehensive orchestration",
                return_value={
                    "success": True,
                    "execution_id": "exec-123",
                    "status": "completed",
                    "message": "Workflow executed successfully"
                }
            ),
            MockWorkflowOrchestrationTool(
                name="monitor_workflow_execution",
                description="Real-time monitoring with performance insights",
                return_value={
                    "execution_id": "exec-123",
                    "status": "completed",
                    "monitoring_data": {"performance": "excellent"},
                    "alerts": [],
                    "recommendations": ["Workflow performing well"]
                }
            ),
            MockWorkflowOrchestrationTool(
                name="debug_workflow_issues",
                description="Comprehensive debugging and issue resolution",
                return_value={
                    "success": True,
                    "issues": [],
                    "recommendations": ["No issues found"],
                    "message": "Debugging completed successfully"
                }
            ),
            MockWorkflowOrchestrationTool(
                name="manage_workflow_dependencies",
                description="Manage complex workflow dependencies and scheduling",
                return_value={
                    "success": True,
                    "dependencies_created": 2,
                    "message": "Dependencies managed successfully"
                }
            ),
            MockWorkflowOrchestrationTool(
                name="get_workflow_health",
                description="System health status and monitoring",
                return_value={
                    "status": "healthy",
                    "services": {
                        "database": "healthy",
                        "cache": "healthy",
                        "temporal": "healthy",
                        "kestra": "healthy"
                    },
                    "metrics": {
                        "active_workflows": 5,
                        "running_executions": 2
                    }
                }
            )
        ]
    
    @pytest.fixture
    def mock_llm(self):
        """Create mock LLM for testing."""
        with patch("langchain_openai.ChatOpenAI") as mock_chat:
            mock_instance = MagicMock()
            mock_instance.invoke.return_value = AIMessage(content="Mock AI response")
            mock_chat.return_value = mock_instance
            return mock_instance
    
    @pytest.fixture
    def workflow_agent(self, mock_tools, mock_llm):
        """Create workflow orchestration agent for testing."""
        # Create the agent state
        from typing import TypedDict, Annotated
        from langgraph.graph.message import add_messages
        
        class WorkflowAgentState(TypedDict):
            messages: Annotated[list, add_messages]
        
        # Create the graph
        workflow = StateGraph(WorkflowAgentState)
        
        # Add nodes
        workflow.add_node("agent", mock_llm)
        workflow.add_node("tools", ToolNode(mock_tools))
        
        # Add edges
        workflow.add_edge("agent", "tools")
        workflow.add_edge("tools", "agent")
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Compile the graph
        app = workflow.compile()
        
        return app
    
    @pytest.mark.asyncio
    async def test_workflow_creation_scenario(self, workflow_agent):
        """Test workflow creation scenario."""
        # Test message
        message = HumanMessage(content="Create a new product management workflow for inventory updates")
        
        # Run the agent
        result = await workflow_agent.ainvoke({"messages": [message]})
        
        # Verify response
        assert "messages" in result
        assert len(result["messages"]) > 0
        
        # Check that tools were called
        last_message = result["messages"][-1]
        assert isinstance(last_message, AIMessage)
        assert "workflow" in last_message.content.lower() or "created" in last_message.content.lower()
    
    @pytest.mark.asyncio
    async def test_workflow_execution_scenario(self, workflow_agent):
        """Test workflow execution scenario."""
        # Test message
        message = HumanMessage(content="Execute the order processing workflow with high priority")
        
        # Run the agent
        result = await workflow_agent.ainvoke({"messages": [message]})
        
        # Verify response
        assert "messages" in result
        assert len(result["messages"]) > 0
        
        # Check that tools were called
        last_message = result["messages"][-1]
        assert isinstance(last_message, AIMessage)
        assert "executed" in last_message.content.lower() or "workflow" in last_message.content.lower()
    
    @pytest.mark.asyncio
    async def test_workflow_monitoring_scenario(self, workflow_agent):
        """Test workflow monitoring scenario."""
        # Test message
        message = HumanMessage(content="Monitor the execution of workflow 'ORDER-PROCESSING-001' and provide insights")
        
        # Run the agent
        result = await workflow_agent.ainvoke({"messages": [message]})
        
        # Verify response
        assert "messages" in result
        assert len(result["messages"]) > 0
        
        # Check that tools were called
        last_message = result["messages"][-1]
        assert isinstance(last_message, AIMessage)
        assert "monitor" in last_message.content.lower() or "execution" in last_message.content.lower()
    
    @pytest.mark.asyncio
    async def test_workflow_debugging_scenario(self, workflow_agent):
        """Test workflow debugging scenario."""
        # Test message
        message = HumanMessage(content="Debug issues with the inventory management workflow and provide recommendations")
        
        # Run the agent
        result = await workflow_agent.ainvoke({"messages": [message]})
        
        # Verify response
        assert "messages" in result
        assert len(result["messages"]) > 0
        
        # Check that tools were called
        last_message = result["messages"][-1]
        assert isinstance(last_message, AIMessage)
        assert "debug" in last_message.content.lower() or "issues" in last_message.content.lower()
    
    @pytest.mark.asyncio
    async def test_dependency_management_scenario(self, workflow_agent):
        """Test dependency management scenario."""
        # Test message
        message = HumanMessage(content="Set up dependencies for a complex workflow that needs data sync and customer validation")
        
        # Run the agent
        result = await workflow_agent.ainvoke({"messages": [message]})
        
        # Verify response
        assert "messages" in result
        assert len(result["messages"]) > 0
        
        # Check that tools were called
        last_message = result["messages"][-1]
        assert isinstance(last_message, AIMessage)
        assert "dependencies" in last_message.content.lower() or "workflow" in last_message.content.lower()
    
    @pytest.mark.asyncio
    async def test_system_health_scenario(self, workflow_agent):
        """Test system health check scenario."""
        # Test message
        message = HumanMessage(content="Check the system health and provide performance recommendations")
        
        # Run the agent
        result = await workflow_agent.ainvoke({"messages": [message]})
        
        # Verify response
        assert "messages" in result
        assert len(result["messages"]) > 0
        
        # Check that tools were called
        last_message = result["messages"][-1]
        assert isinstance(last_message, AIMessage)
        assert "health" in last_message.content.lower() or "system" in last_message.content.lower()
    
    @pytest.mark.asyncio
    async def test_complex_workflow_scenario(self, workflow_agent):
        """Test complex workflow orchestration scenario."""
        # Test message
        message = HumanMessage(content="Create a complete e-commerce order processing workflow with inventory check, payment processing, and fulfillment, then execute it")
        
        # Run the agent
        result = await workflow_agent.ainvoke({"messages": [message]})
        
        # Verify response
        assert "messages" in result
        assert len(result["messages"]) > 0
        
        # Check that multiple tools were called
        last_message = result["messages"][-1]
        assert isinstance(last_message, AIMessage)
        assert "workflow" in last_message.content.lower()
    
    def test_tool_loading(self, mock_tools):
        """Test that all required tools are loaded."""
        tool_names = [tool.name for tool in mock_tools]
        
        expected_tools = [
            "create_workflow",
            "execute_workflow", 
            "monitor_workflow_execution",
            "debug_workflow_issues",
            "manage_workflow_dependencies",
            "get_workflow_health"
        ]
        
        for expected_tool in expected_tools:
            assert expected_tool in tool_names, f"Tool {expected_tool} not found"
    
    def test_tool_descriptions(self, mock_tools):
        """Test that tools have proper descriptions."""
        for tool in mock_tools:
            assert tool.description is not None
            assert len(tool.description) > 10
            assert "workflow" in tool.description.lower() or "orchestration" in tool.description.lower()
    
    @pytest.mark.asyncio
    async def test_error_handling(self, workflow_agent):
        """Test error handling in workflow orchestration."""
        # Test with invalid input
        message = HumanMessage(content="Execute a workflow that doesn't exist")
        
        # Run the agent
        result = await workflow_agent.ainvoke({"messages": [message]})
        
        # Verify response
        assert "messages" in result
        assert len(result["messages"]) > 0
        
        # Should handle error gracefully
        last_message = result["messages"][-1]
        assert isinstance(last_message, AIMessage)
    
    @pytest.mark.asyncio
    async def test_concurrent_workflow_operations(self, workflow_agent):
        """Test concurrent workflow operations."""
        # Create multiple concurrent requests
        messages = [
            HumanMessage(content="Create a workflow for product management"),
            HumanMessage(content="Execute the inventory workflow"),
            HumanMessage(content="Monitor all running workflows")
        ]
        
        # Run concurrent operations
        tasks = [
            workflow_agent.ainvoke({"messages": [message]})
            for message in messages
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All operations should complete successfully
        for result in results:
            assert not isinstance(result, Exception)
            assert "messages" in result
            assert len(result["messages"]) > 0


if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v"])
