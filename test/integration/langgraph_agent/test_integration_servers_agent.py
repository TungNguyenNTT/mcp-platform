"""
Integration Servers LangGraph Agent Integration Tests

This module provides comprehensive integration tests for the Integration Servers
LangGraph agent, testing the interaction between the agent and MCP tools.
"""

import asyncio
import os
import pytest
from unittest.mock import Mock, patch

from components.mcp.integration_servers_langgraph.core import IntegrationServersAgent


class TestIntegrationServersAgent:
    """Test cases for the Integration Servers LangGraph agent."""
    
    @pytest.fixture
    def agent(self):
        """Create a test agent instance."""
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
            return IntegrationServersAgent(
                openai_api_key="test-key",
                mcp_servers={"integration_servers": "http://localhost:8000/mcp"}
            )
    
    def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent is not None
        assert agent.openai_api_key == "test-key"
        assert agent.mcp_servers == {"integration_servers": "http://localhost:8000/mcp"}
        assert agent.max_errors == 3
    
    def test_agent_initialization_without_api_key(self):
        """Test agent initialization without API key."""
        with patch.dict(os.environ, {}, clear=True):
            agent = IntegrationServersAgent()
            assert agent.openai_api_key is None
    
    def test_agent_initialization_with_custom_servers(self):
        """Test agent initialization with custom MCP servers."""
        custom_servers = {
            "integration_servers": "http://localhost:8000/mcp",
            "other_server": "http://localhost:8001/mcp"
        }
        agent = IntegrationServersAgent(mcp_servers=custom_servers)
        assert agent.mcp_servers == custom_servers
    
    @patch('components.mcp.integration_servers_langgraph.core.MultiServerMCPClient')
    def test_get_tools_success(self, mock_mcp_client, agent):
        """Test successful tool loading."""
        # Mock tools
        mock_tools = [Mock(), Mock(), Mock()]
        mock_mcp_client.return_value.get_tools.return_value = mock_tools
        
        tools = agent._get_tools()
        assert len(tools) == 3
        mock_mcp_client.assert_called_once_with(agent.mcp_servers)
    
    @patch('components.mcp.integration_servers_langgraph.core.MultiServerMCPClient')
    def test_get_tools_failure(self, mock_mcp_client, agent):
        """Test tool loading failure."""
        # Mock MCP client to raise exception
        mock_mcp_client.return_value.get_tools.side_effect = Exception("Connection failed")
        
        tools = agent._get_tools()
        assert tools == []
    
    def test_create_system_message(self, agent):
        """Test system message creation."""
        context = {
            "current_platform": "shopify",
            "integration_type": "ecommerce"
        }
        state = {
            "integration_context": context,
            "messages": [],
            "current_task": None,
            "error_count": 0
        }
        
        message = agent._create_system_message(state)
        assert message is not None
        assert "Integration Servers AI agent" in message.content
        assert "shopify" in message.content
        assert "ecommerce" in message.content
    
    def test_create_system_message_empty_context(self, agent):
        """Test system message creation with empty context."""
        state = {
            "integration_context": {},
            "messages": [],
            "current_task": None,
            "error_count": 0
        }
        
        message = agent._create_system_message(state)
        assert message is not None
        assert "No specific context available" in message.content
    
    def test_extract_task(self, agent):
        """Test task extraction from content."""
        # Test integration task
        content = "I need to integrate Shopify with our system"
        task = agent._extract_task(content)
        assert task == "integration"
        
        # Test synchronization task
        content = "Let's sync the data across platforms"
        task = agent._extract_task(content)
        assert task == "synchronization"
        
        # Test webhook task
        content = "Configure webhooks for order updates"
        task = agent._extract_task(content)
        assert task == "webhook_management"
        
        # Test monitoring task
        content = "Monitor the integration performance"
        task = agent._extract_task(content)
        assert task == "monitoring"
        
        # Test unknown task
        content = "Hello, how are you?"
        task = agent._extract_task(content)
        assert task is None
    
    def test_should_continue_with_tool_calls(self, agent):
        """Test should_continue with tool calls."""
        # Mock message with tool calls
        mock_message = Mock()
        mock_message.tool_calls = [Mock()]
        
        state = {
            "messages": [mock_message],
            "current_task": None,
            "integration_context": {},
            "error_count": 0
        }
        
        result = agent._should_continue(state)
        assert result == "continue"
    
    def test_should_continue_with_end_signal(self, agent):
        """Test should_continue with end signal."""
        # Mock message with end signal
        mock_message = Mock()
        mock_message.content = "Thank you for your help!"
        mock_message.tool_calls = None
        
        state = {
            "messages": [mock_message],
            "current_task": None,
            "integration_context": {},
            "error_count": 0
        }
        
        result = agent._should_continue(state)
        assert result == "end"
    
    def test_should_continue_with_max_errors(self, agent):
        """Test should_continue with max errors reached."""
        # Mock message
        mock_message = Mock()
        mock_message.content = "Continue processing"
        mock_message.tool_calls = None
        
        state = {
            "messages": [mock_message],
            "current_task": None,
            "integration_context": {},
            "error_count": 3  # Max errors reached
        }
        
        result = agent._should_continue(state)
        assert result == "end"
    
    def test_should_continue_default(self, agent):
        """Test should_continue default behavior."""
        # Mock message
        mock_message = Mock()
        mock_message.content = "Continue processing"
        mock_message.tool_calls = None
        
        state = {
            "messages": [mock_message],
            "current_task": None,
            "integration_context": {},
            "error_count": 0
        }
        
        result = agent._should_continue(state)
        assert result == "continue"
    
    @patch('components.mcp.integration_servers_langgraph.core.ChatOpenAI')
    def test_call_agent(self, mock_llm, agent):
        """Test agent call."""
        # Mock LLM response
        mock_response = Mock()
        mock_response.content = "I'll help you integrate Shopify with your system."
        mock_llm.return_value.invoke.return_value = mock_response
        
        state = {
            "messages": [Mock()],
            "current_task": None,
            "integration_context": {},
            "error_count": 0
        }
        
        result = agent._call_agent(state)
        assert "messages" in result
        assert "current_task" in result
        assert "integration_context" in result
        assert "error_count" in result
    
    @pytest.mark.asyncio
    async def test_arun_success(self, agent):
        """Test async run success."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock graph response
            mock_response = Mock()
            mock_response.content = "Integration setup completed successfully."
            mock_graph.ainvoke.return_value = {
                "messages": [mock_response],
                "current_task": "integration",
                "integration_context": {},
                "error_count": 0
            }
            
            result = await agent.arun("Integrate Shopify with our system")
            assert "Integration setup completed successfully" in result
    
    @pytest.mark.asyncio
    async def test_arun_with_context(self, agent):
        """Test async run with context."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock graph response
            mock_response = Mock()
            mock_response.content = "Integration configured for your existing setup."
            mock_graph.ainvoke.return_value = {
                "messages": [mock_response],
                "current_task": "integration",
                "integration_context": {"platform": "shopify"},
                "error_count": 0
            }
            
            context = {"platform": "shopify", "store_url": "https://example.myshopify.com"}
            result = await agent.arun("Set up integration", context)
            assert "Integration configured" in result
    
    @pytest.mark.asyncio
    async def test_arun_error_handling(self, agent):
        """Test async run error handling."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock graph to raise exception
            mock_graph.ainvoke.side_effect = Exception("Graph execution failed")
            
            result = await agent.arun("Integrate Shopify")
            assert "I encountered an error" in result
            assert "Graph execution failed" in result
    
    def test_run_sync(self, agent):
        """Test synchronous run."""
        with patch.object(agent, 'arun') as mock_arun:
            mock_arun.return_value = "Integration completed"
            
            result = agent.run("Integrate Shopify")
            assert result == "Integration completed"
            mock_arun.assert_called_once_with("Integrate Shopify", None)
    
    def test_run_sync_with_context(self, agent):
        """Test synchronous run with context."""
        with patch.object(agent, 'arun') as mock_arun:
            mock_arun.return_value = "Integration completed with context"
            
            context = {"platform": "shopify"}
            result = agent.run("Integrate Shopify", context)
            assert result == "Integration completed with context"
            mock_arun.assert_called_once_with("Integrate Shopify", context)


class TestIntegrationServersAgentScenarios:
    """Test scenarios for the Integration Servers agent."""
    
    @pytest.fixture
    def agent(self):
        """Create a test agent instance."""
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
            return IntegrationServersAgent(
                openai_api_key="test-key",
                mcp_servers={"integration_servers": "http://localhost:8000/mcp"}
            )
    
    @pytest.mark.asyncio
    async def test_ecommerce_integration_scenario(self, agent):
        """Test e-commerce integration scenario."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock successful integration response
            mock_response = Mock()
            mock_response.content = "Shopify integration completed successfully. Webhooks configured for order updates, inventory changes, and customer data synchronization."
            mock_graph.ainvoke.return_value = {
                "messages": [mock_response],
                "current_task": "integration",
                "integration_context": {"platform": "shopify"},
                "error_count": 0
            }
            
            message = "Integrate Shopify with our system and configure webhooks for order updates, inventory changes, and customer data synchronization."
            result = await agent.arun(message)
            
            assert "Shopify integration completed" in result
            assert "Webhooks configured" in result
            assert "order updates" in result
            assert "inventory changes" in result
            assert "customer data synchronization" in result
    
    @pytest.mark.asyncio
    async def test_payment_integration_scenario(self, agent):
        """Test payment integration scenario."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock successful payment integration response
            mock_response = Mock()
            mock_response.content = "Stripe payment processing integrated successfully. Webhooks configured for payment events, refunds, and subscription management. API keys secured and tested."
            mock_graph.ainvoke.return_value = {
                "messages": [mock_response],
                "current_task": "integration",
                "integration_context": {"platform": "stripe"},
                "error_count": 0
            }
            
            message = "Set up Stripe payment processing with webhook handling for payment events, refunds, and subscription management."
            result = await agent.arun(message)
            
            assert "Stripe payment processing integrated" in result
            assert "Webhooks configured" in result
            assert "payment events" in result
            assert "refunds" in result
            assert "subscription management" in result
            assert "API keys secured" in result
    
    @pytest.mark.asyncio
    async def test_shipping_integration_scenario(self, agent):
        """Test shipping integration scenario."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock successful shipping integration response
            mock_response = Mock()
            mock_response.content = "FedEx shipping integration configured successfully. Real-time rate calculation, label generation, and tracking capabilities enabled. Webhooks set up for shipment updates and delivery notifications."
            mock_graph.ainvoke.return_value = {
                "messages": [mock_response],
                "current_task": "integration",
                "integration_context": {"platform": "fedex"},
                "error_count": 0
            }
            
            message = "Configure FedEx shipping integration with real-time tracking, rate calculation, and label generation capabilities."
            result = await agent.arun(message)
            
            assert "FedEx shipping integration configured" in result
            assert "Real-time rate calculation" in result
            assert "label generation" in result
            assert "tracking capabilities" in result
            assert "Webhooks set up" in result
            assert "shipment updates" in result
            assert "delivery notifications" in result
    
    @pytest.mark.asyncio
    async def test_data_synchronization_scenario(self, agent):
        """Test data synchronization scenario."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock successful data sync response
            mock_response = Mock()
            mock_response.content = "Data synchronization configured successfully. Product data from WooCommerce will sync to central database daily. Automated conflict resolution and data validation enabled."
            mock_graph.ainvoke.return_value = {
                "messages": [mock_response],
                "current_task": "synchronization",
                "integration_context": {"platform": "woocommerce"},
                "error_count": 0
            }
            
            message = "Sync product data from WooCommerce to our central database and set up automated daily synchronization."
            result = await agent.arun(message)
            
            assert "Data synchronization configured" in result
            assert "Product data from WooCommerce" in result
            assert "sync to central database" in result
            assert "daily" in result
            assert "Automated conflict resolution" in result
            assert "data validation" in result
    
    @pytest.mark.asyncio
    async def test_webhook_management_scenario(self, agent):
        """Test webhook management scenario."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock successful webhook management response
            mock_response = Mock()
            mock_response.content = "Webhooks created successfully for order status updates, inventory changes, and customer registration events across all integrated platforms. Event processing and error handling configured."
            mock_graph.ainvoke.return_value = {
                "messages": [mock_response],
                "current_task": "webhook_management",
                "integration_context": {"webhooks": ["order_status", "inventory", "customer_registration"]},
                "error_count": 0
            }
            
            message = "Create webhooks for order status updates, inventory changes, and customer registration events across all integrated platforms."
            result = await agent.arun(message)
            
            assert "Webhooks created successfully" in result
            assert "order status updates" in result
            assert "inventory changes" in result
            assert "customer registration events" in result
            assert "all integrated platforms" in result
            assert "Event processing" in result
            assert "error handling" in result
    
    @pytest.mark.asyncio
    async def test_system_health_check_scenario(self, agent):
        """Test system health check scenario."""
        with patch.object(agent, 'graph') as mock_graph:
            # Mock successful health check response
            mock_response = Mock()
            mock_response.content = "System health check completed. All integrations are operational. Performance metrics show optimal response times. Recommendations: Consider enabling additional caching for improved performance."
            mock_graph.ainvoke.return_value = {
                "messages": [mock_response],
                "current_task": "monitoring",
                "integration_context": {"health_status": "operational"},
                "error_count": 0
            }
            
            message = "Check the current system health status and provide performance recommendations for the Integration Servers."
            result = await agent.arun(message)
            
            assert "System health check completed" in result
            assert "All integrations are operational" in result
            assert "Performance metrics" in result
            assert "optimal response times" in result
            assert "Recommendations" in result
            assert "additional caching" in result


if __name__ == "__main__":
    pytest.main([__file__])
