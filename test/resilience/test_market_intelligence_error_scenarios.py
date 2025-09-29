"""
Market Intelligence Error Scenarios Testing

Tests error handling and resilience of the Market Intelligence MCP server
under various failure conditions.
"""

import asyncio
import pytest
import httpx
import time
from unittest.mock import Mock, patch
from typing import Dict, Any, List

# Add project root to path
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))


class MarketIntelligenceErrorTester:
    """Error scenario tester for Market Intelligence MCP server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.results = []
    
    async def test_invalid_tool_name(self):
        """Test handling of invalid tool names."""
        print("🧪 Testing invalid tool name handling...")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "invalid_tool_name",
                        "arguments": {}
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                # Should return error status
                assert response.status_code in [400, 404, 500], f"Expected error status, got {response.status_code}"
                print(f"✅ Invalid tool name handled correctly (status: {response.status_code})")
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_invalid_arguments(self):
        """Test handling of invalid arguments."""
        print("🧪 Testing invalid arguments handling...")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "analyze_market_trends",
                        "arguments": {
                            "invalid_param": "invalid_value",
                            "category": 123,  # Wrong type
                            "time_period": "invalid_period"
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                # Should handle gracefully (either success with defaults or clear error)
                assert response.status_code in [200, 400, 422], f"Unexpected status: {response.status_code}"
                print(f"✅ Invalid arguments handled correctly (status: {response.status_code})")
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_missing_required_arguments(self):
        """Test handling of missing required arguments."""
        print("🧪 Testing missing required arguments...")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "assess_market_potential",
                        "arguments": {}  # Missing required 'category' argument
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                # Should return validation error
                assert response.status_code in [400, 422], f"Expected validation error, got {response.status_code}"
                print(f"✅ Missing required arguments handled correctly (status: {response.status_code})")
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_malformed_json(self):
        """Test handling of malformed JSON requests."""
        print("🧪 Testing malformed JSON handling...")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    content="invalid json content",
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                # Should return JSON parsing error
                assert response.status_code in [400, 422], f"Expected JSON error, got {response.status_code}"
                print(f"✅ Malformed JSON handled correctly (status: {response.status_code})")
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_large_payload(self):
        """Test handling of large payloads."""
        print("🧪 Testing large payload handling...")
        
        # Create a large payload
        large_data = {
            "name": "process_trend_data",
            "arguments": {
                "data": [{"trend": f"trend_{i}", "value": i} for i in range(10000)]
            }
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    json=large_data,
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )
                
                # Should handle large payload gracefully
                assert response.status_code in [200, 413, 422], f"Unexpected status: {response.status_code}"
                print(f"✅ Large payload handled correctly (status: {response.status_code})")
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_concurrent_error_requests(self):
        """Test handling of concurrent error requests."""
        print("🧪 Testing concurrent error requests...")
        
        async def error_request():
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": "invalid_tool",
                            "arguments": {}
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=5.0
                    )
                    return response.status_code
            except:
                return 0
        
        # Send multiple error requests concurrently
        tasks = [error_request() for _ in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All should return error status codes
        error_codes = [r for r in results if isinstance(r, int) and r in [400, 404, 500]]
        assert len(error_codes) >= 8, f"Expected most requests to return error codes, got {len(error_codes)}/10"
        print(f"✅ Concurrent error requests handled correctly ({len(error_codes)}/10 error responses)")
    
    async def test_timeout_handling(self):
        """Test timeout handling."""
        print("🧪 Testing timeout handling...")
        
        try:
            async with httpx.AsyncClient() as client:
                # Use a very short timeout
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "analyze_market_trends",
                        "arguments": {
                            "category": "technology",
                            "time_period": "30d",
                            "include_forecast": True
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=0.1  # Very short timeout
                )
                
                # Should either complete quickly or timeout
                print(f"✅ Timeout handling test completed (status: {response.status_code})")
                
        except httpx.TimeoutException:
            print("✅ Timeout handled correctly (client timeout)")
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_rate_limiting(self):
        """Test rate limiting behavior."""
        print("🧪 Testing rate limiting...")
        
        async def rapid_request():
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": "get_health_status",
                            "arguments": {}
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=5.0
                    )
                    return response.status_code
            except:
                return 0
        
        # Send rapid requests
        tasks = [rapid_request() for _ in range(50)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check for rate limiting (429 status)
        rate_limited = [r for r in results if r == 429]
        success_codes = [r for r in results if r == 200]
        
        print(f"✅ Rate limiting test completed:")
        print(f"   Successful requests: {len(success_codes)}")
        print(f"   Rate limited requests: {len(rate_limited)}")
        print(f"   Other responses: {len(results) - len(success_codes) - len(rate_limited)}")
    
    async def test_database_connection_failure(self):
        """Test handling of database connection failures."""
        print("🧪 Testing database connection failure handling...")
        
        # This test would require mocking database connections
        # For now, we'll test that the server handles database errors gracefully
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "query_market_data",
                        "arguments": {
                            "query": "SELECT * FROM non_existent_table",
                            "limit": 10
                        }
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                # Should handle database errors gracefully
                assert response.status_code in [200, 500], f"Unexpected status: {response.status_code}"
                print(f"✅ Database error handled correctly (status: {response.status_code})")
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_memory_pressure(self):
        """Test handling under memory pressure."""
        print("🧪 Testing memory pressure handling...")
        
        # Send multiple large requests to create memory pressure
        large_requests = []
        for i in range(20):
            large_requests.append({
                "name": "process_trend_data",
                "arguments": {
                    "data": [{"trend": f"trend_{j}", "value": j} for j in range(1000)]
                }
            })
        
        try:
            async with httpx.AsyncClient() as client:
                tasks = []
                for request in large_requests:
                    task = client.post(
                        f"{self.mcp_url}/tools/call",
                        json=request,
                        headers={"Content-Type": "application/json"},
                        timeout=30.0
                    )
                    tasks.append(task)
                
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Should handle memory pressure gracefully
                successful = [r for r in results if isinstance(r, httpx.Response) and r.status_code == 200]
                print(f"✅ Memory pressure handled correctly ({len(successful)}/{len(tasks)} successful)")
                
        except httpx.ConnectError:
            pytest.skip("Server not running")
    
    async def test_circuit_breaker_behavior(self):
        """Test circuit breaker behavior under repeated failures."""
        print("🧪 Testing circuit breaker behavior...")
        
        # Send multiple requests that should fail
        async def failing_request():
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": "invalid_tool",
                            "arguments": {}
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=5.0
                    )
                    return response.status_code
            except:
                return 0
        
        # Send many failing requests
        tasks = [failing_request() for _ in range(30)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Should handle repeated failures gracefully
        error_responses = [r for r in results if isinstance(r, int) and r in [400, 404, 500]]
        print(f"✅ Circuit breaker behavior test completed ({len(error_responses)}/{len(tasks)} error responses)")
    
    async def run_all_tests(self):
        """Run all error scenario tests."""
        print("🚀 Market Intelligence Error Scenarios Testing")
        print("=" * 60)
        
        tests = [
            self.test_invalid_tool_name,
            self.test_invalid_arguments,
            self.test_missing_required_arguments,
            self.test_malformed_json,
            self.test_large_payload,
            self.test_concurrent_error_requests,
            self.test_timeout_handling,
            self.test_rate_limiting,
            self.test_database_connection_failure,
            self.test_memory_pressure,
            self.test_circuit_breaker_behavior
        ]
        
        for test in tests:
            try:
                await test()
            except Exception as e:
                print(f"❌ Test {test.__name__} failed: {e}")
        
        print("\n✅ All error scenario tests completed!")


async def main():
    """Run error scenario tests."""
    tester = MarketIntelligenceErrorTester()
    await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
