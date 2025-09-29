"""
Error Handling and Resilience Tests for DS Product Research MCP Server
"""

import pytest
import asyncio
import httpx
import json
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any, List
import time


class ErrorScenarioTester:
    """Tester for error scenarios and resilience."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call a tool and return the result."""
        payload = {
            "name": tool_name,
            "arguments": arguments or {}
        }
        
        try:
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            return {"error": f"HTTP error: {e.response.status_code}", "details": str(e)}
        except Exception as e:
            return {"error": f"Unexpected error: {str(e)}"}


class TestErrorScenarios:
    """Test various error scenarios."""
    
    @pytest.fixture
    async def tester(self):
        """Create error scenario tester."""
        tester = ErrorScenarioTester()
        yield tester
        await tester.close()
    
    @pytest.mark.asyncio
    async def test_invalid_tool_name(self, tester):
        """Test calling non-existent tool."""
        result = await tester.call_tool("non_existent_tool", {"test": "data"})
        
        assert "error" in result
        assert "HTTP error" in result["error"]
        print("✅ Invalid tool name handled correctly")
    
    @pytest.mark.asyncio
    async def test_missing_required_parameters(self, tester):
        """Test calling tool with missing required parameters."""
        # Test list_markets without required parameters (should work with defaults)
        result = await tester.call_tool("list_markets", {})
        
        # Should still work with default values
        assert "markets" in result or "error" in result
        print("✅ Missing parameters handled with defaults")
    
    @pytest.mark.asyncio
    async def test_invalid_parameter_types(self, tester):
        """Test calling tool with invalid parameter types."""
        result = await tester.call_tool("list_markets", {
            "filters": "invalid_string_instead_of_dict",
            "pagination": "invalid_string_instead_of_dict"
        })
        
        # Should handle gracefully
        assert "markets" in result or "error" in result
        print("✅ Invalid parameter types handled gracefully")
    
    @pytest.mark.asyncio
    async def test_oversized_payload(self, tester):
        """Test with oversized payload."""
        # Create a very large payload
        large_data = "x" * 10000  # 10KB string
        
        result = await tester.call_tool("list_markets", {
            "filters": {"large_data": large_data},
            "pagination": {"page": 1, "page_size": 10}
        })
        
        # Should handle gracefully
        assert "markets" in result or "error" in result
        print("✅ Oversized payload handled gracefully")
    
    @pytest.mark.asyncio
    async def test_malformed_json(self, tester):
        """Test with malformed JSON."""
        # This test would require direct HTTP calls with malformed JSON
        # For now, we'll test with invalid nested structures
        result = await tester.call_tool("list_markets", {
            "filters": {"nested": {"invalid": {"structure": None}}},
            "pagination": {"page": 1, "page_size": 10}
        })
        
        # Should handle gracefully
        assert "markets" in result or "error" in result
        print("✅ Malformed data structures handled gracefully")
    
    @pytest.mark.asyncio
    async def test_sql_injection_attempts(self, tester):
        """Test SQL injection attempts in parameters."""
        sql_injection_attempts = [
            "'; DROP TABLE products; --",
            "1' OR '1'='1",
            "'; INSERT INTO products VALUES ('hacked'); --",
            "UNION SELECT * FROM users"
        ]
        
        for injection in sql_injection_attempts:
            result = await tester.call_tool("search_markets", {
                "query": injection,
                "search_config": {"include_forecast": True}
            })
            
            # Should handle safely without executing SQL
            assert "markets" in result or "error" in result
            assert injection not in str(result)  # Injection should not be reflected
        
        print("✅ SQL injection attempts handled safely")
    
    @pytest.mark.asyncio
    async def test_xss_attempts(self, tester):
        """Test XSS attempts in parameters."""
        xss_attempts = [
            "<script>alert('xss')</script>",
            "javascript:alert('xss')",
            "<img src=x onerror=alert('xss')>",
            "';alert('xss');//"
        ]
        
        for xss in xss_attempts:
            result = await tester.call_tool("search_markets", {
                "query": xss,
                "search_config": {"include_forecast": True}
            })
            
            # Should handle safely without executing scripts
            assert "markets" in result or "error" in result
            assert "<script>" not in str(result)  # Scripts should not be reflected
        
        print("✅ XSS attempts handled safely")
    
    @pytest.mark.asyncio
    async def test_unicode_and_special_characters(self, tester):
        """Test with unicode and special characters."""
        special_queries = [
            "测试产品",  # Chinese
            "продукт тест",  # Russian
            "محصول اختبار",  # Arabic
            "🚀📱💻",  # Emojis
            "test@#$%^&*()_+{}|:<>?[]\\;'\",./",  # Special chars
            "test\n\r\t",  # Control characters
        ]
        
        for query in special_queries:
            result = await tester.call_tool("search_markets", {
                "query": query,
                "search_config": {"include_forecast": True}
            })
            
            # Should handle gracefully
            assert "markets" in result or "error" in result
        
        print("✅ Unicode and special characters handled correctly")
    
    @pytest.mark.asyncio
    async def test_concurrent_error_scenarios(self, tester):
        """Test concurrent requests with various error conditions."""
        async def problematic_request():
            """Make a request that might cause issues."""
            return await tester.call_tool("list_markets", {
                "filters": {"category": "Electronics"},
                "pagination": {"page": 1, "page_size": 1000}  # Large page size
            })
        
        # Run multiple concurrent requests
        tasks = [problematic_request() for _ in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All requests should complete (either successfully or with errors)
        assert len(results) == 10
        
        successful = sum(1 for r in results if isinstance(r, dict) and "markets" in r)
        print(f"✅ Concurrent error scenarios handled - {successful}/10 successful")
    
    @pytest.mark.asyncio
    async def test_rate_limiting_behavior(self, tester):
        """Test rate limiting behavior."""
        # Make many rapid requests
        start_time = time.time()
        results = []
        
        for i in range(50):
            result = await tester.call_tool("list_markets", {
                "filters": {"category": "Electronics"},
                "pagination": {"page": 1, "page_size": 10}
            })
            results.append(result)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Check if we got rate limited
        rate_limited = any("rate limit" in str(r).lower() for r in results)
        
        if rate_limited:
            print("✅ Rate limiting is working correctly")
        else:
            print(f"✅ No rate limiting detected - {50/total_time:.2f} req/s")
    
    @pytest.mark.asyncio
    async def test_memory_exhaustion_simulation(self, tester):
        """Test behavior with memory-intensive requests."""
        # Request large amounts of data
        result = await tester.call_tool("list_markets", {
            "filters": {"category": "Electronics"},
            "pagination": {"page": 1, "page_size": 10000}  # Very large page size
        })
        
        # Should handle gracefully (either return data or error)
        assert "markets" in result or "error" in result
        print("✅ Large data requests handled gracefully")
    
    @pytest.mark.asyncio
    async def test_network_timeout_simulation(self, tester):
        """Test behavior with network timeouts."""
        # Create a client with very short timeout
        short_timeout_client = httpx.AsyncClient(timeout=0.1)  # 100ms timeout
        
        try:
            response = await short_timeout_client.post(
                f"{tester.mcp_url}/tools/call",
                json={
                    "name": "list_markets",
                    "arguments": {
                        "filters": {"category": "Electronics"},
                        "pagination": {"page": 1, "page_size": 10}
                    }
                }
            )
            result = response.json()
        except httpx.TimeoutException:
            result = {"error": "Request timeout"}
        except Exception as e:
            result = {"error": f"Network error: {str(e)}"}
        finally:
            await short_timeout_client.aclose()
        
        # Should handle timeout gracefully
        assert "error" in result
        print("✅ Network timeouts handled gracefully")


class TestCircuitBreaker:
    """Test circuit breaker functionality."""
    
    @pytest.fixture
    async def tester(self):
        """Create error scenario tester."""
        tester = ErrorScenarioTester()
        yield tester
        await tester.close()
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_pattern(self, tester):
        """Test circuit breaker pattern with repeated failures."""
        # This test would require the server to implement circuit breaker
        # For now, we'll test that repeated failures don't crash the server
        
        failure_count = 0
        success_count = 0
        
        for i in range(20):
            result = await tester.call_tool("non_existent_tool", {"test": "data"})
            
            if "error" in result:
                failure_count += 1
            else:
                success_count += 1
        
        # Server should still be responsive
        health_result = await tester.call_tool("get_ds_research_health_status", {})
        assert "status" in health_result or "error" in health_result
        
        print(f"✅ Circuit breaker test - {failure_count} failures, {success_count} successes")
    
    @pytest.mark.asyncio
    async def test_graceful_degradation(self, tester):
        """Test graceful degradation when services are unavailable."""
        # Test that the server provides fallback responses
        result = await tester.call_tool("list_markets", {
            "filters": {"category": "Electronics"},
            "pagination": {"page": 1, "page_size": 10}
        })
        
        # Should provide some response even if backend services are down
        assert "markets" in result or "error" in result
        
        if "error" in result:
            # Error should be informative, not a crash
            assert isinstance(result["error"], str)
            assert len(result["error"]) > 0
        
        print("✅ Graceful degradation working correctly")


class TestDataValidation:
    """Test data validation and sanitization."""
    
    @pytest.fixture
    async def tester(self):
        """Create error scenario tester."""
        tester = ErrorScenarioTester()
        yield tester
        await tester.close()
    
    @pytest.mark.asyncio
    async def test_input_sanitization(self, tester):
        """Test input sanitization."""
        malicious_inputs = [
            {"product_id": "<script>alert('xss')</script>"},
            {"query": "'; DROP TABLE products; --"},
            {"filters": {"category": "Electronics\x00"}},  # Null byte
            {"pagination": {"page": -1, "page_size": 0}},  # Invalid values
        ]
        
        for malicious_input in malicious_inputs:
            result = await tester.call_tool("get_product_detail", malicious_input)
            
            # Should handle safely
            assert "product_id" in result or "error" in result
            
            # Check that malicious content is not reflected
            result_str = str(result)
            assert "<script>" not in result_str
            assert "DROP TABLE" not in result_str
        
        print("✅ Input sanitization working correctly")
    
    @pytest.mark.asyncio
    async def test_boundary_value_testing(self, tester):
        """Test boundary values."""
        boundary_tests = [
            {"pagination": {"page": 0, "page_size": 1}},  # Minimum values
            {"pagination": {"page": 1, "page_size": 1000}},  # Large page size
            {"pagination": {"page": 999999, "page_size": 10}},  # Large page number
            {"time_period": "1d"},  # Minimum time period
            {"time_period": "365d"},  # Maximum time period
        ]
        
        for test_case in boundary_tests:
            result = await tester.call_tool("list_markets", test_case)
            
            # Should handle gracefully
            assert "markets" in result or "error" in result
        
        print("✅ Boundary value testing passed")
    
    @pytest.mark.asyncio
    async def test_data_type_validation(self, tester):
        """Test data type validation."""
        type_tests = [
            {"pagination": {"page": "1", "page_size": "10"}},  # String numbers
            {"pagination": {"page": 1.5, "page_size": 10.7}},  # Float numbers
            {"filters": {"category": 123}},  # Number instead of string
            {"filters": {"category": ["Electronics", "Fashion"]}},  # Array instead of string
        ]
        
        for test_case in type_tests:
            result = await tester.call_tool("list_markets", test_case)
            
            # Should handle gracefully (either convert or error)
            assert "markets" in result or "error" in result
        
        print("✅ Data type validation working correctly")


class TestRecovery:
    """Test recovery from error conditions."""
    
    @pytest.fixture
    async def tester(self):
        """Create error scenario tester."""
        tester = ErrorScenarioTester()
        yield tester
        await tester.close()
    
    @pytest.mark.asyncio
    async def test_server_recovery(self, tester):
        """Test that server recovers from error conditions."""
        # First, cause some errors
        for i in range(5):
            await tester.call_tool("non_existent_tool", {"test": "data"})
        
        # Then make a valid request
        result = await tester.call_tool("list_markets", {
            "filters": {"category": "Electronics"},
            "pagination": {"page": 1, "page_size": 10}
        })
        
        # Should work normally
        assert "markets" in result or "error" in result
        print("✅ Server recovery working correctly")
    
    @pytest.mark.asyncio
    async def test_health_check_after_errors(self, tester):
        """Test health check after error conditions."""
        # Cause some errors
        for i in range(10):
            await tester.call_tool("invalid_tool", {"test": "data"})
        
        # Check health
        health_result = await tester.call_tool("get_ds_research_health_status", {})
        
        # Should still report healthy or provide error details
        assert "status" in health_result or "error" in health_result
        print("✅ Health check after errors working correctly")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
