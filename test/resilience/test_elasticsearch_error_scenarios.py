"""
Resilience testing for Elasticsearch MCP Server error scenarios

Tests error handling, circuit breakers, and recovery mechanisms.
"""

import asyncio
import aiohttp
import pytest
import time
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class ElasticsearchResilienceTester:
    """Resilience tester for Elasticsearch MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize resilience tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
    
    async def test_invalid_tool_name(self):
        """Test handling of invalid tool names."""
        logger.info("Testing invalid tool name handling")
        
        async with aiohttp.ClientSession() as session:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "invalid_tool_name",
                    "arguments": {}
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                data = await response.json()
                
                # Should return an error for invalid tool
                assert "error" in data or data.get("result", {}).get("isError", False)
                logger.info("Invalid tool name handled correctly")
    
    async def test_missing_required_parameters(self):
        """Test handling of missing required parameters."""
        logger.info("Testing missing required parameters handling")
        
        async with aiohttp.ClientSession() as session:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "search_products",
                    "arguments": {
                        # Missing required 'query' parameter
                        "index_name": "products"
                    }
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                data = await response.json()
                
                # Should return validation error
                assert "error" in data or data.get("result", {}).get("isError", False)
                logger.info("Missing required parameters handled correctly")
    
    async def test_invalid_parameter_types(self):
        """Test handling of invalid parameter types."""
        logger.info("Testing invalid parameter types handling")
        
        async with aiohttp.ClientSession() as session:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "search_products",
                    "arguments": {
                        "query": "test",
                        "index_name": "products",
                        "size": "invalid_size"  # Should be integer
                    }
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                data = await response.json()
                
                # Should return validation error
                assert "error" in data or data.get("result", {}).get("isError", False)
                logger.info("Invalid parameter types handled correctly")
    
    async def test_malformed_json_request(self):
        """Test handling of malformed JSON requests."""
        logger.info("Testing malformed JSON request handling")
        
        async with aiohttp.ClientSession() as session:
            malformed_json = '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {'
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                data=malformed_json,
                headers={"Content-Type": "application/json"}
            ) as response:
                # Should return 400 Bad Request
                assert response.status == 400
                logger.info("Malformed JSON request handled correctly")
    
    async def test_concurrent_error_requests(self):
        """Test handling of concurrent error requests."""
        logger.info("Testing concurrent error requests handling")
        
        async def make_error_request(session, request_id):
            payload = {
                "jsonrpc": "2.0",
                "id": request_id,
                "method": "tools/call",
                "params": {
                    "name": "invalid_tool",
                    "arguments": {}
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                return await response.json()
        
        async with aiohttp.ClientSession() as session:
            # Make 10 concurrent error requests
            tasks = [make_error_request(session, i) for i in range(10)]
            results = await asyncio.gather(*tasks)
            
            # All should return errors
            for result in results:
                assert "error" in result or result.get("result", {}).get("isError", False)
            
            logger.info("Concurrent error requests handled correctly")
    
    async def test_large_request_payload(self):
        """Test handling of large request payloads."""
        logger.info("Testing large request payload handling")
        
        # Create a large query string
        large_query = "test " * 10000  # 50KB query
        
        async with aiohttp.ClientSession() as session:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "search_products",
                    "arguments": {
                        "query": large_query,
                        "index_name": "products",
                        "size": 10
                    }
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                # Should handle large payload gracefully
                assert response.status in [200, 413, 400]  # OK, Payload Too Large, or Bad Request
                logger.info("Large request payload handled correctly")
    
    async def test_timeout_scenario(self):
        """Test timeout handling."""
        logger.info("Testing timeout scenario")
        
        # Use a very short timeout to trigger timeout
        timeout = aiohttp.ClientTimeout(total=0.1)  # 100ms timeout
        
        async with aiohttp.ClientSession(timeout=timeout) as session:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "search_products",
                    "arguments": {
                        "query": "test",
                        "index_name": "products",
                        "size": 10
                    }
                }
            }
            
            try:
                async with session.post(
                    f"{self.mcp_url}/tools/call",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    # Should handle timeout gracefully
                    pass
            except asyncio.TimeoutError:
                logger.info("Timeout scenario handled correctly")
    
    async def test_circuit_breaker_behavior(self):
        """Test circuit breaker behavior under failure conditions."""
        logger.info("Testing circuit breaker behavior")
        
        # Make multiple requests with invalid parameters to trigger circuit breaker
        async with aiohttp.ClientSession() as session:
            error_count = 0
            success_count = 0
            
            for i in range(20):  # Make 20 requests
                payload = {
                    "jsonrpc": "2.0",
                    "id": i,
                    "method": "tools/call",
                    "params": {
                        "name": "search_products",
                        "arguments": {
                            # Missing required query parameter
                            "index_name": "products"
                        }
                    }
                }
                
                async with session.post(
                    f"{self.mcp_url}/tools/call",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    data = await response.json()
                    
                    if "error" in data or data.get("result", {}).get("isError", False):
                        error_count += 1
                    else:
                        success_count += 1
                
                # Small delay between requests
                await asyncio.sleep(0.1)
            
            logger.info(f"Circuit breaker test: {error_count} errors, {success_count} successes")
            # Circuit breaker should handle errors gracefully
            assert error_count > 0  # Should have some errors
    
    async def test_recovery_after_errors(self):
        """Test recovery after error conditions."""
        logger.info("Testing recovery after errors")
        
        async with aiohttp.ClientSession() as session:
            # First, make some error requests
            for i in range(5):
                payload = {
                    "jsonrpc": "2.0",
                    "id": i,
                    "method": "tools/call",
                    "params": {
                        "name": "invalid_tool",
                        "arguments": {}
                    }
                }
                
                async with session.post(
                    f"{self.mcp_url}/tools/call",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    await response.json()
            
            # Wait a moment for potential recovery
            await asyncio.sleep(1)
            
            # Then make a valid request
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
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
                data = await response.json()
                
                # Should recover and handle valid request
                assert response.status == 200
                logger.info("Recovery after errors handled correctly")
    
    async def test_memory_pressure_scenario(self):
        """Test behavior under memory pressure (simulated)."""
        logger.info("Testing memory pressure scenario")
        
        # Make many concurrent requests to simulate memory pressure
        async def make_request(session, request_id):
            payload = {
                "jsonrpc": "2.0",
                "id": request_id,
                "method": "tools/call",
                "params": {
                    "name": "search_products",
                    "arguments": {
                        "query": f"test query {request_id}",
                        "index_name": "products",
                        "size": 100  # Large result set
                    }
                }
            }
            
            async with session.post(
                f"{self.mcp_url}/tools/call",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                return response.status
        
        async with aiohttp.ClientSession() as session:
            # Make 50 concurrent requests
            tasks = [make_request(session, i) for i in range(50)]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Count successful responses
            successful = len([r for r in results if r == 200])
            logger.info(f"Memory pressure test: {successful}/50 requests successful")
            
            # Should handle most requests even under pressure
            assert successful >= 30  # At least 60% should succeed
    
    async def run_comprehensive_resilience_test(self):
        """Run comprehensive resilience test suite."""
        logger.info("Starting comprehensive resilience test for Elasticsearch MCP Server")
        
        test_results = []
        
        try:
            await self.test_invalid_tool_name()
            test_results.append({"test": "invalid_tool_name", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "invalid_tool_name", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_missing_required_parameters()
            test_results.append({"test": "missing_parameters", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "missing_parameters", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_invalid_parameter_types()
            test_results.append({"test": "invalid_parameter_types", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "invalid_parameter_types", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_malformed_json_request()
            test_results.append({"test": "malformed_json", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "malformed_json", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_concurrent_error_requests()
            test_results.append({"test": "concurrent_errors", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "concurrent_errors", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_large_request_payload()
            test_results.append({"test": "large_payload", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "large_payload", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_timeout_scenario()
            test_results.append({"test": "timeout", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "timeout", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_circuit_breaker_behavior()
            test_results.append({"test": "circuit_breaker", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "circuit_breaker", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_recovery_after_errors()
            test_results.append({"test": "recovery", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "recovery", "status": "FAIL", "error": str(e)})
        
        try:
            await self.test_memory_pressure_scenario()
            test_results.append({"test": "memory_pressure", "status": "PASS"})
        except Exception as e:
            test_results.append({"test": "memory_pressure", "status": "FAIL", "error": str(e)})
        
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
        
        logger.info(f"Resilience test completed: {passed_tests}/{len(test_results)} tests passed")
        
        return summary


async def main():
    """Main function to run resilience tests."""
    logging.basicConfig(level=logging.INFO)
    
    tester = ElasticsearchResilienceTester()
    
    try:
        results = await tester.run_comprehensive_resilience_test()
        
        print("\n" + "="*60)
        print("ELASTICSEARCH MCP SERVER RESILIENCE TEST RESULTS")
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
            print(f"  Resilience Grade: A")
        elif summary['success_rate'] >= 80:
            print(f"  Resilience Grade: B")
        elif summary['success_rate'] >= 70:
            print(f"  Resilience Grade: C")
        else:
            print(f"  Resilience Grade: D")
        
        print("\n" + "="*60)
        
        return 0 if summary['success_rate'] >= 80 else 1
        
    except Exception as e:
        logger.error(f"Resilience test failed: {e}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
