"""
Load testing for Elasticsearch MCP Server

Tests the Elasticsearch MCP Server under various load conditions.
"""

import asyncio
import aiohttp
import time
import statistics
from typing import List, Dict, Any
import json
import logging

logger = logging.getLogger(__name__)


class ElasticsearchLoadTester:
    """Load tester for Elasticsearch MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize load tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.results = []
    
    async def test_tool_call(
        self,
        session: aiohttp.ClientSession,
        tool_name: str,
        arguments: Dict[str, Any],
        request_id: int
    ) -> Dict[str, Any]:
        """Test a single tool call."""
        start_time = time.time()
        
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": request_id,
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                end_time = time.time()
                response_time = (end_time - start_time) * 1000  # Convert to ms
                
                if response.status == 200:
                    data = await response.json()
                    return {
                        "success": True,
                        "response_time_ms": response_time,
                        "status_code": response.status,
                        "tool_name": tool_name,
                        "request_id": request_id,
                        "error": None
                    }
                else:
                    return {
                        "success": False,
                        "response_time_ms": response_time,
                        "status_code": response.status,
                        "tool_name": tool_name,
                        "request_id": request_id,
                        "error": f"HTTP {response.status}"
                    }
                    
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            return {
                "success": False,
                "response_time_ms": response_time,
                "status_code": 0,
                "tool_name": tool_name,
                "request_id": request_id,
                "error": str(e)
            }
    
    async def run_concurrent_requests(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        num_requests: int,
        concurrency: int = 10
    ) -> List[Dict[str, Any]]:
        """Run concurrent requests to test load."""
        semaphore = asyncio.Semaphore(concurrency)
        
        async def limited_request(session, request_id):
            async with semaphore:
                return await self.test_tool_call(session, tool_name, arguments, request_id)
        
        async with aiohttp.ClientSession() as session:
            tasks = [
                limited_request(session, i)
                for i in range(num_requests)
            ]
            results = await asyncio.gather(*tasks)
            return results
    
    async def test_search_products_load(self, num_requests: int = 100, concurrency: int = 20):
        """Test search_products tool under load."""
        logger.info(f"Testing search_products with {num_requests} requests, concurrency {concurrency}")
        
        arguments = {
            "query": "wireless earbuds",
            "index_name": "products",
            "size": 10
        }
        
        results = await self.run_concurrent_requests(
            "search_products",
            arguments,
            num_requests,
            concurrency
        )
        
        return self._analyze_results(results, "search_products")
    
    async def test_analyze_sales_data_load(self, num_requests: int = 50, concurrency: int = 10):
        """Test analyze_sales_data tool under load."""
        logger.info(f"Testing analyze_sales_data with {num_requests} requests, concurrency {concurrency}")
        
        arguments = {
            "index_name": "orders",
            "aggregation_type": "date_histogram",
            "time_period": "30d",
            "metrics": ["sum", "avg", "count"]
        }
        
        results = await self.run_concurrent_requests(
            "analyze_sales_data",
            arguments,
            num_requests,
            concurrency
        )
        
        return self._analyze_results(results, "analyze_sales_data")
    
    async def test_monitor_system_health_load(self, num_requests: int = 30, concurrency: int = 5):
        """Test monitor_system_health tool under load."""
        logger.info(f"Testing monitor_system_health with {num_requests} requests, concurrency {concurrency}")
        
        arguments = {
            "cluster_name": "test-cluster",
            "include_node_stats": True,
            "include_index_stats": True
        }
        
        results = await self.run_concurrent_requests(
            "monitor_system_health",
            arguments,
            num_requests,
            concurrency
        )
        
        return self._analyze_results(results, "monitor_system_health")
    
    async def test_mixed_workload(self, num_requests: int = 200, concurrency: int = 25):
        """Test mixed workload with different tools."""
        logger.info(f"Testing mixed workload with {num_requests} requests, concurrency {concurrency}")
        
        # Define different tool calls
        tool_calls = [
            ("search_products", {"query": "laptop", "index_name": "products", "size": 5}),
            ("search_customers", {"query": "premium", "index_name": "customers", "size": 5}),
            ("search_orders", {"query": "completed", "index_name": "orders", "size": 5}),
            ("get_elasticsearch_system_status", {}),
            ("get_elasticsearch_health_status", {}),
        ]
        
        semaphore = asyncio.Semaphore(concurrency)
        
        async def limited_mixed_request(session, request_id):
            async with semaphore:
                tool_name, arguments = tool_calls[request_id % len(tool_calls)]
                return await self.test_tool_call(session, tool_name, arguments, request_id)
        
        async with aiohttp.ClientSession() as session:
            tasks = [
                limited_mixed_request(session, i)
                for i in range(num_requests)
            ]
            results = await asyncio.gather(*tasks)
        
        return self._analyze_results(results, "mixed_workload")
    
    def _analyze_results(self, results: List[Dict[str, Any]], test_name: str) -> Dict[str, Any]:
        """Analyze test results and generate statistics."""
        successful_results = [r for r in results if r["success"]]
        failed_results = [r for r in results if not r["success"]]
        
        if not successful_results:
            return {
                "test_name": test_name,
                "total_requests": len(results),
                "successful_requests": 0,
                "failed_requests": len(results),
                "success_rate": 0.0,
                "error": "No successful requests"
            }
        
        response_times = [r["response_time_ms"] for r in successful_results]
        
        analysis = {
            "test_name": test_name,
            "total_requests": len(results),
            "successful_requests": len(successful_results),
            "failed_requests": len(failed_results),
            "success_rate": len(successful_results) / len(results) * 100,
            "response_time_stats": {
                "min_ms": min(response_times),
                "max_ms": max(response_times),
                "avg_ms": statistics.mean(response_times),
                "median_ms": statistics.median(response_times),
                "p95_ms": self._percentile(response_times, 95),
                "p99_ms": self._percentile(response_times, 99)
            },
            "errors": [r["error"] for r in failed_results if r["error"]]
        }
        
        return analysis
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data."""
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    async def run_comprehensive_load_test(self):
        """Run comprehensive load test suite."""
        logger.info("Starting comprehensive load test for Elasticsearch MCP Server")
        
        test_results = []
        
        # Test 1: Search Products Load Test
        try:
            result = await self.test_search_products_load(num_requests=100, concurrency=20)
            test_results.append(result)
            logger.info(f"Search Products Test: {result['success_rate']:.1f}% success rate, {result['response_time_stats']['avg_ms']:.1f}ms avg response time")
        except Exception as e:
            logger.error(f"Search Products Test failed: {e}")
        
        # Test 2: Analytics Load Test
        try:
            result = await self.test_analyze_sales_data_load(num_requests=50, concurrency=10)
            test_results.append(result)
            logger.info(f"Analytics Test: {result['success_rate']:.1f}% success rate, {result['response_time_stats']['avg_ms']:.1f}ms avg response time")
        except Exception as e:
            logger.error(f"Analytics Test failed: {e}")
        
        # Test 3: Health Monitoring Load Test
        try:
            result = await self.test_monitor_system_health_load(num_requests=30, concurrency=5)
            test_results.append(result)
            logger.info(f"Health Monitoring Test: {result['success_rate']:.1f}% success rate, {result['response_time_stats']['avg_ms']:.1f}ms avg response time")
        except Exception as e:
            logger.error(f"Health Monitoring Test failed: {e}")
        
        # Test 4: Mixed Workload Test
        try:
            result = await self.test_mixed_workload(num_requests=200, concurrency=25)
            test_results.append(result)
            logger.info(f"Mixed Workload Test: {result['success_rate']:.1f}% success rate, {result['response_time_stats']['avg_ms']:.1f}ms avg response time")
        except Exception as e:
            logger.error(f"Mixed Workload Test failed: {e}")
        
        # Generate summary
        summary = self._generate_summary(test_results)
        logger.info("Load test completed")
        
        return {
            "test_results": test_results,
            "summary": summary
        }
    
    def _generate_summary(self, test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate test summary."""
        total_requests = sum(r["total_requests"] for r in test_results)
        total_successful = sum(r["successful_requests"] for r in test_results)
        overall_success_rate = (total_successful / total_requests * 100) if total_requests > 0 else 0
        
        all_response_times = []
        for result in test_results:
            if "response_time_stats" in result:
                # Add some representative response times for overall stats
                avg_time = result["response_time_stats"]["avg_ms"]
                all_response_times.extend([avg_time] * result["successful_requests"])
        
        overall_avg_response_time = statistics.mean(all_response_times) if all_response_times else 0
        
        return {
            "total_requests": total_requests,
            "total_successful": total_successful,
            "overall_success_rate": overall_success_rate,
            "overall_avg_response_time_ms": overall_avg_response_time,
            "tests_passed": len([r for r in test_results if r["success_rate"] >= 95]),
            "tests_failed": len([r for r in test_results if r["success_rate"] < 95]),
            "performance_grade": self._calculate_performance_grade(overall_success_rate, overall_avg_response_time)
        }
    
    def _calculate_performance_grade(self, success_rate: float, avg_response_time: float) -> str:
        """Calculate performance grade based on success rate and response time."""
        if success_rate >= 99 and avg_response_time <= 50:
            return "A+"
        elif success_rate >= 95 and avg_response_time <= 100:
            return "A"
        elif success_rate >= 90 and avg_response_time <= 200:
            return "B"
        elif success_rate >= 80 and avg_response_time <= 500:
            return "C"
        else:
            return "D"


async def main():
    """Main function to run load tests."""
    logging.basicConfig(level=logging.INFO)
    
    tester = ElasticsearchLoadTester()
    
    try:
        results = await tester.run_comprehensive_load_test()
        
        print("\n" + "="*60)
        print("ELASTICSEARCH MCP SERVER LOAD TEST RESULTS")
        print("="*60)
        
        for result in results["test_results"]:
            print(f"\nTest: {result['test_name']}")
            print(f"  Success Rate: {result['success_rate']:.1f}%")
            print(f"  Total Requests: {result['total_requests']}")
            print(f"  Successful: {result['successful_requests']}")
            print(f"  Failed: {result['failed_requests']}")
            
            if "response_time_stats" in result:
                stats = result["response_time_stats"]
                print(f"  Response Times:")
                print(f"    Average: {stats['avg_ms']:.1f}ms")
                print(f"    Median: {stats['median_ms']:.1f}ms")
                print(f"    P95: {stats['p95_ms']:.1f}ms")
                print(f"    P99: {stats['p99_ms']:.1f}ms")
        
        summary = results["summary"]
        print(f"\nOVERALL SUMMARY:")
        print(f"  Total Requests: {summary['total_requests']}")
        print(f"  Overall Success Rate: {summary['overall_success_rate']:.1f}%")
        print(f"  Overall Avg Response Time: {summary['overall_avg_response_time_ms']:.1f}ms")
        print(f"  Tests Passed: {summary['tests_passed']}")
        print(f"  Tests Failed: {summary['tests_failed']}")
        print(f"  Performance Grade: {summary['performance_grade']}")
        
        print("\n" + "="*60)
        
    except Exception as e:
        logger.error(f"Load test failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
