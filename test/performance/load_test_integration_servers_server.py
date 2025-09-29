"""
Integration Servers MCP Server Load Testing

This module provides comprehensive load testing for the Integration Servers MCP server,
testing performance under various load conditions.
"""

import asyncio
import json
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any
import requests
import pytest


class IntegrationServersLoadTester:
    """Load tester for Integration Servers MCP server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the load tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.results = []
    
    def test_single_request(self, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Test a single request to the MCP server."""
        if arguments is None:
            arguments = {}
        
        start_time = time.time()
        
        try:
            tool_url = f"{self.mcp_url}/tools/{tool_name}"
            payload = {"arguments": arguments}
            
            response = requests.post(tool_url, json=payload, timeout=30)
            end_time = time.time()
            
            result = {
                "tool_name": tool_name,
                "status_code": response.status_code,
                "response_time": end_time - start_time,
                "success": response.status_code == 200,
                "error": None
            }
            
            if response.status_code == 200:
                try:
                    response_data = response.json()
                    result["response_size"] = len(json.dumps(response_data))
                except json.JSONDecodeError:
                    result["response_size"] = len(response.text)
            else:
                result["error"] = f"HTTP {response.status_code}: {response.text}"
            
            return result
            
        except Exception as e:
            end_time = time.time()
            return {
                "tool_name": tool_name,
                "status_code": 0,
                "response_time": end_time - start_time,
                "success": False,
                "error": str(e),
                "response_size": 0
            }
    
    def test_concurrent_requests(self, tool_name: str, num_requests: int, arguments: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Test concurrent requests to the MCP server."""
        if arguments is None:
            arguments = {}
        
        results = []
        
        with ThreadPoolExecutor(max_workers=min(num_requests, 50)) as executor:
            futures = [
                executor.submit(self.test_single_request, tool_name, arguments)
                for _ in range(num_requests)
            ]
            
            for future in as_completed(futures):
                results.append(future.result())
        
        return results
    
    def test_mixed_workload(self, num_requests: int) -> List[Dict[str, Any]]:
        """Test mixed workload with different tools."""
        tools = [
            ("get_system_status", {}),
            ("get_health_status", {}),
            ("get_metrics_summary", {}),
            ("integrate_ecommerce_platforms", {
                "platform_name": "shopify",
                "store_url": "https://example.myshopify.com",
                "api_key": "test_key",
                "webhook_events": ["order_created"]
            }),
            ("integrate_payment_processors", {
                "processor_name": "stripe",
                "api_key": "sk_test_123",
                "webhook_events": ["payment_succeeded"]
            }),
            ("sync_platform_data", {
                "platform_name": "woocommerce",
                "sync_type": "products",
                "sync_mode": "incremental"
            })
        ]
        
        results = []
        
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = []
            
            for i in range(num_requests):
                tool_name, arguments = tools[i % len(tools)]
                future = executor.submit(self.test_single_request, tool_name, arguments)
                futures.append(future)
            
            for future in as_completed(futures):
                results.append(future.result())
        
        return results
    
    def analyze_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze test results and generate performance metrics."""
        if not results:
            return {}
        
        response_times = [r["response_time"] for r in results if r["success"]]
        success_count = sum(1 for r in results if r["success"])
        error_count = len(results) - success_count
        
        analysis = {
            "total_requests": len(results),
            "successful_requests": success_count,
            "failed_requests": error_count,
            "success_rate": success_count / len(results) if results else 0,
            "error_rate": error_count / len(results) if results else 0
        }
        
        if response_times:
            analysis.update({
                "response_time_stats": {
                    "min": min(response_times),
                    "max": max(response_times),
                    "mean": statistics.mean(response_times),
                    "median": statistics.median(response_times),
                    "p95": self._percentile(response_times, 95),
                    "p99": self._percentile(response_times, 99)
                }
            })
        
        # Group by tool
        tool_stats = {}
        for result in results:
            tool_name = result["tool_name"]
            if tool_name not in tool_stats:
                tool_stats[tool_name] = {"total": 0, "success": 0, "response_times": []}
            
            tool_stats[tool_name]["total"] += 1
            if result["success"]:
                tool_stats[tool_name]["success"] += 1
                tool_stats[tool_name]["response_times"].append(result["response_time"])
        
        # Calculate per-tool statistics
        for tool_name, stats in tool_stats.items():
            if stats["response_times"]:
                stats["avg_response_time"] = statistics.mean(stats["response_times"])
                stats["success_rate"] = stats["success"] / stats["total"]
            else:
                stats["avg_response_time"] = 0
                stats["success_rate"] = 0
        
        analysis["tool_stats"] = tool_stats
        
        return analysis
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data."""
        if not data:
            return 0
        
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def print_analysis(self, analysis: Dict[str, Any]):
        """Print analysis results in a readable format."""
        print("\n" + "="*60)
        print("INTEGRATION SERVERS MCP SERVER LOAD TEST RESULTS")
        print("="*60)
        
        print(f"Total Requests: {analysis['total_requests']}")
        print(f"Successful Requests: {analysis['successful_requests']}")
        print(f"Failed Requests: {analysis['failed_requests']}")
        print(f"Success Rate: {analysis['success_rate']:.2%}")
        print(f"Error Rate: {analysis['error_rate']:.2%}")
        
        if "response_time_stats" in analysis:
            stats = analysis["response_time_stats"]
            print(f"\nResponse Time Statistics (seconds):")
            print(f"  Min: {stats['min']:.3f}")
            print(f"  Max: {stats['max']:.3f}")
            print(f"  Mean: {stats['mean']:.3f}")
            print(f"  Median: {stats['median']:.3f}")
            print(f"  95th Percentile: {stats['p95']:.3f}")
            print(f"  99th Percentile: {stats['p99']:.3f}")
        
        if "tool_stats" in analysis:
            print(f"\nPer-Tool Statistics:")
            for tool_name, stats in analysis["tool_stats"].items():
                print(f"  {tool_name}:")
                print(f"    Total: {stats['total']}")
                print(f"    Success Rate: {stats['success_rate']:.2%}")
                print(f"    Avg Response Time: {stats['avg_response_time']:.3f}s")
        
        print("="*60)


class TestIntegrationServersLoadTesting:
    """Test cases for Integration Servers load testing."""
    
    @pytest.fixture
    def load_tester(self):
        """Create a load tester instance."""
        return IntegrationServersLoadTester()
    
    def test_server_availability(self, load_tester):
        """Test server availability before load testing."""
        try:
            health_url = f"{load_tester.base_url}/health"
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running - start with: uv run python test/servers/integration_servers/manual/start_server.py")
    
    def test_single_request_performance(self, load_tester):
        """Test single request performance."""
        try:
            result = load_tester.test_single_request("get_system_status")
            assert result["success"]
            assert result["response_time"] < 1.0  # Should respond within 1 second
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_light_load(self, load_tester):
        """Test light load (10 concurrent requests)."""
        try:
            results = load_tester.test_concurrent_requests("get_system_status", 10)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.95  # 95% success rate
            assert analysis["response_time_stats"]["p95"] < 2.0  # 95% under 2 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_medium_load(self, load_tester):
        """Test medium load (50 concurrent requests)."""
        try:
            results = load_tester.test_concurrent_requests("get_system_status", 50)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.90  # 90% success rate
            assert analysis["response_time_stats"]["p95"] < 5.0  # 95% under 5 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_heavy_load(self, load_tester):
        """Test heavy load (100 concurrent requests)."""
        try:
            results = load_tester.test_concurrent_requests("get_system_status", 100)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.80  # 80% success rate
            assert analysis["response_time_stats"]["p95"] < 10.0  # 95% under 10 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_mixed_workload_light(self, load_tester):
        """Test mixed workload with light load."""
        try:
            results = load_tester.test_mixed_workload(20)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.90  # 90% success rate
            assert analysis["response_time_stats"]["p95"] < 3.0  # 95% under 3 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_mixed_workload_medium(self, load_tester):
        """Test mixed workload with medium load."""
        try:
            results = load_tester.test_mixed_workload(100)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.85  # 85% success rate
            assert analysis["response_time_stats"]["p95"] < 5.0  # 95% under 5 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_ecommerce_integration_load(self, load_tester):
        """Test e-commerce integration tool under load."""
        try:
            arguments = {
                "platform_name": "shopify",
                "store_url": "https://example.myshopify.com",
                "api_key": "test_key",
                "webhook_events": ["order_created", "inventory_updated"]
            }
            
            results = load_tester.test_concurrent_requests("integrate_ecommerce_platforms", 20, arguments)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.90  # 90% success rate
            assert analysis["response_time_stats"]["p95"] < 3.0  # 95% under 3 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_payment_integration_load(self, load_tester):
        """Test payment integration tool under load."""
        try:
            arguments = {
                "processor_name": "stripe",
                "api_key": "sk_test_123",
                "webhook_events": ["payment_succeeded", "payment_failed"]
            }
            
            results = load_tester.test_concurrent_requests("integrate_payment_processors", 20, arguments)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.90  # 90% success rate
            assert analysis["response_time_stats"]["p95"] < 3.0  # 95% under 3 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_shipping_integration_load(self, load_tester):
        """Test shipping integration tool under load."""
        try:
            arguments = {
                "provider_name": "fedex",
                "api_key": "test_key",
                "account_number": "123456789",
                "webhook_events": ["shipment_created", "delivery_completed"]
            }
            
            results = load_tester.test_concurrent_requests("integrate_shipping_providers", 20, arguments)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.90  # 90% success rate
            assert analysis["response_time_stats"]["p95"] < 3.0  # 95% under 3 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_data_sync_load(self, load_tester):
        """Test data synchronization tool under load."""
        try:
            arguments = {
                "platform_name": "woocommerce",
                "sync_type": "products",
                "sync_mode": "incremental"
            }
            
            results = load_tester.test_concurrent_requests("sync_platform_data", 20, arguments)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.90  # 90% success rate
            assert analysis["response_time_stats"]["p95"] < 3.0  # 95% under 3 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_webhook_management_load(self, load_tester):
        """Test webhook management tool under load."""
        try:
            arguments = {
                "platform_name": "shopify",
                "webhook_url": "https://example.com/webhook",
                "events": ["order_created", "order_updated"],
                "action": "create"
            }
            
            results = load_tester.test_concurrent_requests("manage_integration_webhooks", 20, arguments)
            analysis = load_tester.analyze_results(results)
            
            assert analysis["success_rate"] >= 0.90  # 90% success rate
            assert analysis["response_time_stats"]["p95"] < 3.0  # 95% under 3 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_monitoring_tools_load(self, load_tester):
        """Test monitoring tools under load."""
        try:
            monitoring_tools = [
                "get_metrics_summary",
                "get_health_status",
                "get_performance_recommendations",
                "get_system_status"
            ]
            
            all_results = []
            for tool in monitoring_tools:
                results = load_tester.test_concurrent_requests(tool, 10)
                all_results.extend(results)
            
            analysis = load_tester.analyze_results(all_results)
            
            assert analysis["success_rate"] >= 0.95  # 95% success rate
            assert analysis["response_time_stats"]["p95"] < 2.0  # 95% under 2 seconds
            
            load_tester.print_analysis(analysis)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")


def run_load_test():
    """Run a comprehensive load test."""
    print("Starting Integration Servers MCP Server Load Test...")
    
    load_tester = IntegrationServersLoadTester()
    
    # Test server availability
    try:
        health_url = f"{load_tester.base_url}/health"
        response = requests.get(health_url, timeout=5)
        if response.status_code != 200:
            print("❌ Server not available")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Server not running - start with: uv run python test/servers/integration_servers/manual/start_server.py")
        return
    
    print("✅ Server is available")
    
    # Run load tests
    test_scenarios = [
        ("Light Load (10 requests)", lambda: load_tester.test_concurrent_requests("get_system_status", 10)),
        ("Medium Load (50 requests)", lambda: load_tester.test_concurrent_requests("get_system_status", 50)),
        ("Heavy Load (100 requests)", lambda: load_tester.test_concurrent_requests("get_system_status", 100)),
        ("Mixed Workload Light (20 requests)", lambda: load_tester.test_mixed_workload(20)),
        ("Mixed Workload Medium (100 requests)", lambda: load_tester.test_mixed_workload(100)),
    ]
    
    for scenario_name, test_func in test_scenarios:
        print(f"\n🧪 Running {scenario_name}...")
        try:
            results = test_func()
            analysis = load_tester.analyze_results(results)
            load_tester.print_analysis(analysis)
        except Exception as e:
            print(f"❌ {scenario_name} failed: {e}")
    
    print("\n🎉 Load testing completed!")


if __name__ == "__main__":
    run_load_test()
