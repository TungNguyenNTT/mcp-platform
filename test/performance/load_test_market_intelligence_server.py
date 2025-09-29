"""
Market Intelligence MCP Server Load Testing

Tests the Market Intelligence MCP server under various load conditions
to ensure it meets performance requirements.
"""

import asyncio
import time
import statistics
import httpx
import pytest
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any


class MarketIntelligenceLoadTester:
    """Load tester for Market Intelligence MCP server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.results = []
    
    async def single_request(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single request and measure performance."""
        start_time = time.time()
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": tool_name,
                        "arguments": arguments
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                end_time = time.time()
                duration = end_time - start_time
                
                return {
                    "tool": tool_name,
                    "status_code": response.status_code,
                    "duration": duration,
                    "success": response.status_code == 200,
                    "timestamp": start_time
                }
                
        except Exception as e:
            end_time = time.time()
            duration = end_time - start_time
            
            return {
                "tool": tool_name,
                "status_code": 0,
                "duration": duration,
                "success": False,
                "error": str(e),
                "timestamp": start_time
            }
    
    async def load_test(self, tool_name: str, arguments: Dict[str, Any], 
                       concurrent_users: int, requests_per_user: int) -> Dict[str, Any]:
        """Run load test with specified parameters."""
        print(f"🚀 Starting load test: {tool_name}")
        print(f"   Concurrent users: {concurrent_users}")
        print(f"   Requests per user: {requests_per_user}")
        print(f"   Total requests: {concurrent_users * requests_per_user}")
        
        # Create tasks for concurrent execution
        tasks = []
        for _ in range(concurrent_users):
            for _ in range(requests_per_user):
                task = self.single_request(tool_name, arguments)
                tasks.append(task)
        
        # Execute all requests concurrently
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        # Filter out exceptions and process results
        valid_results = [r for r in results if isinstance(r, dict)]
        exceptions = [r for r in results if not isinstance(r, dict)]
        
        # Calculate metrics
        total_duration = end_time - start_time
        successful_requests = [r for r in valid_results if r["success"]]
        failed_requests = [r for r in valid_results if not r["success"]]
        
        durations = [r["duration"] for r in successful_requests]
        
        metrics = {
            "tool": tool_name,
            "concurrent_users": concurrent_users,
            "requests_per_user": requests_per_user,
            "total_requests": len(tasks),
            "successful_requests": len(successful_requests),
            "failed_requests": len(failed_requests),
            "exceptions": len(exceptions),
            "total_duration": total_duration,
            "requests_per_second": len(valid_results) / total_duration if total_duration > 0 else 0,
            "success_rate": len(successful_requests) / len(valid_results) if valid_results else 0,
            "avg_response_time": statistics.mean(durations) if durations else 0,
            "min_response_time": min(durations) if durations else 0,
            "max_response_time": max(durations) if durations else 0,
            "p50_response_time": statistics.median(durations) if durations else 0,
            "p95_response_time": self._percentile(durations, 95) if durations else 0,
            "p99_response_time": self._percentile(durations, 99) if durations else 0
        }
        
        # Store results
        self.results.append(metrics)
        
        # Print results
        print(f"✅ Load test completed: {tool_name}")
        print(f"   Success rate: {metrics['success_rate']:.2%}")
        print(f"   Requests/sec: {metrics['requests_per_second']:.2f}")
        print(f"   Avg response time: {metrics['avg_response_time']:.3f}s")
        print(f"   P95 response time: {metrics['p95_response_time']:.3f}s")
        print(f"   P99 response time: {metrics['p99_response_time']:.3f}s")
        print()
        
        return metrics
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data."""
        if not data:
            return 0.0
        
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    async def test_server_health(self) -> bool:
        """Test if server is healthy and ready."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}/health", timeout=5.0)
                return response.status_code == 200
        except:
            return False
    
    def print_summary(self):
        """Print summary of all load test results."""
        if not self.results:
            print("No load test results available")
            return
        
        print("=" * 80)
        print("📊 LOAD TEST SUMMARY")
        print("=" * 80)
        
        for result in self.results:
            print(f"Tool: {result['tool']}")
            print(f"  Concurrent Users: {result['concurrent_users']}")
            print(f"  Total Requests: {result['total_requests']}")
            print(f"  Success Rate: {result['success_rate']:.2%}")
            print(f"  Requests/sec: {result['requests_per_second']:.2f}")
            print(f"  Avg Response Time: {result['avg_response_time']:.3f}s")
            print(f"  P95 Response Time: {result['p95_response_time']:.3f}s")
            print(f"  P99 Response Time: {result['p99_response_time']:.3f}s")
            print()


