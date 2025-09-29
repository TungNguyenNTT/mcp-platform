"""
Integration tests for Operational Support LangGraph Agent
Tests the LangGraph agent integration with MCP tools.
"""

import asyncio
import os
import pytest
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from components.mcp.operational_support_langgraph.agent import OperationalSupportLangGraphAgent


class TestOperationalSupportLangGraphAgent:
    """Test cases for Operational Support LangGraph Agent integration."""
    
    @pytest.fixture
    def agent(self):
        """Create a test agent instance."""
        return OperationalSupportLangGraphAgent()
    
    @pytest.fixture
    def mcp_agent(self):
        """Create an agent with MCP servers."""
        mcp_servers = [
            {
                "name": "operational_support",
                "url": "http://localhost:8000/mcp"
            }
        ]
        return OperationalSupportLangGraphAgent(mcp_servers=mcp_servers)
    
    def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent is not None
        assert agent.tools is not None
        assert len(agent.tools) > 0
        assert agent.agent is not None
        assert agent.llm is not None
    
    def test_tools_loaded(self, agent):
        """Test that tools are loaded correctly."""
        tool_names = agent.get_tool_names()
        expected_tools = [
            "get_inventory_status",
            "optimize_logistics", 
            "manage_suppliers",
            "process_orders",
            "monitor_quality",
            "get_metrics_summary",
            "get_health_status",
            "get_system_status"
        ]
        
        for tool_name in expected_tools:
            assert tool_name in tool_names, f"Tool {tool_name} not found in loaded tools"
    
    @pytest.mark.asyncio
    async def test_inventory_management_query(self, agent):
        """Test inventory management query."""
        query = "Get a comprehensive inventory status for all products and identify any low stock alerts that need immediate attention."
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        assert "inventory" in response.lower() or "stock" in response.lower()
    
    @pytest.mark.asyncio
    async def test_logistics_optimization_query(self, agent):
        """Test logistics optimization query."""
        query = "Optimize shipping routes for a 5kg package from US to Germany with express priority and provide cost analysis."
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        assert "logistics" in response.lower() or "shipping" in response.lower()
    
    @pytest.mark.asyncio
    async def test_supplier_management_query(self, agent):
        """Test supplier management query."""
        query = "Analyze supplier performance metrics and identify top performers and underperformers with recommendations for improvement."
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        assert "supplier" in response.lower() or "performance" in response.lower()
    
    @pytest.mark.asyncio
    async def test_order_fulfillment_query(self, agent):
        """Test order fulfillment query."""
        query = "Process pending orders and provide fulfillment recommendations with estimated delivery times and customer satisfaction predictions."
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        assert "order" in response.lower() or "fulfillment" in response.lower()
    
    @pytest.mark.asyncio
    async def test_quality_control_query(self, agent):
        """Test quality control query."""
        query = "Monitor product quality across all batches and identify any quality issues or trends that need attention."
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        assert "quality" in response.lower() or "inspection" in response.lower()
    
    @pytest.mark.asyncio
    async def test_system_health_query(self, agent):
        """Test system health query."""
        query = "Check the current system health status and provide performance recommendations for the Operational Support server."
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        assert "health" in response.lower() or "status" in response.lower()
    
    @pytest.mark.asyncio
    async def test_complex_operational_query(self, agent):
        """Test complex operational support query."""
        query = """
        I need a comprehensive operational analysis for our dropshipping business:
        1. Check current inventory levels and identify any critical shortages
        2. Analyze supplier performance and recommend improvements
        3. Review order fulfillment efficiency and suggest optimizations
        4. Assess quality control processes and identify risks
        5. Provide overall operational health assessment
        """
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        # Should contain multiple operational aspects
        operational_keywords = ["inventory", "supplier", "order", "quality", "operational"]
        found_keywords = [kw for kw in operational_keywords if kw in response.lower()]
        assert len(found_keywords) >= 3, f"Expected multiple operational keywords, found: {found_keywords}"
    
    @pytest.mark.asyncio
    async def test_cost_optimization_query(self, agent):
        """Test cost optimization query."""
        query = "Analyze our current operational costs and provide specific recommendations to reduce expenses while maintaining service quality."
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        assert "cost" in response.lower() or "optimization" in response.lower()
    
    @pytest.mark.asyncio
    async def test_performance_metrics_query(self, agent):
        """Test performance metrics query."""
        query = "What are our current operational KPIs and how can we improve them? Include specific metrics and targets."
        
        response = await agent.arun(query)
        
        assert response is not None
        assert len(response) > 0
        assert "kpi" in response.lower() or "metric" in response.lower() or "performance" in response.lower()
    
    def test_sync_run(self, agent):
        """Test synchronous run method."""
        query = "Get a quick inventory status overview."
        
        response = agent.run(query)
        
        assert response is not None
        assert len(response) > 0
    
    @pytest.mark.asyncio
    async def test_error_handling(self, agent):
        """Test error handling with invalid query."""
        query = "This is not a valid operational support query."
        
        response = await agent.arun(query)
        
        # Should still return a response, even if it's a fallback
        assert response is not None
        assert len(response) > 0
    
    @pytest.mark.asyncio
    async def test_multiple_queries(self, agent):
        """Test multiple sequential queries."""
        queries = [
            "Check inventory status",
            "Analyze supplier performance", 
            "Review order fulfillment metrics"
        ]
        
        responses = []
        for query in queries:
            response = await agent.arun(query)
            responses.append(response)
        
        assert len(responses) == len(queries)
        for response in responses:
            assert response is not None
            assert len(response) > 0
    
    def test_tool_execution(self, agent):
        """Test that tools can be executed directly."""
        tools = agent.get_tools()
        assert len(tools) > 0
        
        # Test a specific tool
        inventory_tool = None
        for tool in tools:
            if tool.name == "get_inventory_status":
                inventory_tool = tool
                break
        
        assert inventory_tool is not None
        
        # Execute the tool
        result = inventory_tool.invoke({})
        assert result is not None
        assert len(result) > 0
    
    @pytest.mark.asyncio
    async def test_agent_with_mcp_servers(self, mcp_agent):
        """Test agent with MCP servers (if available)."""
        # This test will use mock tools if MCP servers are not available
        query = "Get system status"
        
        response = await mcp_agent.arun(query)
        
        assert response is not None
        assert len(response) > 0


