"""
Customer Intelligence MCP Server Load Testing
Tests the Customer Intelligence MCP Server under load conditions.
"""

import asyncio
import json
import time
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

import httpx
import structlog

logger = structlog.get_logger(__name__)


class CustomerIntelligenceLoadTester:
    """Customer Intelligence MCP Server Load Tester."""
    
    def __init__(self, base_url: str = "http://localhost:8000", concurrent_users: int = 10):
        """Initialize the load tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.concurrent_users = concurrent_users
        self.results = []
        
    async def single_request(self, client: httpx.AsyncClient, test_case: dict) -> dict:
        """Execute a single request and measure performance."""
        start_time = time.time()
        
        try:
            response = await client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json=test_case
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            
            result = {
                "test_case": test_case["name"],
                "status_code": response.status_code,
                "response_time": response_time,
                "success": response.status_code == 200,
                "timestamp": start_time
            }
            
            return result
            
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            
            result = {
                "test_case": test_case["name"],
                "status_code": 0,
                "response_time": response_time,
                "success": False,
                "error": str(e),
                "timestamp": start_time
            }
            
            return result
    
    async def load_test_scenario(self, scenario_name: str, test_cases: list, duration_seconds: int = 60) -> dict:
        """Run a load test scenario."""
        logger.info(f"Starting load test scenario: {scenario_name}")
        
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        # Create HTTP client with connection pooling
        async with httpx.AsyncClient(
            limits=httpx.Limits(max_keepalive_connections=20, max_connections=100),
            timeout=httpx.Timeout(30.0)
        ) as client:
            
            # Run concurrent requests
            tasks = []
            request_count = 0
            
            while time.time() < end_time:
                # Create batch of concurrent requests
                batch_tasks = []
                for _ in range(self.concurrent_users):
                    if time.time() >= end_time:
                        break
                    
                    # Select random test case
                    test_case = test_cases[request_count % len(test_cases)]
                    task = self.single_request(client, test_case)
                    batch_tasks.append(task)
                    request_count += 1
                
                # Execute batch
                batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
                
                # Process results
                for result in batch_results:
                    if isinstance(result, Exception):
                        logger.error(f"Request failed with exception: {result}")
                    else:
                        self.results.append(result)
                
                # Small delay between batches
                await asyncio.sleep(0.1)
        
        # Calculate statistics
        scenario_results = [r for r in self.results if r.get("test_case") in [tc["name"] for tc in test_cases]]
        
        if scenario_results:
            response_times = [r["response_time"] for r in scenario_results]
            success_count = sum(1 for r in scenario_results if r["success"])
            total_requests = len(scenario_results)
            
            stats = {
                "scenario": scenario_name,
                "duration": duration_seconds,
                "total_requests": total_requests,
                "successful_requests": success_count,
                "failed_requests": total_requests - success_count,
                "success_rate": (success_count / total_requests) * 100 if total_requests > 0 else 0,
                "avg_response_time": sum(response_times) / len(response_times) if response_times else 0,
                "min_response_time": min(response_times) if response_times else 0,
                "max_response_time": max(response_times) if response_times else 0,
                "requests_per_second": total_requests / duration_seconds
            }
            
            # Calculate percentiles
            if response_times:
                sorted_times = sorted(response_times)
                n = len(sorted_times)
                stats["p50_response_time"] = sorted_times[int(n * 0.5)]
                stats["p95_response_time"] = sorted_times[int(n * 0.95)]
                stats["p99_response_time"] = sorted_times[int(n * 0.99)]
            else:
                stats["p50_response_time"] = 0
                stats["p95_response_time"] = 0
                stats["p99_response_time"] = 0
            
            logger.info(f"Load test scenario completed: {scenario_name}", **stats)
            return stats
        else:
            logger.error(f"No results for scenario: {scenario_name}")
            return {}
    
    async def test_customer_360_view_load(self) -> dict:
        """Test customer 360 view under load."""
        test_cases = [
            {
                "name": "get_customer_360_view",
                "arguments": {"customer_id": f"CUST-{i:05d}"}
            }
            for i in range(100)  # 100 different customer IDs
        ]
        
        return await self.load_test_scenario("Customer 360 View Load", test_cases, 30)
    
    async def test_sentiment_analysis_load(self) -> dict:
        """Test sentiment analysis under load."""
        test_cases = [
            {
                "name": "analyze_customer_sentiment",
                "arguments": {
                    "customer_id": f"CUST-{i:05d}",
                    "time_period": "30d"
                }
            }
            for i in range(100)
        ]
        
        return await self.load_test_scenario("Sentiment Analysis Load", test_cases, 30)
    
    async def test_customer_segmentation_load(self) -> dict:
        """Test customer segmentation under load."""
        test_cases = [
            {
                "name": "segment_customers",
                "arguments": {
                    "criteria": {
                        "lifetime_value": {"min": 1000},
                        "purchase_frequency": {"min": 3}
                    }
                }
            }
        ]
        
        return await self.load_test_scenario("Customer Segmentation Load", test_cases, 30)
    
    async def test_behavior_prediction_load(self) -> dict:
        """Test behavior prediction under load."""
        test_cases = [
            {
                "name": "predict_customer_behavior",
                "arguments": {
                    "customer_id": f"CUST-{i:05d}",
                    "prediction_types": ["next_purchase", "churn_risk"]
                }
            }
            for i in range(100)
        ]
        
        return await self.load_test_scenario("Behavior Prediction Load", test_cases, 30)
    
    async def test_support_automation_load(self) -> dict:
        """Test support automation under load."""
        test_cases = [
            {
                "name": "generate_support_tickets",
                "arguments": {
                    "customer_id": f"CUST-{i:05d}",
                    "issue_description": f"Test issue {i}"
                }
            }
            for i in range(100)
        ]
        
        return await self.load_test_scenario("Support Automation Load", test_cases, 30)
    
    async def test_mixed_workload(self) -> dict:
        """Test mixed workload with all tools."""
        test_cases = [
            {
                "name": "get_customer_360_view",
                "arguments": {"customer_id": f"CUST-{i:05d}"}
            },
            {
                "name": "analyze_customer_sentiment",
                "arguments": {
                    "customer_id": f"CUST-{i:05d}",
                    "time_period": "30d"
                }
            },
            {
                "name": "predict_customer_behavior",
                "arguments": {
                    "customer_id": f"CUST-{i:05d}",
                    "prediction_types": ["next_purchase"]
                }
            },
            {
                "name": "generate_support_tickets",
                "arguments": {
                    "customer_id": f"CUST-{i:05d}",
                    "issue_description": f"Mixed workload test {i}"
                }
            },
            {
                "name": "get_health_status",
                "arguments": {}
            }
        ]
        
        return await self.load_test_scenario("Mixed Workload", test_cases, 60)
    
    async def test_stress_conditions(self) -> dict:
        """Test under stress conditions."""
        logger.info("Starting stress test with high concurrency")
        
        # Increase concurrency for stress test
        original_concurrency = self.concurrent_users
        self.concurrent_users = 50
        
        test_cases = [
            {
                "name": "get_customer_360_view",
                "arguments": {"customer_id": f"CUST-{i:05d}"}
            }
            for i in range(1000)  # More test cases
        ]
        
        result = await self.load_test_scenario("Stress Test", test_cases, 120)
        
        # Restore original concurrency
        self.concurrent_users = original_concurrency
        
        return result
    
    async def run_all_load_tests(self) -> bool:
        """Run all load tests."""
        logger.info("Starting Customer Intelligence Load Tests")
        
        tests = [
            self.test_customer_360_view_load,
            self.test_sentiment_analysis_load,
            self.test_customer_segmentation_load,
            self.test_behavior_prediction_load,
            self.test_support_automation_load,
            self.test_mixed_workload,
            self.test_stress_conditions,
        ]
        
        all_results = []
        
        for test in tests:
            try:
                result = await test()
                if result:
                    all_results.append(result)
            except Exception as e:
                logger.error(f"Load test {test.__name__} failed", error=str(e))
        
        # Analyze overall results
        if all_results:
            total_requests = sum(r.get("total_requests", 0) for r in all_results)
            total_successful = sum(r.get("successful_requests", 0) for r in all_results)
            avg_response_times = [r.get("avg_response_time", 0) for r in all_results if r.get("avg_response_time", 0) > 0]
            
            overall_stats = {
                "total_requests": total_requests,
                "total_successful": total_successful,
                "overall_success_rate": (total_successful / total_requests) * 100 if total_requests > 0 else 0,
                "avg_response_time": sum(avg_response_times) / len(avg_response_times) if avg_response_times else 0,
                "scenarios_tested": len(all_results)
            }
            
            logger.info("Load Test Summary", **overall_stats)
            
            # Check performance thresholds
            performance_ok = True
            
            for result in all_results:
                if result.get("avg_response_time", 0) > 1.0:  # 1 second threshold
                    logger.warning(f"Slow response time in {result['scenario']}: {result['avg_response_time']:.2f}s")
                    performance_ok = False
                
                if result.get("success_rate", 0) < 95:  # 95% success rate threshold
                    logger.warning(f"Low success rate in {result['scenario']}: {result['success_rate']:.1f}%")
                    performance_ok = False
            
            if performance_ok:
                logger.info("🎉 All load tests passed performance thresholds!")
                return True
            else:
                logger.error("❌ Some load tests failed performance thresholds")
                return False
        else:
            logger.error("❌ No load test results generated")
            return False
    
    async def close(self):
        """Clean up resources."""
        pass


async def main():
    """Main entry point."""
    print("🚀 Customer Intelligence MCP Server Load Testing")
    print("=" * 60)
    
    tester = CustomerIntelligenceLoadTester(concurrent_users=10)
    
    try:
        success = await tester.run_all_load_tests()
        
        if success:
            print("\n🎉 All load tests passed! Server performance is within acceptable limits.")
            sys.exit(0)
        else:
            print("\n❌ Some load tests failed. Please check the logs for performance issues.")
            sys.exit(1)
    finally:
        await tester.close()


if __name__ == "__main__":
    asyncio.run(main())
