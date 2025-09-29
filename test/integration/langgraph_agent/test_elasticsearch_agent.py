"""
Integration tests for Elasticsearch LangGraph Agent

Tests the integration between Elasticsearch MCP Server and LangGraph agent.
"""

import asyncio
import pytest
import httpx
from unittest.mock import AsyncMock, patch
from datetime import datetime

from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters import MultiServerMCPClient

from components.mcp.elasticsearch_langgraph.core import ElasticsearchAgent


class TestElasticsearchLangGraphAgent:
    """Test cases for Elasticsearch LangGraph Agent integration."""
    
    @pytest.fixture
    def mock_mcp_client(self):
        """Mock MCP client for testing."""
        client = AsyncMock(spec=MultiServerMCPClient)
        
        # Mock tool responses
        client.call_tool.return_value = {
            "content": [{"type": "text", "text": "Mock response"}],
            "isError": False
        }
        
        return client
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM for testing."""
        llm = AsyncMock(spec=ChatOpenAI)
        llm.ainvoke.return_value = AIMessage(
            content="I'll help you search for products in Elasticsearch.",
            tool_calls=[]
        )
        return llm
    
    @pytest.fixture
    def agent(self, mock_mcp_client, mock_llm):
        """Create agent instance with mocked dependencies."""
        return ElasticsearchAgent(
            mcp_client=mock_mcp_client,
            llm=mock_llm
        )
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent is not None
        assert agent.mcp_client is not None
        assert agent.llm is not None
    
    @pytest.mark.asyncio
    async def test_product_search_scenario(self, agent):
        """Test product search scenario."""
        # Mock the search_products tool response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text", 
                "text": "Found 5 wireless earbuds matching your criteria: Sony WF-1000XM4, Bose QuietComfort Earbuds, etc."
            }],
            "isError": False
        }
        
        # Test the agent response
        response = await agent.ainvoke([
            HumanMessage(content="Search for wireless earbuds with price range $50-$200 and rating above 4.0")
        ])
        
        assert response is not None
        assert "wireless earbuds" in response.content.lower()
        agent.mcp_client.call_tool.assert_called()
    
    @pytest.mark.asyncio
    async def test_customer_analytics_scenario(self, agent):
        """Test customer analytics scenario."""
        # Mock the analyze_sales_data tool response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text",
                "text": "Customer analytics for last 30 days: 1,250 total customers, 45% repeat customers, top category: Electronics"
            }],
            "isError": False
        }
        
        response = await agent.ainvoke([
            HumanMessage(content="Analyze customer behavior for the last 30 days")
        ])
        
        assert response is not None
        assert "customer" in response.content.lower()
        agent.mcp_client.call_tool.assert_called()
    
    @pytest.mark.asyncio
    async def test_order_analysis_scenario(self, agent):
        """Test order analysis scenario."""
        # Mock the search_orders tool response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text",
                "text": "Found 150 high-value orders (>$500) in Q4: Electronics (60%), Home & Garden (25%), Fashion (15%)"
            }],
            "isError": False
        }
        
        response = await agent.ainvoke([
            HumanMessage(content="Find high-value orders from last quarter and analyze trends")
        ])
        
        assert response is not None
        assert "order" in response.content.lower()
        agent.mcp_client.call_tool.assert_called()
    
    @pytest.mark.asyncio
    async def test_inventory_monitoring_scenario(self, agent):
        """Test inventory monitoring scenario."""
        # Mock the monitor_system_health tool response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text",
                "text": "Inventory Alert: 8 products below 10 units stock, 12 products haven't sold in 60+ days"
            }],
            "isError": False
        }
        
        response = await agent.ainvoke([
            HumanMessage(content="Monitor inventory levels and alert about low stock")
        ])
        
        assert response is not None
        assert "inventory" in response.content.lower() or "stock" in response.content.lower()
        agent.mcp_client.call_tool.assert_called()
    
    @pytest.mark.asyncio
    async def test_performance_optimization_scenario(self, agent):
        """Test performance optimization scenario."""
        # Mock the get_elasticsearch_performance_metrics tool response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text",
                "text": "Performance Analysis: Avg response time 45ms, 95th percentile 120ms. Recommendations: Add more replicas, optimize queries"
            }],
            "isError": False
        }
        
        response = await agent.ainvoke([
            HumanMessage(content="Analyze Elasticsearch performance and provide optimization recommendations")
        ])
        
        assert response is not None
        assert "performance" in response.content.lower()
        agent.mcp_client.call_tool.assert_called()
    
    @pytest.mark.asyncio
    async def test_data_synchronization_scenario(self, agent):
        """Test data synchronization scenario."""
        # Mock the sync_elasticsearch_metrics tool response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text",
                "text": "Data sync completed: 5,000 products synchronized, 0 errors, sync time: 2.5 minutes"
            }],
            "isError": False
        }
        
        response = await agent.ainvoke([
            HumanMessage(content="Sync all product data to Elasticsearch")
        ])
        
        assert response is not None
        assert "sync" in response.content.lower()
        agent.mcp_client.call_tool.assert_called()
    
    @pytest.mark.asyncio
    async def test_search_analytics_scenario(self, agent):
        """Test search analytics scenario."""
        # Mock the process_elasticsearch_analytics tool response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text",
                "text": "Search Analytics Report: Top queries: 'laptop', 'phone', 'headphones'. Click-through rate: 68%, Failed queries: 2.3%"
            }],
            "isError": False
        }
        
        response = await agent.ainvoke([
            HumanMessage(content="Generate search performance report with popular queries and click-through rates")
        ])
        
        assert response is not None
        assert "search" in response.content.lower() or "analytics" in response.content.lower()
        agent.mcp_client.call_tool.assert_called()
    
    @pytest.mark.asyncio
    async def test_system_health_check_scenario(self, agent):
        """Test system health check scenario."""
        # Mock the get_elasticsearch_health_status tool response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text",
                "text": "System Health: Elasticsearch cluster GREEN, 3 nodes active, 15 indices healthy, avg response time 35ms"
            }],
            "isError": False
        }
        
        response = await agent.ainvoke([
            HumanMessage(content="Check the health status of Elasticsearch integration")
        ])
        
        assert response is not None
        assert "health" in response.content.lower()
        agent.mcp_client.call_tool.assert_called()
    
    @pytest.mark.asyncio
    async def test_error_handling(self, agent):
        """Test error handling in agent responses."""
        # Mock tool error response
        agent.mcp_client.call_tool.return_value = {
            "content": [{
                "type": "text",
                "text": "Error: Elasticsearch cluster is not accessible"
            }],
            "isError": True
        }
        
        response = await agent.ainvoke([
            HumanMessage(content="Search for products")
        ])
        
        assert response is not None
        # Agent should handle errors gracefully
        assert "error" in response.content.lower() or "unable" in response.content.lower()
    
    @pytest.mark.asyncio
    async def test_multiple_tool_usage(self, agent):
        """Test agent using multiple tools in sequence."""
        # Mock different tool responses
        tool_responses = [
            {
                "content": [{"type": "text", "text": "Found 10 products matching criteria"}],
                "isError": False
            },
            {
                "content": [{"type": "text", "text": "Performance metrics: 45ms avg response time"}],
                "isError": False
            }
        ]
        
        agent.mcp_client.call_tool.side_effect = tool_responses
        
        response = await agent.ainvoke([
            HumanMessage(content="Search for products and then check system performance")
        ])
        
        assert response is not None
        # Should have called multiple tools
        assert agent.mcp_client.call_tool.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_agent_with_real_mcp_server(self):
        """Test agent with real MCP server (requires server to be running)."""
        try:
            # Test if MCP server is running
            async with httpx.AsyncClient() as client:
                response = await client.get("http://localhost:8000/health", timeout=5.0)
                if response.status_code == 200:
                    # Server is running, test agent
                    agent = ElasticsearchAgent()
                    response = await agent.ainvoke([
                        HumanMessage(content="Get system status")
                    ])
                    assert response is not None
                else:
                    pytest.skip("MCP server not running")
        except httpx.ConnectError:
            pytest.skip("MCP server not accessible")


if __name__ == "__main__":
    pytest.main([__file__])
