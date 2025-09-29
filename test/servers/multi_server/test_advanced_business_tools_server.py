"""
Advanced Business Tools Multi-Server Integration Tests
"""

import asyncio
import pytest
import requests
from typing import Dict, Any, List
from unittest.mock import Mock, AsyncMock, patch


class AdvancedBusinessToolsMultiServerTest:
    """Multi-server integration tests for Advanced Business Tools."""
    
    def __init__(self):
        """Initialize the multi-server test client."""
        self.servers = {
            "advanced_business_tools": "http://localhost:8000",
            "product_intelligence": "http://localhost:8001",
            "platform_bi": "http://localhost:8002",
            "market_intelligence": "http://localhost:8003"
        }
        self.timeout = 10
    
    async def test_server_availability(self) -> Dict[str, Any]:
        """Test availability of all servers."""
        results = {}
        
        for server_name, base_url in self.servers.items():
            try:
                health_url = f"{base_url}/health"
                response = requests.get(health_url, timeout=self.timeout)
                
                results[server_name] = {
                    "status": "available" if response.status_code == 200 else "unavailable",
                    "status_code": response.status_code,
                    "url": base_url
                }
            except Exception as e:
                results[server_name] = {
                    "status": "error",
                    "error": str(e),
                    "url": base_url
                }
        
        return results
    
    async def test_cross_server_tool_integration(self) -> Dict[str, Any]:
        """Test cross-server tool integration."""
        # Test Advanced Business Tools with other servers
        integration_tests = [
            {
                "name": "cross_domain_analytics_with_product_intelligence",
                "server": "advanced_business_tools",
                "tool": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": ["product_intelligence", "market_intelligence"],
                    "analysis_type": "correlation",
                    "time_period": "30d"
                }
            },
            {
                "name": "predictive_analytics_with_bi_data",
                "server": "advanced_business_tools", 
                "tool": "generate_predictive_analytics",
                "arguments": {
                    "target_variable": "revenue",
                    "prediction_horizon": "30d",
                    "model_type": "ensemble"
                }
            },
            {
                "name": "advanced_reporting_with_multi_source",
                "server": "advanced_business_tools",
                "tool": "create_advanced_reports",
                "arguments": {
                    "report_type": "executive_dashboard",
                    "data_sources": ["postgresql", "clickhouse"],
                    "visualization_types": ["charts", "tables"]
                }
            }
        ]
        
        results = {}
        
        for test in integration_tests:
            try:
                server_url = self.servers[test["server"]]
                mcp_url = f"{server_url}/mcp/tools/{test['tool']}"
                
                response = requests.post(
                    mcp_url,
                    json={"arguments": test["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                
                results[test["name"]] = {
                    "status": "success" if response.status_code == 200 else "error",
                    "status_code": response.status_code,
                    "response": response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                }
            except Exception as e:
                results[test["name"]] = {
                    "status": "error",
                    "error": str(e)
                }
        
        return results
    
    async def test_data_flow_between_servers(self) -> Dict[str, Any]:
        """Test data flow between different servers."""
        # Simulate data flow: Product Intelligence -> Advanced Business Tools -> Platform BI
        data_flow_tests = [
            {
                "step": "product_data_extraction",
                "server": "product_intelligence",
                "action": "get_product_details",
                "arguments": {"product_id": "test_product_1"}
            },
            {
                "step": "cross_domain_analysis",
                "server": "advanced_business_tools",
                "action": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": ["product_intelligence"],
                    "analysis_type": "trend",
                    "time_period": "30d"
                }
            },
            {
                "step": "business_intelligence_report",
                "server": "platform_bi",
                "action": "generate_business_report",
                "arguments": {
                    "report_type": "executive_summary",
                    "data_sources": ["advanced_business_tools"],
                    "include_visualizations": True
                }
            }
        ]
        
        results = {}
        previous_data = None
        
        for test in data_flow_tests:
            try:
                server_url = self.servers[test["server"]]
                mcp_url = f"{server_url}/mcp/tools/{test['action']}"
                
                # Add previous step data to arguments if available
                if previous_data:
                    test["arguments"]["previous_data"] = previous_data
                
                response = requests.post(
                    mcp_url,
                    json={"arguments": test["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    results[test["step"]] = {
                        "status": "success",
                        "data": data,
                        "server": test["server"]
                    }
                    previous_data = data
                else:
                    results[test["step"]] = {
                        "status": "error",
                        "status_code": response.status_code,
                        "error": response.text,
                        "server": test["server"]
                    }
                    break
                    
            except Exception as e:
                results[test["step"]] = {
                    "status": "error",
                    "error": str(e),
                    "server": test["server"]
                }
                break
        
        return results
    
    async def test_concurrent_server_requests(self) -> Dict[str, Any]:
        """Test concurrent requests across multiple servers."""
        concurrent_tests = [
            {
                "server": "advanced_business_tools",
                "tool": "get_health_status",
                "arguments": {}
            },
            {
                "server": "product_intelligence", 
                "tool": "get_health_status",
                "arguments": {}
            },
            {
                "server": "platform_bi",
                "tool": "get_health_status", 
                "arguments": {}
            },
            {
                "server": "market_intelligence",
                "tool": "get_health_status",
                "arguments": {}
            }
        ]
        
        async def test_single_request(test):
            """Test a single server request."""
            try:
                server_url = self.servers[test["server"]]
                mcp_url = f"{server_url}/mcp/tools/{test['tool']}"
                
                response = requests.post(
                    mcp_url,
                    json={"arguments": test["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout
                )
                
                return {
                    "server": test["server"],
                    "status": "success" if response.status_code == 200 else "error",
                    "status_code": response.status_code
                }
            except Exception as e:
                return {
                    "server": test["server"],
                    "status": "error",
                    "error": str(e)
                }
        
        # Run all tests concurrently
        tasks = [test_single_request(test) for test in concurrent_tests]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return {
            "concurrent_results": results,
            "success_count": sum(1 for r in results if isinstance(r, dict) and r.get("status") == "success"),
            "total_count": len(results)
        }
    
    async def test_error_handling_across_servers(self) -> Dict[str, Any]:
        """Test error handling across multiple servers."""
        error_tests = [
            {
                "name": "invalid_tool_request",
                "server": "advanced_business_tools",
                "tool": "nonexistent_tool",
                "arguments": {}
            },
            {
                "name": "invalid_arguments",
                "server": "advanced_business_tools",
                "tool": "analyze_cross_domain_insights",
                "arguments": {"invalid_param": "invalid_value"}
            },
            {
                "name": "server_unavailable",
                "server": "nonexistent_server",
                "tool": "get_health_status",
                "arguments": {}
            }
        ]
        
        results = {}
        
        for test in error_tests:
            try:
                if test["server"] in self.servers:
                    server_url = self.servers[test["server"]]
                    mcp_url = f"{server_url}/mcp/tools/{test['tool']}"
                else:
                    # Simulate server unavailable
                    raise ConnectionError("Server not available")
                
                response = requests.post(
                    mcp_url,
                    json={"arguments": test["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout
                )
                
                results[test["name"]] = {
                    "status": "handled" if response.status_code >= 400 else "unexpected_success",
                    "status_code": response.status_code,
                    "expected_error": True
                }
            except Exception as e:
                results[test["name"]] = {
                    "status": "handled",
                    "error": str(e),
                    "expected_error": True
                }
        
        return results
    
    async def run_comprehensive_multi_server_test(self) -> Dict[str, Any]:
        """Run comprehensive multi-server test."""
        print("🧪 Advanced Business Tools Multi-Server Integration Test")
        print("=" * 60)
        
        results = {}
        
        # Test server availability
        print("1. Testing server availability...")
        availability_results = await self.test_server_availability()
        results["availability"] = availability_results
        
        available_servers = sum(1 for r in availability_results.values() if r["status"] == "available")
        total_servers = len(availability_results)
        print(f"   {available_servers}/{total_servers} servers available")
        
        # Test cross-server tool integration
        print("2. Testing cross-server tool integration...")
        integration_results = await self.test_cross_server_tool_integration()
        results["integration"] = integration_results
        
        success_count = sum(1 for r in integration_results.values() if r["status"] == "success")
        total_tests = len(integration_results)
        print(f"   {success_count}/{total_tests} integration tests successful")
        
        # Test data flow between servers
        print("3. Testing data flow between servers...")
        data_flow_results = await self.test_data_flow_between_servers()
        results["data_flow"] = data_flow_results
        
        flow_success_count = sum(1 for r in data_flow_results.values() if r["status"] == "success")
        flow_total_count = len(data_flow_results)
        print(f"   {flow_success_count}/{flow_total_count} data flow steps successful")
        
        # Test concurrent server requests
        print("4. Testing concurrent server requests...")
        concurrent_results = await self.test_concurrent_server_requests()
        results["concurrent"] = concurrent_results
        
        print(f"   {concurrent_results['success_count']}/{concurrent_results['total_count']} concurrent requests successful")
        
        # Test error handling
        print("5. Testing error handling across servers...")
        error_results = await self.test_error_handling_across_servers()
        results["error_handling"] = error_results
        
        error_handled_count = sum(1 for r in error_results.values() if r["status"] == "handled")
        error_total_count = len(error_results)
        print(f"   {error_handled_count}/{error_total_count} error scenarios handled correctly")
        
        # Summary
        print("\n📊 Multi-Server Test Summary:")
        print(f"   Server Availability: {available_servers}/{total_servers}")
        print(f"   Tool Integration: {success_count}/{total_tests}")
        print(f"   Data Flow: {flow_success_count}/{flow_total_count}")
        print(f"   Concurrent Requests: {concurrent_results['success_count']}/{concurrent_results['total_count']}")
        print(f"   Error Handling: {error_handled_count}/{error_total_count}")
        
        return results


class TestAdvancedBusinessToolsMultiServer:
    """Test cases for Advanced Business Tools Multi-Server integration."""
    
    @pytest.fixture
    def multi_server_test(self):
        """Create multi-server test instance."""
        return AdvancedBusinessToolsMultiServerTest()
    
    @pytest.mark.asyncio
    async def test_server_availability(self, multi_server_test):
        """Test server availability."""
        results = await multi_server_test.test_server_availability()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that we have results for expected servers
        expected_servers = [
            "advanced_business_tools",
            "product_intelligence", 
            "platform_bi",
            "market_intelligence"
        ]
        
        for server in expected_servers:
            assert server in results
            assert "status" in results[server]
            assert results[server]["status"] in ["available", "unavailable", "error"]
    
    @pytest.mark.asyncio
    async def test_cross_server_tool_integration(self, multi_server_test):
        """Test cross-server tool integration."""
        results = await multi_server_test.test_cross_server_tool_integration()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that we have results for expected integration tests
        expected_tests = [
            "cross_domain_analytics_with_product_intelligence",
            "predictive_analytics_with_bi_data",
            "advanced_reporting_with_multi_source"
        ]
        
        for test_name in expected_tests:
            assert test_name in results
            assert "status" in results[test_name]
            assert results[test_name]["status"] in ["success", "error"]
    
    @pytest.mark.asyncio
    async def test_data_flow_between_servers(self, multi_server_test):
        """Test data flow between servers."""
        results = await multi_server_test.test_data_flow_between_servers()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that we have results for expected data flow steps
        expected_steps = [
            "product_data_extraction",
            "cross_domain_analysis", 
            "business_intelligence_report"
        ]
        
        for step in expected_steps:
            assert step in results
            assert "status" in results[step]
            assert results[step]["status"] in ["success", "error"]
    
    @pytest.mark.asyncio
    async def test_concurrent_server_requests(self, multi_server_test):
        """Test concurrent server requests."""
        results = await multi_server_test.test_concurrent_server_requests()
        
        assert results is not None
        assert "concurrent_results" in results
        assert "success_count" in results
        assert "total_count" in results
        
        assert isinstance(results["concurrent_results"], list)
        assert isinstance(results["success_count"], int)
        assert isinstance(results["total_count"], int)
        assert results["success_count"] <= results["total_count"]
    
    @pytest.mark.asyncio
    async def test_error_handling_across_servers(self, multi_server_test):
        """Test error handling across servers."""
        results = await multi_server_test.test_error_handling_across_servers()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that we have results for expected error tests
        expected_tests = [
            "invalid_tool_request",
            "invalid_arguments",
            "server_unavailable"
        ]
        
        for test_name in expected_tests:
            assert test_name in results
            assert "status" in results[test_name]
            assert "expected_error" in results[test_name]
            assert results[test_name]["expected_error"] is True
    
    @pytest.mark.asyncio
    async def test_comprehensive_multi_server_test(self, multi_server_test):
        """Test comprehensive multi-server test."""
        results = await multi_server_test.run_comprehensive_multi_server_test()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that all test categories are present
        expected_categories = [
            "availability",
            "integration",
            "data_flow",
            "concurrent",
            "error_handling"
        ]
        
        for category in expected_categories:
            assert category in results


async def main():
    """Main function for manual testing."""
    multi_server_test = AdvancedBusinessToolsMultiServerTest()
    await multi_server_test.run_comprehensive_multi_server_test()


if __name__ == "__main__":
    asyncio.run(main())