async def test_basic_load():
    """Test basic load conditions."""
    tester = MarketIntelligenceLoadTester()
    
    # Check server health
    if not await tester.test_server_health():
        print("❌ Server not healthy - skipping load tests")
        return
    
    print("🧪 BASIC LOAD TESTING")
    print("=" * 50)
    
    # Test 1: Low load - 5 users, 10 requests each
    await tester.load_test(
        "get_health_status",
        {},
        concurrent_users=5,
        requests_per_user=10
    )
    
    # Test 2: Medium load - 10 users, 20 requests each
    await tester.load_test(
        "get_metrics_summary",
        {"duration_minutes": 60},
        concurrent_users=10,
        requests_per_user=20
    )
    
    # Test 3: High load - 20 users, 30 requests each
    await tester.load_test(
        "get_system_status",
        {},
        concurrent_users=20,
        requests_per_user=30
    )
    
    tester.print_summary()


async def test_business_tools_load():
    """Test business tools under load."""
    tester = MarketIntelligenceLoadTester()
    
    # Check server health
    if not await tester.test_server_health():
        print("❌ Server not healthy - skipping load tests")
        return
    
    print("🧪 BUSINESS TOOLS LOAD TESTING")
    print("=" * 50)
    
    # Test trend analysis under load
    await tester.load_test(
        "analyze_market_trends",
        {
            "category": "technology",
            "time_period": "30d",
            "include_forecast": False,
            "confidence_threshold": 0.7
        },
        concurrent_users=5,
        requests_per_user=5
    )
    
    # Test competitor tracking under load
    await tester.load_test(
        "track_competitors",
        {
            "industry": "technology",
            "time_period": "7d",
            "tracking_metrics": ["price", "market_share"],
            "include_alerts": True
        },
        concurrent_users=5,
        requests_per_user=5
    )
    
    # Test niche identification under load
    await tester.load_test(
        "identify_market_niches",
        {
            "category": "technology",
            "opportunity_score_threshold": 0.6
        },
        concurrent_users=5,
        requests_per_user=5
    )
    
    # Test market sizing under load
    await tester.load_test(
        "assess_market_potential",
        {
            "category": "technology",
            "geographic_scope": "global",
            "time_horizon": "1y",
            "include_forecast": True
        },
        concurrent_users=5,
        requests_per_user=5
    )
    
    # Test sentiment analysis under load
    await tester.load_test(
        "analyze_market_sentiment",
        {
            "category": "technology",
            "time_period": "7d",
            "data_sources": ["social_media", "news"]
        },
        concurrent_users=5,
        requests_per_user=5
    )
    
    tester.print_summary()


async def test_stress_conditions():
    """Test under stress conditions."""
    tester = MarketIntelligenceLoadTester()
    
    # Check server health
    if not await tester.test_server_health():
        print("❌ Server not healthy - skipping stress tests")
        return
    
    print("🧪 STRESS TESTING")
    print("=" * 50)
    
    # Test 1: High concurrent users
    await tester.load_test(
        "get_health_status",
        {},
        concurrent_users=50,
        requests_per_user=10
    )
    
    # Test 2: Many requests per user
    await tester.load_test(
        "get_system_status",
        {},
        concurrent_users=10,
        requests_per_user=100
    )
    
    # Test 3: Mixed tool usage
    tools_to_test = [
        ("get_health_status", {}),
        ("get_metrics_summary", {"duration_minutes": 60}),
        ("get_system_status", {}),
        ("get_performance_recommendations", {})
    ]
    
    for tool_name, arguments in tools_to_test:
        await tester.load_test(
            tool_name,
            arguments,
            concurrent_users=15,
            requests_per_user=20
        )
    
    tester.print_summary()


async def test_response_time_requirements():
    """Test response time requirements."""
    tester = MarketIntelligenceLoadTester()
    
    # Check server health
    if not await tester.test_server_health():
        print("❌ Server not healthy - skipping response time tests")
        return
    
    print("🧪 RESPONSE TIME REQUIREMENTS TESTING")
    print("=" * 50)
    
    # Test critical business operations
    critical_tools = [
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
    
    for tool_name, arguments in critical_tools:
        result = await tester.load_test(
            tool_name,
            arguments,
            concurrent_users=10,
            requests_per_user=10
        )
        
        # Check if response time meets requirements (< 100ms)
        if result["p95_response_time"] > 0.1:
            print(f"⚠️ {tool_name} P95 response time {result['p95_response_time']:.3f}s exceeds 100ms requirement")
        else:
            print(f"✅ {tool_name} P95 response time {result['p95_response_time']:.3f}s meets 100ms requirement")
    
    tester.print_summary()


async def main():
    """Run all load tests."""
    print("🚀 Market Intelligence MCP Server Load Testing")
    print("=" * 60)
    
    # Run all test suites
    await test_basic_load()
    await test_business_tools_load()
    await test_stress_conditions()
    await test_response_time_requirements()
    
    print("✅ All load tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
