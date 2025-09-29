#!/usr/bin/env python3
"""
DS Product API MCP Server Load Testing
Test the DS Product API MCP server under various load conditions.
"""

import asyncio
import aiohttp
import time
import statistics
import json
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DSProductAPILoadTester:
    """Load tester for DS Product API MCP server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize load tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.results = []
    
    async def test_tool_call(self, session: aiohttp.ClientSession, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Test a single tool call."""
        start_time = time.time()
        
        try:
            async with session.post(
                f"{self.mcp_url}/tools/{tool_name}",
                json={"arguments": arguments},
                headers={"Content-Type": "application/json"}
            ) as response:
                end_time = time.time()
                response_time = end_time - start_time
                
                if response.status == 200:
                    data = await response.json()
                    return {
                        "success": True,
                        "response_time": response_time,
                        "status_code": response.status,
                        "tool": tool_name,
                        "data": data
                    }
                else:
                    return {
                        "success": False,
                        "response_time": response_time,
                        "status_code": response.status,
                        "tool": tool_name,
                        "error": f"HTTP {response.status}"
                    }
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            return {
                "success": False,
                "response_time": response_time,
                "tool": tool_name,
                "error": str(e)
            }
    
    async def run_concurrent_tests(self, tool_name: str, arguments: Dict[str, Any], concurrent_requests: int = 10) -> List[Dict[str, Any]]:
        """Run concurrent tests for a tool."""
        logger.info(f"Running {concurrent_requests} concurrent requests for {tool_name}")
        
        async with aiohttp.ClientSession() as session:
            tasks = [
                self.test_tool_call(session, tool_name, arguments)
                for _ in range(concurrent_requests)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter out exceptions
            valid_results = [r for r in results if isinstance(r, dict)]
            
            return valid_results
    
    async def run_load_test(self, tool_name: str, arguments: Dict[str, Any], 
                           concurrent_levels: List[int] = [1, 5, 10, 20, 50]) -> Dict[str, Any]:
        """Run load test for a tool."""
        logger.info(f"Starting load test for {tool_name}")
        
        test_results = {}
        
        for concurrent_requests in concurrent_levels:
            logger.info(f"Testing with {concurrent_requests} concurrent requests")
            
            results = await self.run_concurrent_tests(tool_name, arguments, concurrent_requests)
            
            if results:
                success_count = sum(1 for r in results if r.get("success", False))
                response_times = [r["response_time"] for r in results if "response_time" in r]
                
                test_results[concurrent_requests] = {
                    "total_requests": len(results),
                    "successful_requests": success_count,
                    "success_rate": success_count / len(results) * 100,
                    "avg_response_time": statistics.mean(response_times) if response_times else 0,
                    "min_response_time": min(response_times) if response_times else 0,
                    "max_response_time": max(response_times) if response_times else 0,
                    "p95_response_time": self._calculate_percentile(response_times, 95) if response_times else 0,
                    "p99_response_time": self._calculate_percentile(response_times, 99) if response_times else 0
                }
                
                logger.info(f"Concurrent {concurrent_requests}: {success_count}/{len(results)} successful, "
                          f"avg response time: {test_results[concurrent_requests]['avg_response_time']:.3f}s")
        
        return test_results
    
    def _calculate_percentile(self, data: List[float], percentile: float) -> float:
        """Calculate percentile of data."""
        if not data:
            return 0
        
        sorted_data = sorted(data)
        index = int((percentile / 100) * len(sorted_data))
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    async def test_health_endpoint(self) -> Dict[str, Any]:
        """Test health endpoint."""
        logger.info("Testing health endpoint")
        
        async with aiohttp.ClientSession() as session:
            start_time = time.time()
            
            try:
                async with session.get(f"{self.base_url}/health") as response:
                    end_time = time.time()
                    response_time = end_time - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        return {
                            "success": True,
                            "response_time": response_time,
                            "status_code": response.status,
                            "data": data
                        }
                    else:
                        return {
                            "success": False,
                            "response_time": response_time,
                            "status_code": response.status,
                            "error": f"HTTP {response.status}"
                        }
            except Exception as e:
                end_time = time.time()
                response_time = end_time - start_time
                return {
                    "success": False,
                    "response_time": response_time,
                    "error": str(e)
                }
    
    async def run_comprehensive_load_test(self) -> Dict[str, Any]:
        """Run comprehensive load test."""
        logger.info("Starting comprehensive load test")
        
        # Test tools with different characteristics
        test_cases = [
            {
                "tool": "get_ds_api_health_status",
                "arguments": {},
                "description": "Health status check (lightweight)"
            },
            {
                "tool": "get_trending_keywords",
                "arguments": {"limit": 20, "renewal_flag": False},
                "description": "Trending keywords (medium complexity)"
            },
            {
                "tool": "search_elastic_products",
                "arguments": {
                    "query": "wireless earbuds",
                    "filters": {"category": "Electronics"},
                    "pagination": {"page": 1, "page_size": 20}
                },
                "description": "Product search (complex query)"
            },
            {
                "tool": "ai_optimize_content",
                "arguments": {
                    "product_id": "test_product_123",
                    "content_type": "all",
                    "optimization_goals": ["seo", "conversion"]
                },
                "description": "AI content optimization (AI-intensive)"
            }
        ]
        
        comprehensive_results = {}
        
        # Test health endpoint first
        health_result = await self.test_health_endpoint()
        comprehensive_results["health_endpoint"] = health_result
        
        if not health_result["success"]:
            logger.error("Health endpoint failed, skipping other tests")
            return comprehensive_results
        
        # Test each tool
        for test_case in test_cases:
            logger.info(f"Testing {test_case['description']}")
            
            try:
                tool_results = await self.run_load_test(
                    test_case["tool"],
                    test_case["arguments"],
                    concurrent_levels=[1, 5, 10, 20]
                )
                
                comprehensive_results[test_case["tool"]] = {
                    "description": test_case["description"],
                    "results": tool_results
                }
                
            except Exception as e:
                logger.error(f"Failed to test {test_case['tool']}: {e}")
                comprehensive_results[test_case["tool"]] = {
                    "description": test_case["description"],
                    "error": str(e)
                }
        
        return comprehensive_results
    
    def generate_report(self, results: Dict[str, Any]) -> str:
        """Generate load test report."""
        report = []
        report.append("=" * 80)
        report.append("DS Product API MCP Server Load Test Report")
        report.append("=" * 80)
        report.append("")
        
        # Health endpoint
        if "health_endpoint" in results:
            health = results["health_endpoint"]
            report.append("Health Endpoint:")
            report.append(f"  Success: {health['success']}")
            report.append(f"  Response Time: {health['response_time']:.3f}s")
            report.append(f"  Status Code: {health.get('status_code', 'N/A')}")
            report.append("")
        
        # Tool results
        for tool_name, tool_data in results.items():
            if tool_name == "health_endpoint":
                continue
            
            if "error" in tool_data:
                report.append(f"{tool_name}:")
                report.append(f"  Error: {tool_data['error']}")
                report.append("")
                continue
            
            report.append(f"{tool_name} ({tool_data['description']}):")
            
            if "results" in tool_data:
                for concurrent_level, metrics in tool_data["results"].items():
                    report.append(f"  Concurrent {concurrent_level}:")
                    report.append(f"    Success Rate: {metrics['success_rate']:.1f}%")
                    report.append(f"    Avg Response Time: {metrics['avg_response_time']:.3f}s")
                    report.append(f"    P95 Response Time: {metrics['p95_response_time']:.3f}s")
                    report.append(f"    P99 Response Time: {metrics['p99_response_time']:.3f}s")
                    report.append(f"    Min Response Time: {metrics['min_response_time']:.3f}s")
                    report.append(f"    Max Response Time: {metrics['max_response_time']:.3f}s")
                    report.append("")
        
        # Summary
        report.append("Summary:")
        report.append("-" * 40)
        
        all_tools_healthy = True
        for tool_name, tool_data in results.items():
            if tool_name == "health_endpoint":
                continue
            
            if "error" in tool_data or not tool_data.get("results"):
                all_tools_healthy = False
                break
        
        if all_tools_healthy:
            report.append("✅ All tools passed load testing")
        else:
            report.append("❌ Some tools failed load testing")
        
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)

async def main():
    """Main function."""
    logger.info("Starting DS Product API MCP Server Load Test")
    
    # Check if server is running
    tester = DSProductAPILoadTester()
    
    # Test health endpoint first
    health_result = await tester.test_health_endpoint()
    
    if not health_result["success"]:
        logger.error("Server is not running or not accessible")
        logger.error(f"Health check failed: {health_result}")
        return
    
    logger.info("Server is running, starting load tests")
    
    # Run comprehensive load test
    results = await tester.run_comprehensive_load_test()
    
    # Generate and print report
    report = tester.generate_report(results)
    print(report)
    
    # Save results to file
    with open("ds_product_api_load_test_results.json", "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    logger.info("Load test completed. Results saved to ds_product_api_load_test_results.json")

if __name__ == "__main__":
    asyncio.run(main())