# Test scenarios for manual testing
TEST_SCENARIOS = [
    {
        "name": "Inventory Management Analysis",
        "query": "Get a comprehensive inventory status for all products and identify any low stock alerts that need immediate attention.",
        "expected_keywords": ["inventory", "stock", "alert"]
    },
    {
        "name": "Logistics Optimization",
        "query": "Optimize shipping routes for a 5kg package from US to Germany with express priority and provide cost analysis.",
        "expected_keywords": ["logistics", "shipping", "cost"]
    },
    {
        "name": "Supplier Performance Review",
        "query": "Analyze supplier performance metrics and identify top performers and underperformers with recommendations for improvement.",
        "expected_keywords": ["supplier", "performance", "recommendation"]
    },
    {
        "name": "Order Fulfillment Processing",
        "query": "Process pending orders and provide fulfillment recommendations with estimated delivery times and customer satisfaction predictions.",
        "expected_keywords": ["order", "fulfillment", "delivery"]
    },
    {
        "name": "Quality Control Monitoring",
        "query": "Monitor product quality across all batches and identify any quality issues or trends that need attention.",
        "expected_keywords": ["quality", "inspection", "defect"]
    },
    {
        "name": "System Health Check",
        "query": "Check the current system health status and provide performance recommendations for the Operational Support server.",
        "expected_keywords": ["health", "status", "performance"]
    },
    {
        "name": "Cost Optimization Analysis",
        "query": "Analyze our current operational costs and provide specific recommendations to reduce expenses while maintaining service quality.",
        "expected_keywords": ["cost", "optimization", "expense"]
    },
    {
        "name": "Performance Metrics Review",
        "query": "What are our current operational KPIs and how can we improve them? Include specific metrics and targets.",
        "expected_keywords": ["kpi", "metric", "performance"]
    }
]


def run_manual_test_scenarios():
    """Run manual test scenarios for demonstration."""
    print("🧪 Running Operational Support LangGraph Agent Test Scenarios")
    print("=" * 70)
    
    agent = OperationalSupportLangGraphAgent()
    
    for i, scenario in enumerate(TEST_SCENARIOS, 1):
        print(f"\n{i}. {scenario['name']}")
        print(f"Query: {scenario['query']}")
        print("-" * 50)
        
        try:
            response = agent.run(scenario['query'])
            print(f"Response: {response[:200]}...")
            
            # Check for expected keywords
            found_keywords = [kw for kw in scenario['expected_keywords'] if kw in response.lower()]
            if found_keywords:
                print(f"✅ Found expected keywords: {found_keywords}")
            else:
                print(f"⚠️  Expected keywords not found: {scenario['expected_keywords']}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()


if __name__ == "__main__":
    run_manual_test_scenarios()
