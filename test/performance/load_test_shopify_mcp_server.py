"""
Load testing for Shopify MCP Server
"""

import asyncio
import time
import statistics
import httpx
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any
import json

class ShopifyMCPLoadTester:
    """Load tester for Shopify MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8001/mcp", max_workers: int = 10):
        """Initialize load tester."""
        self.base_url = base_url
        self.max_workers = max_workers
        self.results = []
    
    async def test_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Test a single tool call."""
        start_time = time.time()
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/tools/{tool_name}",
                    json={"arguments": arguments}
                )
                
                end_time = time.time()
                response_time = (end_time - start_time) * 1000  # Convert to milliseconds
                
                return {
                    "tool_name": tool_name,
                    "status_code": response.status_code,
                    "response_time_ms": response_time,
                    "success": response.status_code == 200,
                    "error": None if response.status_code == 200 else response.text
                }
                
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            return {
                "tool_name": tool_name,
                "status_code": 0,
                "response_time_ms": response_time,
                "success": False,
                "error": str(e)
            }
    
    async def run_concurrent_tests(self, tool_name: str, arguments: Dict[str, Any], num_requests: int) -> List[Dict[str, Any]]:
        """Run concurrent tests for a tool."""
        tasks = [self.test_tool(tool_name, arguments) for _ in range(num_requests)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and convert to proper format
        valid_results = []
        for result in results:
            if isinstance(result, dict):
                valid_results.append(result)
            else:
                valid_results.append({
                    "tool_name": tool_name,
                    "status_code": 0,
                    "response_time_ms": 0,
                    "success": False,
                    "error": str(result)
                })
        
        return valid_results
    
    def calculate_metrics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate performance metrics from results."""
        if not results:
            return {}
        
        response_times = [r["response_time_ms"] for r in results if r["response_time_ms"] > 0]
        success_count = sum(1 for r in results if r["success"])
        total_count = len(results)
        
        if not response_times:
            return {
                "total_requests": total_count,
                "successful_requests": success_count,
                "success_rate": 0.0,
                "avg_response_time_ms": 0,
                "min_response_time_ms": 0,
                "max_response_time_ms": 0,
                "p50_response_time_ms": 0,
                "p95_response_time_ms": 0,
                "p99_response_time_ms": 0
            }
        
        return {
            "total_requests": total_count,
            "successful_requests": success_count,
            "success_rate": success_count / total_count,
            "avg_response_time_ms": statistics.mean(response_times),
            "min_response_time_ms": min(response_times),
            "max_response_time_ms": max(response_times),
            "p50_response_time_ms": statistics.median(response_times),
            "p95_response_time_ms": sorted(response_times)[int(len(response_times) * 0.95)],
            "p99_response_time_ms": sorted(response_times)[int(len(response_times) * 0.99)]
        }
    
    async def test_product_management_tools(self, num_requests: int = 50) -> Dict[str, Any]:
        """Test product management tools under load."""
        print(f"Testing product management tools with {num_requests} requests...")
        
        # Test create_shopify_product
        create_results = await self.run_concurrent_tests(
            "create_shopify_product",
            {
                "store_id": "test-store-id",
                "product_data": {
                    "title": f"Load Test Product {int(time.time())}",
                    "price": "19.99",
                    "description": "Load test product"
                }
            },
            num_requests
        )
        
        # Test get_shopify_product
        get_results = await self.run_concurrent_tests(
            "get_shopify_product",
            {
                "store_id": "test-store-id",
                "product_id": 12345
            },
            num_requests
        )
        
        # Test update_shopify_product
        update_results = await self.run_concurrent_tests(
            "update_shopify_product",
            {
                "store_id": "test-store-id",
                "product_id": 12345,
                "product_data": {
                    "title": "Updated Load Test Product"
                }
            },
            num_requests
        )
        
        return {
            "create_product": self.calculate_metrics(create_results),
            "get_product": self.calculate_metrics(get_results),
            "update_product": self.calculate_metrics(update_results)
        }
    
    async def test_order_processing_tools(self, num_requests: int = 50) -> Dict[str, Any]:
        """Test order processing tools under load."""
        print(f"Testing order processing tools with {num_requests} requests...")
        
        # Test process_shopify_orders
        order_results = await self.run_concurrent_tests(
            "process_shopify_orders",
            {
                "store_id": "test-store-id",
                "order_id": 1001,
                "order_data": {
                    "status": "fulfilled",
                    "tracking_number": "TRACK123456"
                },
                "operation": "update"
            },
            num_requests
        )
        
        return {
            "process_orders": self.calculate_metrics(order_results)
        }
    
    async def test_customer_management_tools(self, num_requests: int = 50) -> Dict[str, Any]:
        """Test customer management tools under load."""
        print(f"Testing customer management tools with {num_requests} requests...")
        
        # Test manage_shopify_customers
        customer_results = await self.run_concurrent_tests(
            "manage_shopify_customers",
            {
                "store_id": "test-store-id",
                "customer_data": {
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": f"john.doe.{int(time.time())}@example.com"
                },
                "operation": "create"
            },
            num_requests
        )
        
        return {
            "manage_customers": self.calculate_metrics(customer_results)
        }
    
    async def test_inventory_management_tools(self, num_requests: int = 50) -> Dict[str, Any]:
        """Test inventory management tools under load."""
        print(f"Testing inventory management tools with {num_requests} requests...")
        
        # Test sync_shopify_inventory
        inventory_results = await self.run_concurrent_tests(
            "sync_shopify_inventory",
            {
                "store_id": "test-store-id",
                "inventory_data": {
                    "product_ids": [12345, 67890]
                }
            },
            num_requests
        )
        
        return {
            "sync_inventory": self.calculate_metrics(inventory_results)
        }
    
    async def test_webhook_management_tools(self, num_requests: int = 50) -> Dict[str, Any]:
        """Test webhook management tools under load."""
        print(f"Testing webhook management tools with {num_requests} requests...")
        
        # Test setup_shopify_webhooks
        webhook_results = await self.run_concurrent_tests(
            "setup_shopify_webhooks",
            {
                "store_id": "test-store-id",
                "webhook_data": {
                    "topic": "orders/create",
                    "address": "https://example.com/webhook",
                    "format": "json"
                },
                "operation": "create"
            },
            num_requests
        )
        
        return {
            "setup_webhooks": self.calculate_metrics(webhook_results)
        }
    
    async def test_analytics_tools(self, num_requests: int = 50) -> Dict[str, Any]:
        """Test analytics tools under load."""
        print(f"Testing analytics tools with {num_requests} requests...")
        
        # Test process_shopify_analytics
        analytics_results = await self.run_concurrent_tests(
            "process_shopify_analytics",
            {
                "analysis_type": "sales_trends",
                "store_id": "test-store-id",
                "start_date": "2024-01-01",
                "end_date": "2024-01-31",
                "include_forecast": True
            },
            num_requests
        )
        
        # Test sync_shopify_metrics
        metrics_results = await self.run_concurrent_tests(
            "sync_shopify_metrics",
            {
                "store_id": "test-store-id",
                "start_date": "2024-01-01",
                "end_date": "2024-01-31",
                "metric_types": ["sales", "orders"],
                "aggregation_level": "daily"
            },
            num_requests
        )
        
        return {
            "process_analytics": self.calculate_metrics(analytics_results),
            "sync_metrics": self.calculate_metrics(metrics_results)
        }
    
    async def test_monitoring_tools(self, num_requests: int = 50) -> Dict[str, Any]:
        """Test monitoring tools under load."""
        print(f"Testing monitoring tools with {num_requests} requests...")
        
        # Test get_shopify_health_status
        health_results = await self.run_concurrent_tests(
            "get_shopify_health_status",
            {},
            num_requests
        )
        
        # Test get_shopify_performance_metrics
        performance_results = await self.run_concurrent_tests(
            "get_shopify_performance_metrics",
            {},
            num_requests
        )
        
        # Test get_shopify_system_status
        system_results = await self.run_concurrent_tests(
            "get_shopify_system_status",
            {},
            num_requests
        )
        
        return {
            "health_status": self.calculate_metrics(health_results),
            "performance_metrics": self.calculate_metrics(performance_results),
            "system_status": self.calculate_metrics(system_results)
        }
    
    async def run_comprehensive_load_test(self, num_requests: int = 50) -> Dict[str, Any]:
        """Run comprehensive load test on all tools."""
        print(f"Running comprehensive load test with {num_requests} requests per tool...")
        
        start_time = time.time()
        
        # Run all test categories concurrently
        results = await asyncio.gather(
            self.test_product_management_tools(num_requests),
            self.test_order_processing_tools(num_requests),
            self.test_customer_management_tools(num_requests),
            self.test_inventory_management_tools(num_requests),
            self.test_webhook_management_tools(num_requests),
            self.test_analytics_tools(num_requests),
            self.test_monitoring_tools(num_requests)
        )
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Combine results
        comprehensive_results = {
            "product_management": results[0],
            "order_processing": results[1],
            "customer_management": results[2],
            "inventory_management": results[3],
            "webhook_management": results[4],
            "analytics": results[5],
            "monitoring": results[6],
            "test_summary": {
                "total_test_time_seconds": total_time,
                "requests_per_second": (num_requests * 7) / total_time,
                "total_requests": num_requests * 7
            }
        }
        
        return comprehensive_results
    
    def print_results(self, results: Dict[str, Any]):
        """Print load test results in a formatted way."""
        print("\n" + "="*80)
        print("SHOPIFY MCP SERVER LOAD TEST RESULTS")
        print("="*80)
        
        for category, category_results in results.items():
            if category == "test_summary":
                continue
                
            print(f"\n{category.upper().replace('_', ' ')}")
            print("-" * 40)
            
            for tool_name, metrics in category_results.items():
                print(f"\n{tool_name}:")
                print(f"  Total Requests: {metrics['total_requests']}")
                print(f"  Successful: {metrics['successful_requests']}")
                print(f"  Success Rate: {metrics['success_rate']:.2%}")
                print(f"  Avg Response Time: {metrics['avg_response_time_ms']:.2f}ms")
                print(f"  Min Response Time: {metrics['min_response_time_ms']:.2f}ms")
                print(f"  Max Response Time: {metrics['max_response_time_ms']:.2f}ms")
                print(f"  P50 Response Time: {metrics['p50_response_time_ms']:.2f}ms")
                print(f"  P95 Response Time: {metrics['p95_response_time_ms']:.2f}ms")
                print(f"  P99 Response Time: {metrics['p99_response_time_ms']:.2f}ms")
        
        # Print test summary
        if "test_summary" in results:
            summary = results["test_summary"]
            print(f"\nTEST SUMMARY")
            print("-" * 40)
            print(f"Total Test Time: {summary['total_test_time_seconds']:.2f} seconds")
            print(f"Requests Per Second: {summary['requests_per_second']:.2f}")
            print(f"Total Requests: {summary['total_requests']}")
        
        print("\n" + "="*80)

async def main():
    """Main function to run load tests."""
    tester = ShopifyMCPLoadTester()
    
    try:
        # Test server connectivity first
        print("Testing server connectivity...")
        health_result = await tester.test_tool("get_shopify_health_status", {})
        
        if not health_result["success"]:
            print(f"❌ Server not accessible: {health_result['error']}")
            print("Please ensure the Shopify MCP Server is running on port 8001")
            return
        
        print("✅ Server is accessible")
        
        # Run load tests with different request counts
        test_scenarios = [
            {"requests": 10, "name": "Light Load"},
            {"requests": 50, "name": "Medium Load"},
            {"requests": 100, "name": "Heavy Load"}
        ]
        
        for scenario in test_scenarios:
            print(f"\n🚀 Running {scenario['name']} Test ({scenario['requests']} requests per tool)...")
            results = await tester.run_comprehensive_load_test(scenario['requests'])
            tester.print_results(results)
            
            # Check if performance meets requirements
            all_metrics = []
            for category_results in results.values():
                if isinstance(category_results, dict):
                    for tool_metrics in category_results.values():
                        if isinstance(tool_metrics, dict) and 'avg_response_time_ms' in tool_metrics:
                            all_metrics.append(tool_metrics['avg_response_time_ms'])
            
            if all_metrics:
                avg_response_time = statistics.mean(all_metrics)
                print(f"\n📊 Performance Analysis:")
                print(f"   Average Response Time: {avg_response_time:.2f}ms")
                
                if avg_response_time < 100:
                    print("   ✅ Performance target met (< 100ms)")
                else:
                    print("   ⚠️  Performance target not met (> 100ms)")
                
                if avg_response_time < 200:
                    print("   ✅ Acceptable performance (< 200ms)")
                else:
                    print("   ❌ Performance needs improvement (> 200ms)")
    
    except Exception as e:
        print(f"❌ Load test failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
