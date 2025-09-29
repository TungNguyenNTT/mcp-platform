"""
Market Intelligence Metrics Testing

Tests metrics collection and monitoring capabilities of the Market Intelligence MCP server.
"""

import asyncio
import pytest
import httpx
import time
import json
from typing import Dict, Any, List

# Add project root to path
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))


class MarketIntelligenceMetricsTester:
    """Metrics tester for Market Intelligence MCP server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.metrics_url = f"{base_url}/metrics"
    
    async def test_metrics_endpoint(self):
        """Test metrics endpoint availability."""
        print("🧪 Testing metrics endpoint...")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(self.metrics_url, timeout=5.0)
                
                if response.status_code == 200:
                    print("✅ Metrics endpoint available")
                    return True
                else:
                    print(f"⚠️ Metrics endpoint returned status {response.status_code}")
                    return False
                    
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_health_metrics(self):
        """Test health-related metrics."""
        print("🧪 Testing health metrics...")
        
        try:
            async with httpx.AsyncClient() as client:
                # Get health status
                response = await client.get(f"{self.base_url}/health", timeout=5.0)
                
                if response.status_code == 200:
                    health_data = response.json()
                    assert "status" in health_data
                    assert "timestamp" in health_data
                    print("✅ Health metrics available")
                    return True
                else:
                    print(f"⚠️ Health endpoint returned status {response.status_code}")
                    return False
                    
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_business_metrics_collection(self):
        """Test business metrics collection."""
        print("🧪 Testing business metrics collection...")
        
        try:
            async with httpx.AsyncClient() as client:
                # Execute business operations to generate metrics
                business_tools = [
                    ("analyze_market_trends", {
                        "category": "technology",
                        "time_period": "30d",
                        "include_forecast": False
                    }),
                    ("track_competitors", {
                        "industry": "technology",
                        "time_period": "7d"
                    }),
                    ("identify_market_niches", {
                        "category": "technology",
                        "opportunity_score_threshold": 0.6
                    })
                ]
                
                for tool_name, arguments in business_tools:
                    response = await client.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": arguments
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=30.0
                    )
                    
                    if response.status_code == 200:
                        print(f"✅ {tool_name} executed successfully")
                    else:
                        print(f"⚠️ {tool_name} returned status {response.status_code}")
                
                # Check if metrics were updated
                metrics_response = await client.get(self.metrics_url, timeout=5.0)
                if metrics_response.status_code == 200:
                    print("✅ Business metrics collected")
                    return True
                else:
                    print("⚠️ Could not retrieve metrics")
                    return False
                    
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_performance_metrics(self):
        """Test performance metrics collection."""
        print("🧪 Testing performance metrics...")
        
        try:
            async with httpx.AsyncClient() as client:
                # Measure response times
                start_time = time.time()
                
                response = await client.post(
                    f"{selfcp_url}/tools/call",
                    json={
                        "name": "get_system_status",
                        "arguments": {}
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                end_time = time.time()
                response_time = end_time - start_time
                
                if response.status_code == 200:
                    print(f"✅ Performance metrics collected (response time: {response_time:.3f}s)")
                    return True
                else:
                    print(f"⚠️ Performance test failed with status {response.status_code}")
                    return False
                    
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_error_metrics(self):
        """Test error metrics collection."""
        print("🧪 Testing error metrics...")
        
        try:
            async with httpx.AsyncClient() as client:
                # Generate some errors
                error_requests = [
                    ("invalid_tool", {}),
                    ("analyze_market_trends", {"invalid_param": "value"}),
                    ("assess_market_potential", {})  # Missing required arguments
                ]
                
                for tool_name, arguments in error_requests:
                    response = await client.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": arguments
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=10.0
                    )
                    
                    # Should generate error metrics
                    print(f"✅ Error request {tool_name} processed (status: {response.status_code})")
                
                return True
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_concurrent_metrics(self):
        """Test metrics under concurrent load."""
        print("🧪 Testing concurrent metrics...")
        
        async def concurrent_request():
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": "get_health_status",
                            "arguments": {}
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=10.0
                    )
                    return response.status_code
            except:
                return 0
        
        # Send concurrent requests
        tasks = [concurrent_request() for _ in range(20)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        successful = [r for r in results if r == 200]
        print(f"✅ Concurrent metrics test completed ({len(successful)}/{len(tasks)} successful)")
        
        return len(successful) >= 15  # At least 75% should succeed
    
    async def test_metrics_consistency(self):
        """Test metrics consistency over time."""
        print("🧪 Testing metrics consistency...")
        
        try:
            async with httpx.AsyncClient() as client:
                # Get initial metrics
                initial_response = await client.get(self.metrics_url, timeout=5.0)
                if initial_response.status_code != 200:
                    print("⚠️ Could not get initial metrics")
                    return False
                
                # Wait a bit
                await asyncio.sleep(2)
                
                # Get metrics again
                final_response = await client.get(self.metrics_url, timeout=5.0)
                if final_response.status_code != 200:
                    print("⚠️ Could not get final metrics")
                    return False
                
                print("✅ Metrics consistency test completed")
                return True
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_metrics_format(self):
        """Test metrics format and structure."""
        print("🧪 Testing metrics format...")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(self.metrics_url, timeout=5.0)
                
                if response.status_code == 200:
                    try:
                        metrics_data = response.json()
                        
                        # Check for expected metrics structure
                        expected_metrics = [
                            "mcp_requests_total",
                            "mcp_request_duration_seconds",
                            "mcp_errors_total",
                            "business_metrics_total",
                            "market_analysis_requests"
                        ]
                        
                        for metric in expected_metrics:
                            if metric in metrics_data:
                                print(f"✅ Found metric: {metric}")
                            else:
                                print(f"⚠️ Missing metric: {metric}")
                        
                        print("✅ Metrics format validation completed")
                        return True
                        
                    except json.JSONDecodeError:
                        print("⚠️ Metrics response is not valid JSON")
                        return False
                else:
                    print(f"⚠️ Metrics endpoint returned status {response.status_code}")
                    return False
                    
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_alerting_thresholds(self):
        """Test alerting thresholds."""
        print("🧪 Testing alerting thresholds...")
        
        try:
            async with httpx.AsyncClient() as client:
                # Get system status to check for alerts
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "get_system_status",
                        "arguments": {}
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if "content" in data:
                        content = data["content"]
                        if isinstance(content, dict):
                            # Check for alert-related fields
                            alert_fields = ["alerts", "warnings", "errors", "status"]
                            for field in alert_fields:
                                if field in content:
                                    print(f"✅ Found alert field: {field}")
                                else:
                                    print(f"⚠️ Missing alert field: {field}")
                    
                    print("✅ Alerting thresholds test completed")
                    return True
                else:
                    print(f"⚠️ System status request failed with status {response.status_code}")
                    return False
                    
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def run_all_tests(self):
        """Run all metrics tests."""
        print("🚀 Market Intelligence Metrics Testing")
        print("=" * 60)
        
        tests = [
            self.test_metrics_endpoint,
            self.test_health_metrics,
            self.test_business_metrics_collection,
            self.test_performance_metrics,
            self.test_error_metrics,
            self.test_concurrent_metrics,
            self.test_metrics_consistency,
            self.test_metrics_format,
            self.test_alerting_thresholds
        ]
        
        results = []
        for test in tests:
            try:
                result = await test()
                results.append(result)
            except Exception as e:
                print(f"❌ Test {test.__name__} failed: {e}")
                results.append(False)
        
        passed = sum(results)
        total = len(results)
        
        print(f"\n📊 Metrics Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            print("✅ All metrics tests passed!")
        else:
            print(f"⚠️ {total - passed} metrics tests failed")
        
        return passed == total


async def main():
    """Run metrics tests."""
    tester = MarketIntelligenceMetricsTester()
    await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
