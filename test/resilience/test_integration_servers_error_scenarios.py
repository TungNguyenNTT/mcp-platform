"""
Integration Servers Error Scenarios Testing

This module provides comprehensive testing for error handling and resilience
in the Integration Servers MCP server.
"""

import asyncio
import json
import pytest
import requests
from unittest.mock import Mock, patch
from typing import Dict, Any, List


class IntegrationServersErrorTester:
    """Error scenario tester for Integration Servers MCP server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the error tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
    
    def test_invalid_tool_request(self) -> Dict[str, Any]:
        """Test invalid tool request handling."""
        try:
            invalid_url = f"{self.mcp_url}/tools/nonexistent_tool"
            payload = {"arguments": {}}
            
            response = requests.post(invalid_url, json=payload, timeout=5)
            
            return {
                "test_name": "invalid_tool_request",
                "status_code": response.status_code,
                "success": response.status_code == 404,
                "error_message": response.text if response.status_code != 404 else None
            }
        except Exception as e:
            return {
                "test_name": "invalid_tool_request",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_malformed_json_request(self) -> Dict[str, Any]:
        """Test malformed JSON request handling."""
        try:
            tool_url = f"{self.mcp_url}/tools/get_system_status"
            
            response = requests.post(tool_url, data="invalid json", timeout=5)
            
            return {
                "test_name": "malformed_json_request",
                "status_code": response.status_code,
                "success": response.status_code == 400,
                "error_message": response.text if response.status_code != 400 else None
            }
        except Exception as e:
            return {
                "test_name": "malformed_json_request",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_missing_required_arguments(self) -> Dict[str, Any]:
        """Test missing required arguments handling."""
        try:
            tool_url = f"{self.mcp_url}/tools/integrate_ecommerce_platforms"
            payload = {"arguments": {}}  # Missing required arguments
            
            response = requests.post(tool_url, json=payload, timeout=10)
            
            return {
                "test_name": "missing_required_arguments",
                "status_code": response.status_code,
                "success": response.status_code == 200,  # Should handle gracefully
                "error_message": response.text if response.status_code != 200 else None
            }
        except Exception as e:
            return {
                "test_name": "missing_required_arguments",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_invalid_platform_name(self) -> Dict[str, Any]:
        """Test invalid platform name handling."""
        try:
            tool_url = f"{self.mcp_url}/tools/integrate_ecommerce_platforms"
            payload = {
                "arguments": {
                    "platform_name": "invalid_platform",
                    "store_url": "https://example.com",
                    "api_key": "test_key",
                    "webhook_events": ["order_created"]
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            
            return {
                "test_name": "invalid_platform_name",
                "status_code": response.status_code,
                "success": response.status_code == 200,  # Should handle gracefully
                "error_message": response.text if response.status_code != 200 else None
            }
        except Exception as e:
            return {
                "test_name": "invalid_platform_name",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_invalid_api_key_format(self) -> Dict[str, Any]:
        """Test invalid API key format handling."""
        try:
            tool_url = f"{self.mcp_url}/tools/integrate_payment_processors"
            payload = {
                "arguments": {
                    "processor_name": "stripe",
                    "api_key": "invalid_key_format",
                    "webhook_events": ["payment_succeeded"]
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            
            return {
                "test_name": "invalid_api_key_format",
                "status_code": response.status_code,
                "success": response.status_code == 200,  # Should handle gracefully
                "error_message": response.text if response.status_code != 200 else None
            }
        except Exception as e:
            return {
                "test_name": "invalid_api_key_format",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_invalid_webhook_url(self) -> Dict[str, Any]:
        """Test invalid webhook URL handling."""
        try:
            tool_url = f"{self.mcp_url}/tools/manage_integration_webhooks"
            payload = {
                "arguments": {
                    "platform_name": "shopify",
                    "webhook_url": "not_a_valid_url",
                    "events": ["order_created"],
                    "action": "create"
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            
            return {
                "test_name": "invalid_webhook_url",
                "status_code": response.status_code,
                "success": response.status_code == 200,  # Should handle gracefully
                "error_message": response.text if response.status_code != 200 else None
            }
        except Exception as e:
            return {
                "test_name": "invalid_webhook_url",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_invalid_sync_mode(self) -> Dict[str, Any]:
        """Test invalid sync mode handling."""
        try:
            tool_url = f"{self.mcp_url}/tools/sync_platform_data"
            payload = {
                "arguments": {
                    "platform_name": "woocommerce",
                    "sync_type": "products",
                    "sync_mode": "invalid_mode"
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            
            return {
                "test_name": "invalid_sync_mode",
                "status_code": response.status_code,
                "success": response.status_code == 200,  # Should handle gracefully
                "error_message": response.text if response.status_code != 200 else None
            }
        except Exception as e:
            return {
                "test_name": "invalid_sync_mode",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_large_payload_handling(self) -> Dict[str, Any]:
        """Test large payload handling."""
        try:
            tool_url = f"{self.mcp_url}/tools/integrate_ecommerce_platforms"
            
            # Create a large payload
            large_webhook_events = [f"event_{i}" for i in range(1000)]
            payload = {
                "arguments": {
                    "platform_name": "shopify",
                    "store_url": "https://example.myshopify.com",
                    "api_key": "test_key",
                    "webhook_events": large_webhook_events
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=30)
            
            return {
                "test_name": "large_payload_handling",
                "status_code": response.status_code,
                "success": response.status_code in [200, 413],  # 200 or payload too large
                "error_message": response.text if response.status_code not in [200, 413] else None
            }
        except Exception as e:
            return {
                "test_name": "large_payload_handling",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_concurrent_error_requests(self, num_requests: int = 10) -> List[Dict[str, Any]]:
        """Test concurrent error requests handling."""
        from concurrent.futures import ThreadPoolExecutor, as_completed
        
        error_scenarios = [
            self.test_invalid_tool_request,
            self.test_malformed_json_request,
            self.test_missing_required_arguments,
            self.test_invalid_platform_name,
            self.test_invalid_api_key_format,
            self.test_invalid_webhook_url,
            self.test_invalid_sync_mode
        ]
        
        results = []
        
        with ThreadPoolExecutor(max_workers=min(num_requests, 20)) as executor:
            futures = []
            
            for i in range(num_requests):
                scenario = error_scenarios[i % len(error_scenarios)]
                future = executor.submit(scenario)
                futures.append(future)
            
            for future in as_completed(futures):
                results.append(future.result())
        
        return results
    
    def test_timeout_handling(self) -> Dict[str, Any]:
        """Test timeout handling."""
        try:
            tool_url = f"{self.mcp_url}/tools/get_system_status"
            payload = {"arguments": {}}
            
            # Use a very short timeout to trigger timeout
            response = requests.post(tool_url, json=payload, timeout=0.001)
            
            return {
                "test_name": "timeout_handling",
                "status_code": response.status_code,
                "success": True,  # If we get here, timeout didn't occur
                "error_message": None
            }
        except requests.exceptions.Timeout:
            return {
                "test_name": "timeout_handling",
                "status_code": 0,
                "success": True,  # Timeout is expected
                "error_message": "Request timed out as expected"
            }
        except Exception as e:
            return {
                "test_name": "timeout_handling",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def test_server_unavailable_handling(self) -> Dict[str, Any]:
        """Test server unavailable handling."""
        try:
            # Use an invalid URL to simulate server unavailable
            invalid_url = "http://localhost:9999/mcp/tools/get_system_status"
            payload = {"arguments": {}}
            
            response = requests.post(invalid_url, json=payload, timeout=5)
            
            return {
                "test_name": "server_unavailable_handling",
                "status_code": response.status_code,
                "success": False,
                "error_message": "Server should be unavailable"
            }
        except requests.exceptions.ConnectionError:
            return {
                "test_name": "server_unavailable_handling",
                "status_code": 0,
                "success": True,  # Connection error is expected
                "error_message": "Connection error as expected"
            }
        except Exception as e:
            return {
                "test_name": "server_unavailable_handling",
                "status_code": 0,
                "success": False,
                "error_message": str(e)
            }
    
    def run_all_error_tests(self) -> List[Dict[str, Any]]:
        """Run all error scenario tests."""
        tests = [
            self.test_invalid_tool_request,
            self.test_malformed_json_request,
            self.test_missing_required_arguments,
            self.test_invalid_platform_name,
            self.test_invalid_api_key_format,
            self.test_invalid_webhook_url,
            self.test_invalid_sync_mode,
            self.test_large_payload_handling,
            self.test_timeout_handling,
            self.test_server_unavailable_handling
        ]
        
        results = []
        for test in tests:
            try:
                result = test()
                results.append(result)
            except Exception as e:
                results.append({
                    "test_name": test.__name__,
                    "status_code": 0,
                    "success": False,
                    "error_message": str(e)
                })
        
        return results
    
    def print_results(self, results: List[Dict[str, Any]]):
        """Print test results in a readable format."""
        print("\n" + "="*60)
        print("INTEGRATION SERVERS ERROR SCENARIO TEST RESULTS")
        print("="*60)
        
        total_tests = len(results)
        successful_tests = sum(1 for r in results if r["success"])
        failed_tests = total_tests - successful_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Successful Tests: {successful_tests}")
        print(f"Failed Tests: {failed_tests}")
        print(f"Success Rate: {successful_tests/total_tests:.2%}")
        
        print(f"\nDetailed Results:")
        for result in results:
            status = "✅ PASS" if result["success"] else "❌ FAIL"
            print(f"  {status} {result['test_name']}")
            if result["error_message"]:
                print(f"    Error: {result['error_message']}")
        
        print("="*60)


class TestIntegrationServersErrorScenarios:
    """Test cases for Integration Servers error scenarios."""
    
    @pytest.fixture
    def error_tester(self):
        """Create an error tester instance."""
        return IntegrationServersErrorTester()
    
    def test_server_availability(self, error_tester):
        """Test server availability before error testing."""
        try:
            health_url = f"{error_tester.base_url}/health"
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running - start with: uv run python test/servers/integration_servers/manual/start_server.py")
    
    def test_invalid_tool_request(self, error_tester):
        """Test invalid tool request handling."""
        result = error_tester.test_invalid_tool_request()
        assert result["success"]  # Should handle gracefully
        assert result["status_code"] == 404
    
    def test_malformed_json_request(self, error_tester):
        """Test malformed JSON request handling."""
        result = error_tester.test_malformed_json_request()
        assert result["success"]  # Should handle gracefully
        assert result["status_code"] == 400
    
    def test_missing_required_arguments(self, error_tester):
        """Test missing required arguments handling."""
        result = error_tester.test_missing_required_arguments()
        assert result["success"]  # Should handle gracefully
        assert result["status_code"] == 200  # Should return 200 with error message
    
    def test_invalid_platform_name(self, error_tester):
        """Test invalid platform name handling."""
        result = error_tester.test_invalid_platform_name()
        assert result["success"]  # Should handle gracefully
        assert result["status_code"] == 200  # Should return 200 with error message
    
    def test_invalid_api_key_format(self, error_tester):
        """Test invalid API key format handling."""
        result = error_tester.test_invalid_api_key_format()
        assert result["success"]  # Should handle gracefully
        assert result["status_code"] == 200  # Should return 200 with error message
    
    def test_invalid_webhook_url(self, error_tester):
        """Test invalid webhook URL handling."""
        result = error_tester.test_invalid_webhook_url()
        assert result["success"]  # Should handle gracefully
        assert result["status_code"] == 200  # Should return 200 with error message
    
    def test_invalid_sync_mode(self, error_tester):
        """Test invalid sync mode handling."""
        result = error_tester.test_invalid_sync_mode()
        assert result["success"]  # Should handle gracefully
        assert result["status_code"] == 200  # Should return 200 with error message
    
    def test_large_payload_handling(self, error_tester):
        """Test large payload handling."""
        result = error_tester.test_large_payload_handling()
        assert result["success"]  # Should handle gracefully
        assert result["status_code"] in [200, 413]  # 200 or payload too large
    
    def test_concurrent_error_requests(self, error_tester):
        """Test concurrent error requests handling."""
        results = error_tester.test_concurrent_error_requests(10)
        
        # Most requests should be handled gracefully
        successful_requests = sum(1 for r in results if r["success"])
        assert successful_requests >= 8  # At least 80% should succeed
    
    def test_timeout_handling(self, error_tester):
        """Test timeout handling."""
        result = error_tester.test_timeout_handling()
        assert result["success"]  # Should handle timeout gracefully
    
    def test_server_unavailable_handling(self, error_tester):
        """Test server unavailable handling."""
        result = error_tester.test_server_unavailable_handling()
        assert result["success"]  # Should handle connection error gracefully
    
    def test_all_error_scenarios(self, error_tester):
        """Test all error scenarios."""
        results = error_tester.run_all_error_tests()
        error_tester.print_results(results)
        
        # Most tests should pass (handle errors gracefully)
        successful_tests = sum(1 for r in results if r["success"])
        assert successful_tests >= len(results) * 0.8  # At least 80% should pass


def run_error_scenario_tests():
    """Run all error scenario tests."""
    print("Starting Integration Servers Error Scenario Tests...")
    
    error_tester = IntegrationServersErrorTester()
    
    # Test server availability
    try:
        health_url = f"{error_tester.base_url}/health"
        response = requests.get(health_url, timeout=5)
        if response.status_code != 200:
            print("❌ Server not available")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Server not running - start with: uv run python test/servers/integration_servers/manual/start_server.py")
        return
    
    print("✅ Server is available")
    
    # Run error tests
    results = error_tester.run_all_error_tests()
    error_tester.print_results(results)
    
    print("\n🎉 Error scenario testing completed!")


if __name__ == "__main__":
    run_error_scenario_tests()
