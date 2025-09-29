"""
Advanced Business Tools MCP Server Load Testing
"""

import asyncio
import time
import statistics
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, List
import json


class AdvancedBusinessToolsLoadTester:
    """Load testing client for Advanced Business Tools MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the load tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.timeout = 30
    
    def test_single_request(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Test a single request to the MCP server."""
        start_time = time.time()
        
        try:
            response = requests.post(
                f"{self.mcp_url}/tools/{tool_name}",
                json={"arguments": arguments},
                headers={"Content-Type": "application/json"},
                timeout=self.timeout
            )
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            
            return {
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time_ms": response_time,
                "tool_name": tool_name,
                "error": None
            }
            
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            return {
                "success": False,
                "status_code": None,
                "response_time_ms": response_time,
                "tool_name": tool_name,
                "error": str(e)
            }
    
    def run_load_test(self, 
                     tool_name: str, 
                     arguments: Dict[str, Any], 
                     concurrent_users: int = 10, 
                     requests_per_user: int = 10) -> Dict[str, Any]:
        """Run load test with specified parameters."""
        print(f"🧪 Load Testing {tool_name}")
        print(f"   Concurrent Users: {concurrent_users}")
        print(f"   Requests per User: {requests_per_user}")
        print(f"   Total Requests: {concurrent_users * requests_per_user}")
        
        results = []
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            # Submit all requests
            futures = []
            for _ in range(concurrent_users):
                for _ in range(requests_per_user):
                    future = executor.submit(self.test_single_request, tool_name, arguments)
                    futures.append(future)
            
            # Collect results
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Calculate statistics
        successful_requests = [r for r in results if r["success"]]
        failed_requests = [r for r in results if not r["success"]]
        
        response_times = [r["response_time_ms"] for r in successful_requests]
        
        stats = {
            "tool_name": tool_name,
            "total_requests": len(results),
            "successful_requests": len(successful_requests),
            "failed_requests": len(failed_requests),
            "success_rate": len(successful_requests) / len(results) if results else 0,
            "total_time_seconds": total_time,
            "requests_per_second": len(results) / total_time if total_time > 0 else 0,
            "response_times": {
                "min_ms": min(response_times) if response_times else 0,
                "max_ms": max(response_times) if response_times else 0,
                "avg_ms": statistics.mean(response_times) if response_times else 0,
                "median_ms": statistics.median(response_times) if response_times else 0,
                "p95_ms": self._percentile(response_times, 95) if response_times else 0,
                "p99_ms": self._percentile(response_times, 99) if response_times else 0
            },
            "errors": [r["error"] for r in failed_requests if r["error"]]
        }
        
        return stats
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data."""
        if not data:
            return 0
        sorted_data = sorted(data)
        index = int((percentile / 100) * len(sorted_data))
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def run_comprehensive_load_test(self) -> Dict[str, Any]:
        """Run comprehensive load test across all tools."""
        print("🚀 Advanced Business Tools MCP Server Load Test")
        print("=" * 60)
        
        # Define test scenarios
        test_scenarios = [
            {
                "name": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": ["product_intelligence", "market_intelligence"],
                    "analysis_type": "correlation",
                    "time_period": "30d",
                    "confidence_threshold": 0.7,
                    "include_forecast": False
                },
                "concurrent_users": 5,
                "requests_per_user": 5
            },
            {
                "name": "generate_predictive_analytics",
                "arguments": {
                    "target_variable": "sales",
                    "prediction_horizon": "30d",
                    "model_type": "ensemble",
                    "include_confidence_intervals": True,
                    "feature_importance": True
                },
                "concurrent_users": 3,
                "requests_per_user": 3
            },
            {
                "name": "create_advanced_reports",
                "arguments": {
                    "report_type": "executive_dashboard",
                    "data_sources": ["postgresql", "clickhouse"],
                    "visualization_types": ["charts", "tables"],
                    "include_ai_insights": True,
                    "format": "interactive"
                },
                "concurrent_users": 2,
                "requests_per_user": 2
            },
            {
                "name": "get_health_status",
                "arguments": {},
                "concurrent_users": 10,
                "requests_per_user": 10
            },
            {
                "name": "get_system_status",
                "arguments": {},
                "concurrent_users": 10,
                "requests_per_user": 10
            }
        ]
        
        all_results = {}
        
        for scenario in test_scenarios:
            print(f"\n📊 Testing {scenario['name']}...")
            
            result = self.run_load_test(
                scenario["name"],
                scenario["arguments"],
                scenario["concurrent_users"],
                scenario["requests_per_user"]
            )
            
            all_results[scenario["name"]] = result
            
            # Print results
            print(f"   ✅ Success Rate: {result['success_rate']:.2%}")
            print(f"   ⚡ Requests/sec: {result['requests_per_second']:.2f}")
            print(f"   ⏱️  Avg Response: {result['response_times']['avg_ms']:.2f}ms")
            print(f"   📈 P95 Response: {result['response_times']['p95_ms']:.2f}ms")
            print(f"   🚨 P99 Response: {result['response_times']['p99_ms']:.2f}ms")
            
            if result["failed_requests"] > 0:
                print(f"   ❌ Failed Requests: {result['failed_requests']}")
        
        # Overall summary
        print("\n📊 Overall Load Test Summary:")
        print("=" * 40)
        
        total_requests = sum(r["total_requests"] for r in all_results.values())
        total_successful = sum(r["successful_requests"] for r in all_results.values())
        overall_success_rate = total_successful / total_requests if total_requests > 0 else 0
        
        all_response_times = []
        for result in all_results.values():
            all_response_times.extend([r for r in result["response_times"].values() if r > 0])
        
        print(f"   Total Requests: {total_requests}")
        print(f"   Successful Requests: {total_successful}")
        print(f"   Overall Success Rate: {overall_success_rate:.2%}")
        
        if all_response_times:
            print(f"   Overall Avg Response: {statistics.mean(all_response_times):.2f}ms")
            print(f"   Overall P95 Response: {self._percentile(all_response_times, 95):.2f}ms")
            print(f"   Overall P99 Response: {self._percentile(all_response_times, 99):.2f}ms")
        
        # Performance recommendations
        print("\n💡 Performance Recommendations:")
        
        slow_tools = []
        for tool_name, result in all_results.items():
            if result["response_times"]["p95_ms"] > 100:
                slow_tools.append((tool_name, result["response_times"]["p95_ms"]))
        
        if slow_tools:
            print("   ⚠️  Tools with P95 response time > 100ms:")
            for tool_name, p95_time in slow_tools:
                print(f"      - {tool_name}: {p95_time:.2f}ms")
        else:
            print("   ✅ All tools meet performance targets (P95 < 100ms)")
        
        high_error_tools = []
        for tool_name, result in all_results.items():
            if result["success_rate"] < 0.95:
                high_error_tools.append((tool_name, result["success_rate"]))
        
        if high_error_tools:
            print("   ⚠️  Tools with success rate < 95%:")
            for tool_name, success_rate in high_error_tools:
                print(f"      - {tool_name}: {success_rate:.2%}")
        else:
            print("   ✅ All tools meet reliability targets (success rate > 95%)")
        
        return all_results


def main():
    """Main function for running load tests."""
    load_tester = AdvancedBusinessToolsLoadTester()
    load_tester.run_comprehensive_load_test()


if __name__ == "__main__":
    main()
