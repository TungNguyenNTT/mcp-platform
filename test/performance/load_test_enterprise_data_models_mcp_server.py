"""
Enterprise Data Models MCP Server Load Testing

Load testing for Enterprise Data Models MCP Server performance.
"""

import asyncio
import json
import logging
import requests
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


class LoadTestEnterpriseDataModelsMCPServer:
    """Load testing suite for Enterprise Data Models MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.results = []
        
    def make_request(self, tool_name: str, arguments: dict = None, timeout: int = 30) -> Tuple[bool, float, str]:
        """Make a single request and measure response time."""
        start_time = time.time()
        try:
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": tool_name,
                    "arguments": arguments or {}
                },
                timeout=timeout
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            
            success = response.status_code == 200
            error_msg = f"HTTP {response.status_code}" if not success else None
            
            return success, response_time, error_msg
            
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            return False, response_time, str(e)
    
    def test_single_tool_performance(self, tool_name: str, arguments: dict = None, iterations: int = 10) -> Dict[str, Any]:
        """Test performance of a single tool."""
        logger.info(f"Testing {tool_name} performance with {iterations} iterations...")
        
        response_times = []
        success_count = 0
        errors = []
        
        for i in range(iterations):
            success, response_time, error = self.make_request(tool_name, arguments)
            response_times.append(response_time)
            
            if success:
                success_count += 1
            else:
                errors.append(error)
            
            # Small delay between requests
            time.sleep(0.1)
        
        # Calculate statistics
        avg_response_time = statistics.mean(response_times)
        median_response_time = statistics.median(response_times)
        min_response_time = min(response_times)
        max_response_time = max(response_times)
        p95_response_time = statistics.quantiles(response_times, n=20)[18] if len(response_times) > 1 else avg_response_time
        p99_response_time = statistics.quantiles(response_times, n=100)[98] if len(response_times) > 1 else avg_response_time
        
        success_rate = (success_count / iterations) * 100
        
        result = {
            "tool_name": tool_name,
            "iterations": iterations,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "median_response_time": median_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "errors": errors
        }
        
        logger.info(f"✅ {tool_name}: {success_rate:.1f}% success, {avg_response_time:.3f}s avg response time")
        return result
    
    def test_concurrent_requests(self, tool_name: str, arguments: dict = None, concurrent_users: int = 10, requests_per_user: int = 5) -> Dict[str, Any]:
        """Test concurrent request performance."""
        logger.info(f"Testing {tool_name} with {concurrent_users} concurrent users, {requests_per_user} requests each...")
        
        all_response_times = []
        success_count = 0
        total_requests = concurrent_users * requests_per_user
        errors = []
        
        def user_requests():
            user_response_times = []
            user_success_count = 0
            user_errors = []
            
            for _ in range(requests_per_user):
                success, response_time, error = self.make_request(tool_name, arguments)
                user_response_times.append(response_time)
                
                if success:
                    user_success_count += 1
                else:
                    user_errors.append(error)
                
                # Small delay between requests
                time.sleep(0.05)
            
            return user_response_times, user_success_count, user_errors
        
        # Execute concurrent requests
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = [executor.submit(user_requests) for _ in range(concurrent_users)]
            
            for future in as_completed(futures):
                user_response_times, user_success_count, user_errors = future.result()
                all_response_times.extend(user_response_times)
                success_count += user_success_count
                errors.extend(user_errors)
        
        # Calculate statistics
        avg_response_time = statistics.mean(all_response_times)
        median_response_time = statistics.median(all_response_times)
        min_response_time = min(all_response_times)
        max_response_time = max(all_response_times)
        p95_response_time = statistics.quantiles(all_response_times, n=20)[18] if len(all_response_times) > 1 else avg_response_time
        p99_response_time = statistics.quantiles(all_response_times, n=100)[98] if len(all_response_times) > 1 else avg_response_time
        
        success_rate = (success_count / total_requests) * 100
        requests_per_second = total_requests / max(all_response_times) if all_response_times else 0
        
        result = {
            "tool_name": tool_name,
            "concurrent_users": concurrent_users,
            "requests_per_user": requests_per_user,
            "total_requests": total_requests,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "median_response_time": median_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "requests_per_second": requests_per_second,
            "errors": errors
        }
        
        logger.info(f"✅ {tool_name} concurrent: {success_rate:.1f}% success, {avg_response_time:.3f}s avg, {requests_per_second:.1f} req/s")
        return result
    
    def test_mixed_workload(self, iterations: int = 50) -> Dict[str, Any]:
        """Test mixed workload performance."""
        logger.info(f"Testing mixed workload with {iterations} iterations...")
        
        # Define workload mix
        workload_mix = [
            ("get_product_model", {}, 0.25),
            ("get_user_model", {}, 0.20),
            ("get_store_model", {}, 0.15),
            ("validate_model_data", {"model_name": "Product", "data": {"name": "Test", "source_platform": "aliexpress"}}, 0.20),
            ("serialize_model_to_database", {"model_name": "Product", "data": {"name": "Test", "source_platform": "aliexpress"}, "database_type": "postgresql"}, 0.10),
            ("get_model_schema", {"model_name": "Product"}, 0.10)
        ]
        
        all_response_times = []
        success_count = 0
        tool_stats = {}
        errors = []
        
        for i in range(iterations):
            # Select tool based on workload mix
            import random
            rand = random.random()
            cumulative = 0
            selected_tool = None
            selected_args = None
            
            for tool_name, args, weight in workload_mix:
                cumulative += weight
                if rand <= cumulative:
                    selected_tool = tool_name
                    selected_args = args
                    break
            
            # Make request
            success, response_time, error = self.make_request(selected_tool, selected_args)
            all_response_times.append(response_time)
            
            if success:
                success_count += 1
            else:
                errors.append(f"{selected_tool}: {error}")
            
            # Track per-tool stats
            if selected_tool not in tool_stats:
                tool_stats[selected_tool] = {"response_times": [], "success_count": 0}
            
            tool_stats[selected_tool]["response_times"].append(response_time)
            if success:
                tool_stats[selected_tool]["success_count"] += 1
            
            # Small delay between requests
            time.sleep(0.05)
        
        # Calculate overall statistics
        avg_response_time = statistics.mean(all_response_times)
        median_response_time = statistics.median(all_response_times)
        min_response_time = min(all_response_times)
        max_response_time = max(all_response_times)
        p95_response_time = statistics.quantiles(all_response_times, n=20)[18] if len(all_response_times) > 1 else avg_response_time
        p99_response_time = statistics.quantiles(all_response_times, n=100)[98] if len(all_response_times) > 1 else avg_response_time
        
        success_rate = (success_count / iterations) * 100
        
        # Calculate per-tool statistics
        tool_results = {}
        for tool_name, stats in tool_stats.items():
            if stats["response_times"]:
                tool_results[tool_name] = {
                    "success_count": stats["success_count"],
                    "total_requests": len(stats["response_times"]),
                    "success_rate": (stats["success_count"] / len(stats["response_times"])) * 100,
                    "avg_response_time": statistics.mean(stats["response_times"]),
                    "median_response_time": statistics.median(stats["response_times"]),
                    "min_response_time": min(stats["response_times"]),
                    "max_response_time": max(stats["response_times"])
                }
        
        result = {
            "iterations": iterations,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "median_response_time": median_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "tool_results": tool_results,
            "errors": errors
        }
        
        logger.info(f"✅ Mixed workload: {success_rate:.1f}% success, {avg_response_time:.3f}s avg response time")
        return result
    
    def test_sustained_load(self, tool_name: str, arguments: dict = None, duration_seconds: int = 60, requests_per_second: int = 5) -> Dict[str, Any]:
        """Test sustained load performance."""
        logger.info(f"Testing {tool_name} sustained load for {duration_seconds}s at {requests_per_second} req/s...")
        
        all_response_times = []
        success_count = 0
        errors = []
        start_time = time.time()
        request_count = 0
        
        # Calculate request interval
        request_interval = 1.0 / requests_per_second
        
        while time.time() - start_time < duration_seconds:
            request_start = time.time()
            
            success, response_time, error = self.make_request(tool_name, arguments)
            all_response_times.append(response_time)
            request_count += 1
            
            if success:
                success_count += 1
            else:
                errors.append(f"Request {request_count}: {error}")
            
            # Wait for next request interval
            elapsed = time.time() - request_start
            sleep_time = max(0, request_interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)
        
        actual_duration = time.time() - start_time
        
        # Calculate statistics
        if all_response_times:
            avg_response_time = statistics.mean(all_response_times)
            median_response_time = statistics.median(all_response_times)
            min_response_time = min(all_response_times)
            max_response_time = max(all_response_times)
            p95_response_time = statistics.quantiles(all_response_times, n=20)[18] if len(all_response_times) > 1 else avg_response_time
            p99_response_time = statistics.quantiles(all_response_times, n=100)[98] if len(all_response_times) > 1 else avg_response_time
        else:
            avg_response_time = median_response_time = min_response_time = max_response_time = p95_response_time = p99_response_time = 0
        
        success_rate = (success_count / request_count) * 100 if request_count > 0 else 0
        actual_rps = request_count / actual_duration if actual_duration > 0 else 0
        
        result = {
            "tool_name": tool_name,
            "duration_seconds": actual_duration,
            "target_rps": requests_per_second,
            "actual_rps": actual_rps,
            "total_requests": request_count,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "median_response_time": median_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "errors": errors
        }
        
        logger.info(f"✅ {tool_name} sustained load: {success_rate:.1f}% success, {actual_rps:.1f} req/s, {avg_response_time:.3f}s avg")
        return result
    
    def run_all_load_tests(self) -> Dict[str, Any]:
        """Run all load tests and return comprehensive results."""
        logger.info("🧪 Starting Enterprise Data Models MCP Server load tests...")
        
        all_results = {}
        
        # Test individual tool performance
        logger.info("📊 Testing individual tool performance...")
        individual_tests = [
            ("get_product_model", {}),
            ("get_user_model", {}),
            ("validate_model_data", {"model_name": "Product", "data": {"name": "Test", "source_platform": "aliexpress"}}),
            ("serialize_model_to_database", {"model_name": "Product", "data": {"name": "Test", "source_platform": "aliexpress"}, "database_type": "postgresql"}),
            ("get_model_schema", {"model_name": "Product"})
        ]
        
        individual_results = {}
        for tool_name, arguments in individual_tests:
            result = self.test_single_tool_performance(tool_name, arguments, iterations=20)
            individual_results[tool_name] = result
        
        all_results["individual_performance"] = individual_results
        
        # Test concurrent requests
        logger.info("📊 Testing concurrent request performance...")
        concurrent_results = {}
        for tool_name, arguments in individual_tests[:3]:  # Test first 3 tools
            result = self.test_concurrent_requests(tool_name, arguments, concurrent_users=5, requests_per_user=3)
            concurrent_results[tool_name] = result
        
        all_results["concurrent_performance"] = concurrent_results
        
        # Test mixed workload
        logger.info("📊 Testing mixed workload performance...")
        mixed_result = self.test_mixed_workload(iterations=30)
        all_results["mixed_workload"] = mixed_result
        
        # Test sustained load
        logger.info("📊 Testing sustained load performance...")
        sustained_result = self.test_sustained_load("get_product_model", {}, duration_seconds=30, requests_per_second=3)
        all_results["sustained_load"] = sustained_result
        
        # Generate summary
        all_results["summary"] = self._generate_summary(all_results)
        
        logger.info("🎉 Load testing completed!")
        return all_results
    
    def _generate_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics from all test results."""
        summary = {
            "test_timestamp": datetime.now().isoformat(),
            "overall_performance": {},
            "performance_targets": {
                "target_avg_response_time_ms": 50,
                "target_p95_response_time_ms": 100,
                "target_success_rate_percent": 99.0
            },
            "recommendations": []
        }
        
        # Analyze individual performance
        individual_results = results.get("individual_performance", {})
        if individual_results:
            all_avg_times = [r["avg_response_time"] for r in individual_results.values()]
            all_success_rates = [r["success_rate"] for r in individual_results.values()]
            
            summary["overall_performance"]["avg_response_time_ms"] = statistics.mean(all_avg_times) * 1000
            summary["overall_performance"]["min_response_time_ms"] = min(all_avg_times) * 1000
            summary["overall_performance"]["max_response_time_ms"] = max(all_avg_times) * 1000
            summary["overall_performance"]["avg_success_rate_percent"] = statistics.mean(all_success_rates)
            summary["overall_performance"]["min_success_rate_percent"] = min(all_success_rates)
        
        # Analyze concurrent performance
        concurrent_results = results.get("concurrent_performance", {})
        if concurrent_results:
            concurrent_avg_times = [r["avg_response_time"] for r in concurrent_results.values()]
            concurrent_success_rates = [r["success_rate"] for r in concurrent_results.values()]
            
            summary["overall_performance"]["concurrent_avg_response_time_ms"] = statistics.mean(concurrent_avg_times) * 1000
            summary["overall_performance"]["concurrent_avg_success_rate_percent"] = statistics.mean(concurrent_success_rates)
        
        # Analyze mixed workload
        mixed_result = results.get("mixed_workload", {})
        if mixed_result:
            summary["overall_performance"]["mixed_workload_avg_response_time_ms"] = mixed_result["avg_response_time"] * 1000
            summary["overall_performance"]["mixed_workload_success_rate_percent"] = mixed_result["success_rate"]
        
        # Analyze sustained load
        sustained_result = results.get("sustained_load", {})
        if sustained_result:
            summary["overall_performance"]["sustained_load_avg_response_time_ms"] = sustained_result["avg_response_time"] * 1000
            summary["overall_performance"]["sustained_load_success_rate_percent"] = sustained_result["success_rate"]
            summary["overall_performance"]["sustained_load_actual_rps"] = sustained_result["actual_rps"]
        
        # Generate recommendations
        avg_response_time_ms = summary["overall_performance"].get("avg_response_time_ms", 0)
        avg_success_rate = summary["overall_performance"].get("avg_success_rate_percent", 0)
        
        if avg_response_time_ms > 50:
            summary["recommendations"].append("Consider optimizing response times - current average exceeds 50ms target")
        
        if avg_success_rate < 99.0:
            summary["recommendations"].append("Investigate error causes - success rate below 99% target")
        
        if not summary["recommendations"]:
            summary["recommendations"].append("Performance meets all targets - system is performing well")
        
        return summary


