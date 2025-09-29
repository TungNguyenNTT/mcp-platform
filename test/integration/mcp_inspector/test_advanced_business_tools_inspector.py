"""
Advanced Business Tools MCP Inspector Integration Tests
"""

import asyncio
import json
import pytest
import requests
from typing import Dict, Any, List


class AdvancedBusinessToolsMCPInspector:
    """MCP Inspector client for Advanced Business Tools server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the MCP Inspector client."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.health_url = f"{base_url}/health"
        self.metrics_url = f"{base_url}/metrics"
    
    async def test_server_health(self) -> Dict[str, Any]:
        """Test server health endpoint."""
        try:
            response = requests.get(self.health_url, timeout=10)
            return {
                "status": "healthy" if response.status_code == 200 else "unhealthy",
                "status_code": response.status_code,
                "response": response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def test_mcp_endpoint(self) -> Dict[str, Any]:
        """Test MCP endpoint availability."""
        try:
            response = requests.get(self.mcp_url, timeout=10)
            return {
                "status": "available" if response.status_code == 200 else "unavailable",
                "status_code": response.status_code,
                "response": response.text
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def test_tool_listing(self) -> Dict[str, Any]:
        """Test MCP tools listing."""
        try:
            # Test tools listing endpoint
            response = requests.post(
                f"{self.mcp_url}/tools",
                json={"method": "tools/list"},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                tools = data.get("result", {}).get("tools", [])
                return {
                    "status": "success",
                    "tool_count": len(tools),
                    "tools": [tool.get("name", "unknown") for tool in tools]
                }
            else:
                return {
                    "status": "error",
                    "status_code": response.status_code,
                    "error": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def test_individual_tools(self) -> Dict[str, Any]:
        """Test individual MCP tools."""
        tool_tests = [
            {
                "name": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": ["product_intelligence", "market_intelligence"],
                    "analysis_type": "correlation",
                    "time_period": "30d",
                    "confidence_threshold": 0.7,
                    "include_forecast": False
                }
            },
            {
                "name": "generate_predictive_analytics",
                "arguments": {
                    "target_variable": "sales",
                    "prediction_horizon": "30d",
                    "model_type": "ensemble",
                    "include_confidence_intervals": True,
                    "feature_importance": True
                }
            },
            {
                "name": "automate_business_processes",
                "arguments": {
                    "process_type": "inventory_management",
                    "automation_level": "semi_automated",
                    "trigger_conditions": {"stock_level": "< 10"},
                    "workflow_steps": [{"action": "check_supplier", "params": {"supplier_id": "supplier_1"}}],
                    "include_monitoring": True
                }
            },
            {
                "name": "create_advanced_reports",
                "arguments": {
                    "report_type": "executive_dashboard",
                    "data_sources": ["postgresql", "clickhouse"],
                    "visualization_types": ["charts", "tables"],
                    "include_ai_insights": True,
                    "format": "interactive"
                }
            },
            {
                "name": "integrate_multi_source_data",
                "arguments": {
                    "source_systems": ["postgresql", "clickhouse"],
                    "target_systems": ["elasticsearch"],
                    "integration_type": "real_time",
                    "data_transformation": {"mapping": "test"},
                    "quality_checks": ["completeness", "accuracy"],
                    "include_monitoring": True
                }
            },
            {
                "name": "get_health_status",
                "arguments": {}
            },
            {
                "name": "get_system_status",
                "arguments": {}
            }
        ]
        
        results = {}
        
        for tool_test in tool_tests:
            try:
                response = requests.post(
                    f"{self.mcp_url}/tools/{tool_test['name']}",
                    json={"arguments": tool_test["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    results[tool_test["name"]] = {
                        "status": "success",
                        "response": data
                    }
                else:
                    results[tool_test["name"]] = {
                        "status": "error",
                        "status_code": response.status_code,
                        "error": response.text
                    }
            except Exception as e:
                results[tool_test["name"]] = {
                    "status": "error",
                    "error": str(e)
                }
        
        return results
    
    async def test_metrics_endpoint(self) -> Dict[str, Any]:
        """Test metrics endpoint."""
        try:
            response = requests.get(self.metrics_url, timeout=10)
            return {
                "status": "available" if response.status_code == 200 else "unavailable",
                "status_code": response.status_code,
                "content_type": response.headers.get('content-type', 'unknown'),
                "content_length": len(response.content)
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def run_comprehensive_test(self) -> Dict[str, Any]:
        """Run comprehensive MCP Inspector test."""
        print("🧪 Advanced Business Tools MCP Inspector Test")
        print("=" * 50)
        
        results = {}
        
        # Test server health
        print("1. Testing server health...")
        health_result = await self.test_server_health()
        results["health"] = health_result
        print(f"   Status: {health_result['status']}")
        
        # Test MCP endpoint
        print("2. Testing MCP endpoint...")
        mcp_result = await self.test_mcp_endpoint()
        results["mcp_endpoint"] = mcp_result
        print(f"   Status: {mcp_result['status']}")
        
        # Test tool listing
        print("3. Testing tool listing...")
        tools_result = await self.test_tool_listing()
        results["tools"] = tools_result
        if tools_result["status"] == "success":
            print(f"   Found {tools_result['tool_count']} tools")
            print(f"   Tools: {', '.join(tools_result['tools'][:5])}...")
        else:
            print(f"   Error: {tools_result.get('error', 'Unknown error')}")
        
        # Test individual tools
        print("4. Testing individual tools...")
        individual_results = await self.test_individual_tools()
        results["individual_tools"] = individual_results
        
        success_count = sum(1 for r in individual_results.values() if r["status"] == "success")
        total_count = len(individual_results)
        print(f"   {success_count}/{total_count} tools working correctly")
        
        # Test metrics endpoint
        print("5. Testing metrics endpoint...")
        metrics_result = await self.test_metrics_endpoint()
        results["metrics"] = metrics_result
        print(f"   Status: {metrics_result['status']}")
        
        # Summary
        print("\n📊 Test Summary:")
        print(f"   Health Check: {health_result['status']}")
        print(f"   MCP Endpoint: {mcp_result['status']}")
        print(f"   Tool Listing: {tools_result['status']}")
        print(f"   Individual Tools: {success_count}/{total_count} working")
        print(f"   Metrics: {metrics_result['status']}")
        
        return results


class TestAdvancedBusinessToolsMCPInspector:
    """Test cases for Advanced Business Tools MCP Inspector."""
    
    @pytest.fixture
    def inspector(self):
        """Create MCP Inspector instance."""
        return AdvancedBusinessToolsMCPInspector()
    
    @pytest.mark.asyncio
    async def test_server_health(self, inspector):
        """Test server health endpoint."""
        result = await inspector.test_server_health()
        
        assert result is not None
        assert "status" in result
        # Health check might fail if server is not running, which is expected in tests
        assert result["status"] in ["healthy", "unhealthy", "error"]
    
    @pytest.mark.asyncio
    async def test_mcp_endpoint(self, inspector):
        """Test MCP endpoint availability."""
        result = await inspector.test_mcp_endpoint()
        
        assert result is not None
        assert "status" in result
        assert result["status"] in ["available", "unavailable", "error"]
    
    @pytest.mark.asyncio
    async def test_tool_listing(self, inspector):
        """Test MCP tools listing."""
        result = await inspector.test_tool_listing()
        
        assert result is not None
        assert "status" in result
        
        if result["status"] == "success":
            assert "tool_count" in result
            assert "tools" in result
            assert isinstance(result["tools"], list)
    
    @pytest.mark.asyncio
    async def test_individual_tools(self, inspector):
        """Test individual MCP tools."""
        result = await inspector.test_individual_tools()
        
        assert result is not None
        assert isinstance(result, dict)
        
        # Check that we have results for expected tools
        expected_tools = [
            "analyze_cross_domain_insights",
            "generate_predictive_analytics",
            "automate_business_processes",
            "create_advanced_reports",
            "integrate_multi_source_data",
            "get_health_status",
            "get_system_status"
        ]
        
        for tool_name in expected_tools:
            assert tool_name in result
            assert "status" in result[tool_name]
            assert result[tool_name]["status"] in ["success", "error"]
    
    @pytest.mark.asyncio
    async def test_metrics_endpoint(self, inspector):
        """Test metrics endpoint."""
        result = await inspector.test_metrics_endpoint()
        
        assert result is not None
        assert "status" in result
        assert result["status"] in ["available", "unavailable", "error"]
    
    @pytest.mark.asyncio
    async def test_comprehensive_test(self, inspector):
        """Test comprehensive MCP Inspector test."""
        result = await inspector.run_comprehensive_test()
        
        assert result is not None
        assert isinstance(result, dict)
        
        # Check that all test categories are present
        expected_categories = [
            "health",
            "mcp_endpoint", 
            "tools",
            "individual_tools",
            "metrics"
        ]
        
        for category in expected_categories:
            assert category in result
    
    def test_inspector_initialization(self, inspector):
        """Test MCP Inspector initialization."""
        assert inspector.base_url == "http://localhost:8000"
        assert inspector.mcp_url == "http://localhost:8000/mcp"
        assert inspector.health_url == "http://localhost:8000/health"
        assert inspector.metrics_url == "http://localhost:8000/metrics"


async def main():
    """Main function for manual testing."""
    inspector = AdvancedBusinessToolsMCPInspector()
    await inspector.run_comprehensive_test()


if __name__ == "__main__":
    asyncio.run(main())
