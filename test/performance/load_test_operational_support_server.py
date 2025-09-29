"""
Load testing for Operational Support MCP Server
Tests server performance under various load conditions.
"""

import asyncio
import json
import time
import statistics
import requests
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))


class OperationalSupportLoadTester:
    """Load tester for Operational Support MCP Server."""
    
    def __init__(self, server_url: str = "http://localhost:8000/mcp"):
        """Initialize the load tester."""
        self.server_url = server_url
        self.health_url = "http://localhost:8000/health"
        self.results = []
    
    def check_server_health(self) -> bool:
        """Check if the server is healthy."""
        try:
            response = requests.get(self.health_url, timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    def make_tool_call(self, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Make a single tool call and measure response time."""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments or {}
            }
        }
        
        start_time = time.time()
        try:
            response = requests.post(
                self.server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            response_time = time.time() - start_time
            
            return {
                "tool_name": tool_name,
                "success": response.status_code == 200,
                "response_time": response_time,
                "status_code": response.status_code,
                "timestamp": start_time
            }
        except Exception as e:
            response_time = time.time() - start_time
            return {
                "tool_name": tool_name,
                "success": False,
                "response_time": response_time,
                "error": str(e),
                "timestamp": start_time
            }
    
    def run_single_user_test(self, duration_seconds: int = 60) -> Dict[str, Any]:
        """Run single user load test."""
        print(f"🔄 Running single user test for {duration_seconds} seconds...")
        
        tools_to_test = [
            "get_health_status",
            "get_system_status", 
            "get_metrics_summary",
            "get_inventory_status",
            "get_performance_recommendations"
        ]
        
        results = []
        start_time = time.time()
        
        while time.time() - start_time < duration_seconds:
            for tool in tools_to_test:
                result = self.make_tool_call(tool)
                results.append(result)
                time.sleep(0.5)  # 2 requests per second per tool
        
        return self._analyze_results(results, "single_user")
    
    def run_concurrent_user_test(self, num_users: int = 10, duration_seconds: int = 60) -> Dict[str, Any]:
        """Run concurrent user load test."""
        print(f"🔄 Running {num_users} concurrent users test for {duration_seconds} seconds...")
        
        tools_to_test = [
            "get_health_status",
            "get_system_status",
            "get_metrics_summary",
            "get_inventory_status",
            "optimize_logistics"
        ]
        
        def user_worker(user_id: int):
            """Worker function for each user."""
            results = []
            start_time = time.time()
            
            while time.time() - start_time < duration_seconds:
                for tool in tools_to_test:
                    result = self.make_tool_call(tool)
                    result["user_id"] = user_id
                    results.append(result)
                    time.sleep(1)  # 1 request per second per user per tool
            
            return results
        
        # Run concurrent users
        all_results = []
        with ThreadPoolExecutor(max_workers=num_users) as executor:
            futures = [executor.submit(user_worker, i) for i in range(num_users)]
            
            for future in as_completed(futures, timeout=duration_seconds + 10):
                try:
                    user_results = future.result()
                    all_results.extend(user_results)
                except Exception as e:
                    print(f"❌ User worker failed: {e}")
        
        return self._analyze_results(all_results, f"concurrent_{num_users}_users")
    
    def run_stress_test(self, max_users: int = 50, step_size: int = 10) -> Dict[str, Any]:
        """Run stress test with increasing load."""
        print(f"🔄 Running stress test up to {max_users} users...")
        
        stress_results = []
        
        for num_users in range(step_size, max_users + 1, step_size):
            print(f"   Testing with {num_users} users...")
            
            # Run short test with current user count
            result = self.run_concurrent_user_test(num_users, duration_seconds=30)
            result["user_count"] = num_users
            stress_results.append(result)
            
            # Check if server is still healthy
            if not self.check_server_health():
                print(f"❌ Server became unhealthy at {num_users} users")
                break
            
            # Brief pause between stress levels
            time.sleep(5)
        
        return self._analyze_stress_results(stress_results)
    
    def run_spike_test(self, base_users: int = 10, spike_users: int = 50, spike_duration: int = 30) -> Dict[str, Any]:
        """Run spike test with sudden load increase."""
        print(f"🔄 Running spike test: {base_users} users + {spike_users} spike users...")
        
        # Baseline test
        print("   Running baseline test...")
        baseline_result = self.run_concurrent_user_test(base_users, duration_seconds=60)
        
        # Spike test
        print("   Running spike test...")
        spike_result = self.run_concurrent_user_test(spike_users, duration_seconds=spike_duration)
        
        # Recovery test
        print("   Testing recovery...")
        recovery_result = self.run_concurrent_user_test(base_users, duration_seconds=60)
        
        return {
            "test_type": "spike_test",
            "baseline": baseline_result,
            "spike": spike_result,
            "recovery": recovery_result,
            "spike_users": spike_users,
            "baseline_users": base_users
        }
    
    def _analyze_results(self, results: List[Dict[str, Any]], test_type: str) -> Dict[str, Any]:
        """Analyze test results."""
        if not results:
            return {"test_type": test_type, "error": "No results to analyze"}
        
        successful_results = [r for r in results if r["success"]]
        failed_results = [r for r in results if not r["success"]]
        
        response_times = [r["response_time"] for r in successful_results]
        
        analysis = {
            "test_type": test_type,
            "total_requests": len(results),
            "successful_requests": len(successful_results),
            "failed_requests": len(failed_results),
            "success_rate": len(successful_results) / len(results) if results else 0,
            "response_times": {
                "min": min(response_times) if response_times else 0,
                "max": max(response_times) if response_times else 0,
                "mean": statistics.mean(response_times) if response_times else 0,
                "median": statistics.median(response_times) if response_times else 0,
                "p95": self._percentile(response_times, 95) if response_times else 0,
                "p99": self._percentile(response_times, 99) if response_times else 0
            },
            "requests_per_second": len(results) / (max(r["timestamp"] for r in results) - min(r["timestamp"] for r in results)) if results else 0,
            "errors": [r.get("error") for r in failed_results if "error" in r]
        }
        
        return analysis
    
    def _analyze_stress_results(self, stress_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze stress test results."""
        return {
            "test_type": "stress_test",
            "stress_levels": stress_results,
            "max_sustainable_users": self._find_max_sustainable_users(stress_results),
            "performance_degradation": self._calculate_performance_degradation(stress_results)
        }
    
    def _find_max_sustainable_users(self, stress_results: List[Dict[str, Any]]) -> int:
        """Find the maximum number of sustainable users."""
        for result in reversed(stress_results):
            if result["success_rate"] >= 0.95 and result["response_times"]["p95"] <= 1.0:
                return result["user_count"]
        return 0
    
    def _calculate_performance_degradation(self, stress_results: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate performance degradation across stress levels."""
        if len(stress_results) < 2:
            return {"response_time_degradation": 0, "success_rate_degradation": 0}
        
        baseline = stress_results[0]
        peak = stress_results[-1]
        
        response_time_degradation = (
            (peak["response_times"]["mean"] - baseline["response_times"]["mean"]) / 
            baseline["response_times"]["mean"] * 100
        )
        
        success_rate_degradation = (
            (baseline["success_rate"] - peak["success_rate"]) / 
            baseline["success_rate"] * 100
        )
        
        return {
            "response_time_degradation": response_time_degradation,
            "success_rate_degradation": success_rate_degradation
        }
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data."""
        if not data:
            return 0
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def print_results(self, results: Dict[str, Any]):
        """Print test results in a formatted way."""
        print(f"\n📊 {results['test_type'].replace('_', ' ').title()} Results")
        print("=" * 50)
        
        if "error" in results:
            print(f"❌ Error: {results['error']}")
            return
        
        print(f"Total Requests: {results['total_requests']}")
        print(f"Successful: {results['successful_requests']}")
        print(f"Failed: {results['failed_requests']}")
        print(f"Success Rate: {results['success_rate']:.2%}")
        print(f"Requests/Second: {results['requests_per_second']:.2f}")
        
        print(f"\nResponse Times:")
        print(f"  Min: {results['response_times']['min']:.3f}s")
        print(f"  Max: {results['response_times']['max']:.3f}s")
        print(f"  Mean: {results['response_times']['mean']:.3f}s")
        print(f"  Median: {results['response_times']['median']:.3f}s")
        print(f"  P95: {results['response_times']['p95']:.3f}s")
        print(f"  P99: {results['response_times']['p99']:.3f}s")
        
        if results['errors']:
            print(f"\nErrors: {len(set(results['errors']))} unique errors")
        
        # Performance assessment
        if results['success_rate'] >= 0.95 and results['response_times']['p95'] <= 1.0:
            print("✅ Performance: EXCELLENT")
        elif results['success_rate'] >= 0.90 and results['response_times']['p95'] <= 2.0:
            print("✅ Performance: GOOD")
        elif results['success_rate'] >= 0.80 and results['response_times']['p95'] <= 5.0:
            print("⚠️  Performance: ACCEPTABLE")
        else:
            print("❌ Performance: POOR")


def run_load_tests():
    """Run comprehensive load tests."""
    print("🚀 Operational Support MCP Server Load Testing")
    print("=" * 60)
    
    # Check if server is running
    tester = OperationalSupportLoadTester()
    if not tester.check_server_health():
        print("❌ Server is not running. Please start the Operational Support MCP Server first.")
        print("   Run: uv run python test/servers/operational_support/manual/start_server.py")
        return
    
    print("✅ Server is healthy, starting load tests...")
    
    # Run different types of tests
    tests = [
        ("Single User Test", lambda: tester.run_single_user_test(60)),
        ("10 Concurrent Users", lambda: tester.run_concurrent_user_test(10, 60)),
        ("25 Concurrent Users", lambda: tester.run_concurrent_user_test(25, 60)),
        ("50 Concurrent Users", lambda: tester.run_concurrent_user_test(50, 60)),
        ("Spike Test", lambda: tester.run_spike_test(10, 50, 30)),
        ("Stress Test", lambda: tester.run_stress_test(50, 10))
    ]
    
    all_results = {}
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name}...")
        try:
            result = test_func()
            all_results[test_name] = result
            tester.print_results(result)
        except Exception as e:
            print(f"❌ {test_name} failed: {e}")
            all_results[test_name] = {"error": str(e)}
    
    # Summary
    print(f"\n📋 Load Testing Summary")
    print("=" * 30)
    
    for test_name, result in all_results.items():
        if "error" in result:
            print(f"❌ {test_name}: FAILED")
        else:
            success_rate = result.get("success_rate", 0)
            p95_response = result.get("response_times", {}).get("p95", 0)
            
            if success_rate >= 0.95 and p95_response <= 1.0:
                status = "✅ EXCELLENT"
            elif success_rate >= 0.90 and p95_response <= 2.0:
                status = "✅ GOOD"
            elif success_rate >= 0.80 and p95_response <= 5.0:
                status = "⚠️  ACCEPTABLE"
            else:
                status = "❌ POOR"
            
            print(f"{status} {test_name}: {success_rate:.1%} success, {p95_response:.3f}s P95")


if __name__ == "__main__":
    run_load_tests()