def main():
    """Main function to run load tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Load test Enterprise Data Models MCP Server")
    parser.add_argument("--url", default="http://localhost:8000", help="Server URL")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    parser.add_argument("--output", "-o", help="Output file for results")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run load tests
    tester = LoadTestEnterpriseDataModelsMCPServer(args.url)
    results = tester.run_all_load_tests()
    
    # Save results if output file specified
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        logger.info(f"Results saved to {args.output}")
    
    # Print summary
    summary = results.get("summary", {})
    overall_perf = summary.get("overall_performance", {})
    
    print("\n" + "="*60)
    print("📊 LOAD TEST SUMMARY")
    print("="*60)
    print(f"Average Response Time: {overall_perf.get('avg_response_time_ms', 0):.1f}ms")
    print(f"Average Success Rate: {overall_perf.get('avg_success_rate_percent', 0):.1f}%")
    print(f"Concurrent Avg Response Time: {overall_perf.get('concurrent_avg_response_time_ms', 0):.1f}ms")
    print(f"Mixed Workload Success Rate: {overall_perf.get('mixed_workload_success_rate_percent', 0):.1f}%")
    print(f"Sustained Load RPS: {overall_perf.get('sustained_load_actual_rps', 0):.1f}")
    
    print("\n📋 RECOMMENDATIONS:")
    for rec in summary.get("recommendations", []):
        print(f"  • {rec}")
    
    print("="*60)


if __name__ == "__main__":
    main()
