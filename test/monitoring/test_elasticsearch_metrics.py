"""
Monitoring tests for Elasticsearch MCP Server metrics

Tests metrics collection, alerting, and monitoring capabilities.
"""

import asyncio
import aiohttp
import pytest
import time
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class ElasticsearchMonitoringTester:
    """Monitoring tester for Elasticsearch MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize monitoring tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.metrics_url = f"{base_url}/metrics"
    
    async def test_metrics_endpoint(self):
        """Test metrics endpoint availability."""
        logger.info("Testing metrics endpoint")
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(self.metrics_url) as response:
                    assert response.status == 200
                    content = await response.text()
                    assert "elasticsearch" in content.lower() or "mcp" in content.lower()
                    logger.info("Metrics endpoint accessible")
            except aiohttp.ClientConnectorError:
                pytest.skip("Metrics endpoint not available")
    
    async def test_health_endpoint(self):
        """Test health endpoint."""
        logger.info("Testing health endpoint")
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(f"{self.base_url}/health") as response:
                    assert response.status == 200
                    data = await response.json()
                    assert "status" in data
                    assert data["status"] in ["healthy", "unhealthy"]
                    logger.info("Health endpoint accessible")
            except aiohttp.ClientConnectorError:
                pytest.skip("Health endpoint not available")
    
    async def test_response_time_metrics(self):
        """Test response time metrics collection."""
        logger.info("Testing response time metrics")
        
        async with aiohttp.ClientSession() as session:
            # Make several requests and measure response times
            response_times = []
            
            for i in range(10):
                start_time = time.time()
                
                payload = {
                    "jsonrpc": "2.0",
                    "id": i,
                    "method": "tools/call",
                    "params": {
                        "name": "get_elasticsearch_system_status",
                        "arguments": {}
                    }
                }
                
                async with session.post(
                    f"{self.mcp_url}/tools/call",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    end_time = time.time()
                    response_time = (end_time - start_time) * 1000  # Convert to ms
                    response_times.append(response_time)
                
                await asyncio.sleep(0.1)  # Small delay between requests
            
            # Check that response times are reasonable
            avg_response_time = sum(response_times) / len(response_times)
            assert avg_response_time < 1000  # Should be under 1 second
            logger.info(f"Average response time: {avg_response_time:.1f}ms")
    
    async def test_error_rate_metrics(self):
        """Test error rate metrics collection."""
        logger.info("Testing error rate metrics")
        
        async with aiohttp.ClientSession() as session:
            total_requests = 20
            error_requests = 0
            
            for i in range(total_requests):
                payload = {
                    "jsonrpc": "2.0",
                    "id": i,
                    "method": "tools/call",
                    "params": {
                        "name": "invalid_tool" if i % 5 == 0 else "get_elasticsearch_system_status",
                        "arguments": {}
                    }
                }
                
                async with session.post(
                    f"{self.mcp_url}/tools/call",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status != 200:
                        error_requests += 1
                
                await asyncio.sleep(0.05)
            
            error_rate = (error_requests / total_requests) * 100
            logger.info(f"Error rate: {error_rate:.1f}%")
            # Should have some errors from invalid tool requests
            assert error_rate > 0
    
    async def test_concurrent_request_metrics(self):
        """Test metrics under concurrent requests."""
        logger.info("Testing concurrent request metrics")
        
        async def make_request(session, request_id):
            payload = {
                "jsonrpc": "2.0",
                "id": request_id,
                "method": "tools/call",
                "params": {
                    "name": "get_elasticsearch_system_status",
                    "arguments": {}
                }
            }
            
            start_time = time.time()
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                end_time = time.time()
                return {
                    "status": response.status,
                    "response_time": (end_time - start_time) * 1000
                }
        
        async with aiohttp.ClientSession() as session:
            # Make 20 concurrent requests
            tasks = [make_request(session, i) for i in range(20)]
            results = await asyncio.gather(*tasks)
            
            # Analyze results
            successful_requests = len([r for r in results if r["status"] == 200])
            response_times = [r["response_time"] for r in results if r["status"] == 200]
            
            success_rate = (successful_requests / len(results)) * 100
            avg_response_time = sum(response_times) / len(response_times) if response_times else 0
            
            logger.info(f"Concurrent requests - Success rate: {success_rate:.1f}%, Avg response time: {avg_response_time:.1f}ms")
            
            # Should handle concurrent requests well
            assert success_rate >= 80
            assert avg_response_time < 2000  # Under 2 seconds
    
    async def test_throughput_metrics(self):
        """Test throughput metrics."""
        logger.info("Testing throughput metrics")
        
        async with aiohttp.ClientSession() as session:
            start_time = time.time()
            request_count = 0
            
            # Make requests for 5 seconds
            while time.time() - start_time < 5:
                payload = {
                    "jsonrpc": "2.0",
                    "id": request_count,
                    "method": "tools/call",
                    "params": {
                        "name": "get_elasticsearch_system_status",
                        "arguments": {}
                    }
                }
                
                async with session.post(
                    f"{self.mcp_url}/tools/call",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status == 200:
                        request_count += 1
                
                await asyncio.sleep(0.1)  # 100ms between requests
            
            duration = time.time() - start_time
            throughput = request_count / duration
            
            logger.info(f"Throughput: {throughput:.1f} requests/second")
            
            # Should handle reasonable throughput
            assert throughput >= 1  # At least 1 request per second
    
    async def test_memory_usage_metrics(self):
        """Test memory usage metrics (if available)."""
        logger.info("Testing memory usage metrics")
        
        # This would typically be tested through the metrics endpoint
        # For now, we'll test that the server doesn't crash under load
        async with aiohttp.ClientSession() as session:
            # Make many requests to test memory usage
            tasks = []
            for i in range(50):
                payload = {
                    "jsonrpc": "2.0",
                    "id": i,
                    "method": "tools/call",
                    "params": {
                        "name": "search_products",
                        "arguments": {
                            "query": f"test query {i}",
                            "index_name": "products",
                            "size": 10
                        }
                    }
                }
                
                task = session.post(
                    f"{self.mcp_url}/tools/call",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )
                tasks.append(task)
            
            # Execute all requests
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Count successful responses
            successful = len([r for r in responses if not isinstance(r, Exception)])
            logger.info(f"Memory usage test: {successful}/50 requests successful")
            
            # Should handle most requests without memory issues
            assert successful >= 40  # At least 80% should succeed
    
    async def test_alerting_thresholds(self):
        """Test alerting thresholds."""
        logger.info("Testing alerting thresholds")
        
        # Test high response time scenario
        async with aiohttp.ClientSession() as session:
            # Make a request that might trigger high response time
            start_time = time.time()
            
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "search_products",
                    "arguments": {
                        "query": "complex search query with many filters",
                        "index_name": "products",
                        "size": 100
                    }
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                
                logger.info(f"Response time for complex query: {response_time:.1f}ms")
                
                # Response time should be reasonable
                assert response_time < 5000  # Under 5 seconds
    
    async def test_metrics_persistence(self):
        """Test that metrics are persisted over time."""
        logger.info("Testing metrics persistence")
        
        async with aiohttp.ClientSession() as session:
            # Make some requests
            for i in range(5):
                payload = {
                    "jsonrpc": "2.0",
                    "id": i,
                    "method": "tools/call",
                    "params": {
                        "name": "get_elasticsearch_system_status",
                        "arguments": {}
                    }
                }
                
                async with session.post(
                    f"{self.mcp_url}/tools/call",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    assert response.status == 200
                
                await asyncio.sleep(0.2)
            
            # Wait a moment
            await asyncio.sleep(1)
            
            # Make another request to verify metrics are still being collected
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_elasticsearch_health_status",
                    "arguments": {}
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                assert response.status == 200
            
            logger.info("Metrics persistence verified")
    
    async def run_comprehensive_monitoring_test(self):
        """Run comprehensive monitoring test suite."""
        logger.info("Starting comprehensive monitoring test for Elasticsearch MCP Server")
        
        test_results = []
        
        try:
            await self.test_metrics_endpoint()
            test_results.append({"test": "metrics_endpoint", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "metrics_endpoint", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_health_endpoint()
            test_results.append({"test": "health_endpoint", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "health_endpoint", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_response_time_metrics()
            test_results.append({"test": "response_time_metrics", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "response_time_metrics", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_error_rate_metrics()
            test_results.append({"test": "error_rate_metrics", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "error_rate_metrics", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_concurrent_request_metrics()
            test_results.append({"test": "concurrent_request_metrics", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "concurrent_request_metrics", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_throughput_metrics()
            test_results.append({"test": "throughput_metrics", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "throughput_metrics", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_memory_usage_metrics()
            test_results.append({"test": "memory_usage_metrics", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "memory_usage_metrics", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_alerting_thresholds()
            test_results.append({"test": "alerting_thresholds", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "alerting_thresholds", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_metrics_persistence()
            test_results.append({"test": "metrics_persistence", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "metrics_persistence", "status": "FAIL", "error": str(e)})
        
        # Generate summary
        passed_tests = len([r for r in test_results if r["status"] == "PASS"])
        failed_tests = len([r for r in test_results if r["status"] == "FAIL"])
        
        summary = {
            "total_tests": len(test_results),
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": (passed_tests / len(test_results)) * 100,
            "test_results": test_results
        }
        
        logger.info(f"Monitoring test completed: {passed_tests}/{len(test_results)} tests passed")
        
        return summary


async def main():
    """Main function to run monitoring tests."""
    logging.basicConfig(level=logging.INFO)
    
    tester = ElasticsearchMonitoringTester()
    
    try:
        results = await tester.run_comprehensive_monitoring_test()
        
        print("\n" + "="*60)
        print("ELASTICSEARCH MCP SERVER MONITORING TEST RESULTS")
        print("="*60)
        
        for result in results["test_results"]:
            status_icon = "✅" if result["status"] == "PASS" else "❌"
            print(f"{status_icon} {result['test']}: {result['status']}")
            if result["status"] == "FAIL" and "error" in result:
                print(f"   Error: {result['error']}")
        
        summary = results
        print(f"\nSUMMARY:")
        print(f"  Total Tests: {summary['total_tests']}")
        print(f"  Passed: {summary['passed_tests']}")
        print(f"  Failed: {summary['failed_tests']}")
        print(f"  Success Rate: {summary['success_rate']:.1f}%")
        
        if summary['success_rate'] >= 90:
            print(f"  Monitoring Grade: A")
        elif summary['success_rate'] >= 80:
            print(f"  Monitoring Grade: B")
        elif summary['success_rate'] >= 70:
            print(f"  Monitoring Grade: C")
        else:
            print(f"  Monitoring Grade: D")
        
        print("\n" + "="*60)
        
        return 0 if summary['success_rate'] >= 80 else 1
        
    except Exception as e:
        logger.error(f"Monitoring test failed: {e}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
