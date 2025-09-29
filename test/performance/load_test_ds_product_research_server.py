"""
Load Testing Suite for DS Product Research MCP Server
"""

import asyncio
import time
import statistics
import httpx
import json
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor
import argparse


@dataclass
class LoadTestResult:
    """Result of a load test."""
    tool_name: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    response_times: List[float]
    error_rate: float
    avg_response_time: float
    p50_response_time: float
    p95_response_time: float
    p99_response_time: float
    throughput: float  # requests per second


class DSProductResearchLoadTester:
    """Load tester for DS Product Research MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000", timeout: float = 30.0):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any] = None) -> Tuple[bool, float, Dict[str, Any]]:
        """Call a tool and return success status, response time, and result."""
        payload = {
            "name": tool_name,
            "arguments": arguments or {}
        }
        
        start_time = time.time()
        try:
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            return True, response_time, result
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            return False, response_time, {"error": str(e)}
    
    async def run_load_test(
        self, 
        tool_name: str, 
        arguments: Dict[str, Any], 
        concurrent_users: int, 
        requests_per_user: int,
        ramp_up_time: float = 0.0
    ) -> LoadTestResult:
        """Run a load test for a specific tool."""
        print(f"🚀 Starting load test for {tool_name}")
        print(f"   Concurrent users: {concurrent_users}")
        print(f"   Requests per user: {requests_per_user}")
        print(f"   Total requests: {concurrent_users * requests_per_user}")
        
        response_times = []
        successful_requests = 0
        failed_requests = 0
        start_time = time.time()
        
        async def user_workload():
            """Workload for a single user."""
            nonlocal successful_requests, failed_requests, response_times
            
            for _ in range(requests_per_user):
                success, response_time, result = await self.call_tool(tool_name, arguments)
                response_times.append(response_time)
                
                if success:
                    successful_requests += 1
                else:
                    failed_requests += 1
                
                # Small delay between requests
                await asyncio.sleep(0.01)
        
        # Create tasks for concurrent users
        tasks = []
        for i in range(concurrent_users):
            if ramp_up_time > 0:
                # Stagger user start times
                await asyncio.sleep(ramp_up_time / concurrent_users)
            tasks.append(asyncio.create_task(user_workload()))
        
        # Wait for all tasks to complete
        await asyncio.gather(*tasks)
        
        end_time = time.time()
        total_time = end_time - start_time
        total_requests = successful_requests + failed_requests
        
        # Calculate statistics
        error_rate = (failed_requests / total_requests) * 100 if total_requests > 0 else 0
        avg_response_time = statistics.mean(response_times) if response_times else 0
        p50_response_time = statistics.median(response_times) if response_times else 0
        p95_response_time = statistics.quantiles(response_times, n=20)[18] if len(response_times) > 20 else max(response_times) if response_times else 0
        p99_response_time = statistics.quantiles(response_times, n=100)[98] if len(response_times) > 100 else max(response_times) if response_times else 0
        throughput = total_requests / total_time if total_time > 0 else 0
        
        return LoadTestResult(
            tool_name=tool_name,
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            response_times=response_times,
            error_rate=error_rate,
            avg_response_time=avg_response_time,
            p50_response_time=p50_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            throughput=throughput
        )
    
    def print_result(self, result: LoadTestResult):
        """Print load test results."""
        print(f"\n📊 Load Test Results for {result.tool_name}")
        print(f"   Total Requests: {result.total_requests}")
        print(f"   Successful: {result.successful_requests}")
        print(f"   Failed: {result.failed_requests}")
        print(f"   Error Rate: {result.error_rate:.2f}%")
        print(f"   Throughput: {result.throughput:.2f} req/s")
        print(f"   Response Times (ms):")
        print(f"     Average: {result.avg_response_time:.2f}")
        print(f"     P50: {result.p50_response_time:.2f}")
        print(f"     P95: {result.p95_response_time:.2f}")
        print(f"     P99: {result.p99_response_time:.2f}")
        
        # Performance assessment
        if result.avg_response_time < 50:
            print("   ✅ Excellent performance")
        elif result.avg_response_time < 100:
            print("   ✅ Good performance")
        elif result.avg_response_time < 200:
            print("   ⚠️  Acceptable performance")
        else:
            print("   ❌ Poor performance")
        
        if result.error_rate < 1:
            print("   ✅ Low error rate")
        elif result.error_rate < 5:
            print("   ⚠️  Moderate error rate")
        else:
            print("   ❌ High error rate")


class TestScenarios:
    """Predefined test scenarios for DS Product Research MCP Server."""
    
    @staticmethod
    def get_critical_tools() -> List[Tuple[str, Dict[str, Any]]]:
        """Get critical tools for performance testing."""
        return [
            ("list_markets", {
                "filters": {"category": "Electronics", "region": "US"},
                "pagination": {"page": 1, "page_size": 10}
            }),
            ("get_product_detail", {
                "product_id": "product_123",
                "detail_config": {"include_competitors": True}
            }),
            ("analyze_sales_volume", {
                "product_id": "product_123",
                "time_period": "30d",
                "analysis_config": {"include_forecast": True}
            }),
            ("search_markets", {
                "query": "wireless headphones",
                "search_config": {"include_forecast": True}
            })
        ]
    
    @staticmethod
    def get_all_tools() -> List[Tuple[str, Dict[str, Any]]]:
        """Get all available tools for comprehensive testing."""
        return [
            ("list_markets", {
                "filters": {"category": "Electronics", "region": "US"},
                "pagination": {"page": 1, "page_size": 10}
            }),
            ("search_markets", {
                "query": "wireless headphones",
                "search_config": {"include_forecast": True}
            }),
            ("get_product_detail", {
                "product_id": "product_123",
                "detail_config": {"include_competitors": True}
            }),
            ("analyze_sales_volume", {
                "product_id": "product_123",
                "time_period": "30d",
                "analysis_config": {"include_forecast": True}
            }),
            ("analyze_search_volume", {
                "product_id": "product_123",
                "time_period": "30d",
                "analysis_config": {"include_forecast": True}
            }),
            ("analyze_profit_potential", {
                "product_id": "product_123",
                "analysis_config": {"include_forecast": True}
            }),
            ("analyze_competitors", {
                "product_id": "product_123",
                "competitor_config": {"include_pricing": True}
            }),
            ("analyze_social_media", {
                "product_id": "product_123",
                "social_config": {"include_sentiment": True}
            }),
            ("get_supplier_products", {
                "supplier_id": "supplier_123",
                "supplier_config": {"include_ratings": True}
            }),
            ("add_sample_product", {
                "product_data": {
                    "id": "sample_product_123",
                    "title": "Sample Product",
                    "category": "Electronics",
                    "price": 29.99
                },
                "sample_config": {"tracking_enabled": True}
            }),
            ("get_ds_research_health_status", {}),
            ("get_ds_research_performance_metrics", {
                "duration_minutes": 60
            })
        ]


async def run_critical_tools_test(tester: DSProductResearchLoadTester):
    """Run load test on critical tools."""
    print("🎯 Running Critical Tools Load Test")
    print("=" * 50)
    
    critical_tools = TestScenarios.get_critical_tools()
    results = []
    
    for tool_name, arguments in critical_tools:
        result = await tester.run_load_test(
            tool_name=tool_name,
            arguments=arguments,
            concurrent_users=10,
            requests_per_user=10,
            ramp_up_time=1.0
        )
        results.append(result)
        tester.print_result(result)
    
    # Summary
    print("\n📈 Critical Tools Summary")
    print("=" * 50)
    total_requests = sum(r.total_requests for r in results)
    total_successful = sum(r.successful_requests for r in results)
    total_failed = sum(r.failed_requests for r in results)
    avg_response_time = statistics.mean([r.avg_response_time for r in results])
    avg_throughput = statistics.mean([r.throughput for r in results])
    
    print(f"Total Requests: {total_requests}")
    print(f"Success Rate: {(total_successful / total_requests * 100):.2f}%")
    print(f"Average Response Time: {avg_response_time:.2f}ms")
    print(f"Average Throughput: {avg_throughput:.2f} req/s")
    
    return results


async def run_stress_test(tester: DSProductResearchLoadTester):
    """Run stress test with high concurrency."""
    print("\n💪 Running Stress Test")
    print("=" * 50)
    
    # Test with increasing concurrency
    concurrency_levels = [5, 10, 20, 50, 100]
    results = []
    
    for concurrent_users in concurrency_levels:
        print(f"\n🔥 Testing with {concurrent_users} concurrent users")
        
        result = await tester.run_load_test(
            tool_name="list_markets",
            arguments={
                "filters": {"category": "Electronics", "region": "US"},
                "pagination": {"page": 1, "page_size": 10}
            },
            concurrent_users=concurrent_users,
            requests_per_user=5,
            ramp_up_time=2.0
        )
        
        results.append(result)
        tester.print_result(result)
        
        # Check if we should continue
        if result.error_rate > 10 or result.avg_response_time > 1000:
            print(f"⚠️  Stopping stress test due to high error rate or response time")
            break
    
    return results


async def run_endurance_test(tester: DSProductResearchLoadTester):
    """Run endurance test over extended period."""
    print("\n⏱️  Running Endurance Test")
    print("=" * 50)
    
    # Run for 5 minutes with moderate load
    duration_minutes = 5
    concurrent_users = 20
    requests_per_user = 15  # Total: 300 requests over 5 minutes
    
    result = await tester.run_load_test(
        tool_name="get_product_detail",
        arguments={
            "product_id": "product_123",
            "detail_config": {"include_competitors": True}
        },
        concurrent_users=concurrent_users,
        requests_per_user=requests_per_user,
        ramp_up_time=1.0
    )
    
    tester.print_result(result)
    return result


async def run_comprehensive_test(tester: DSProductResearchLoadTester):
    """Run comprehensive test on all tools."""
    print("\n🔍 Running Comprehensive Test")
    print("=" * 50)
    
    all_tools = TestScenarios.get_all_tools()
    results = []
    
    for tool_name, arguments in all_tools:
        print(f"\n🧪 Testing {tool_name}")
        
        result = await tester.run_load_test(
            tool_name=tool_name,
            arguments=arguments,
            concurrent_users=5,
            requests_per_user=5,
            ramp_up_time=0.5
        )
        
        results.append(result)
        tester.print_result(result)
    
    return results


async def main():
    """Main function to run load tests."""
    parser = argparse.ArgumentParser(description="Load test DS Product Research MCP Server")
    parser.add_argument("--url", default="http://localhost:8000", help="Server URL")
    parser.add_argument("--test", choices=["critical", "stress", "endurance", "comprehensive", "all"], 
                       default="all", help="Test type to run")
    parser.add_argument("--concurrent", type=int, default=10, help="Number of concurrent users")
    parser.add_argument("--requests", type=int, default=10, help="Requests per user")
    
    args = parser.parse_args()
    
    tester = DSProductResearchLoadTester(base_url=args.url)
    
    try:
        print("🚀 DS Product Research MCP Server Load Testing")
        print("=" * 60)
        print(f"Server URL: {args.url}")
        print(f"Test Type: {args.test}")
        print(f"Concurrent Users: {args.concurrent}")
        print(f"Requests per User: {args.requests}")
        print("=" * 60)
        
        # Test server connectivity first
        try:
            health_result = await tester.call_tool("get_ds_research_health_status", {})
            if health_result[0]:
                print("✅ Server is healthy and ready for testing")
            else:
                print("❌ Server health check failed")
                return
        except Exception as e:
            print(f"❌ Cannot connect to server: {e}")
            return
        
        all_results = []
        
        if args.test in ["critical", "all"]:
            results = await run_critical_tools_test(tester)
            all_results.extend(results)
        
        if args.test in ["stress", "all"]:
            results = await run_stress_test(tester)
            all_results.extend(results)
        
        if args.test in ["endurance", "all"]:
            result = await run_endurance_test(tester)
            all_results.append(result)
        
        if args.test in ["comprehensive", "all"]:
            results = await run_comprehensive_test(tester)
            all_results.extend(results)
        
        # Final summary
        print("\n🏆 Final Test Summary")
        print("=" * 60)
        
        if all_results:
            total_requests = sum(r.total_requests for r in all_results)
            total_successful = sum(r.successful_requests for r in all_results)
            total_failed = sum(r.failed_requests for r in all_results)
            avg_response_time = statistics.mean([r.avg_response_time for r in all_results])
            avg_throughput = statistics.mean([r.throughput for r in all_results])
            max_response_time = max([r.p99_response_time for r in all_results])
            
            print(f"Total Tests Run: {len(all_results)}")
            print(f"Total Requests: {total_requests}")
            print(f"Success Rate: {(total_successful / total_requests * 100):.2f}%")
            print(f"Average Response Time: {avg_response_time:.2f}ms")
            print(f"Maximum Response Time (P99): {max_response_time:.2f}ms")
            print(f"Average Throughput: {avg_throughput:.2f} req/s")
            
            # Performance assessment
            if avg_response_time < 100 and total_failed / total_requests < 0.01:
                print("🎉 Excellent performance! Server is ready for production.")
            elif avg_response_time < 200 and total_failed / total_requests < 0.05:
                print("✅ Good performance. Consider optimization for better response times.")
            else:
                print("⚠️  Performance needs improvement. Review server configuration and resources.")
        
    finally:
        await tester.close()


if __name__ == "__main__":
    asyncio.run(main())
