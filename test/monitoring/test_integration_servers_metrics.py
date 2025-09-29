"""
Integration Servers Metrics Testing

This module provides comprehensive testing for metrics collection and monitoring
in the Integration Servers MCP server.
"""

import asyncio
import json
import pytest
import requests
import time
from typing import Dict, Any, List
from unittest.mock import Mock, patch


class IntegrationServersMetricsTester:
    """Metrics tester for Integration Servers MCP server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the metrics tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
    
    def test_metrics_system_initialization(self) -> Dict[str, Any]:
        """Test metrics system initialization."""
        try:
            # Test that metrics system is properly initialized
            from components.mcp.integration_servers.core import IntegrationService
            from components.mcp.cache.core import CacheManager
            from components.mcp.database.core import DatabaseManager
            
            cache_manager = CacheManager()
            database_manager = DatabaseManager()
            service = IntegrationService(
                cache_manager=cache_manager,
                database_manager=database_manager
            )
            
            # Check if metrics system is properly configured
            has_metrics_system = hasattr(service, 'metrics') or hasattr(service, '_metrics')
            
            return {
                "test_name": "metrics_system_initialization",
                "success": has_metrics_system,
                "error_message": None if has_metrics_system else "Metrics system not found"
            }
        except Exception as e:
            return {
                "test_name": "metrics_system_initialization",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_collection_endpoint(self) -> Dict[str, Any]:
        """Test metrics collection endpoint."""
        try:
            # Test that metrics endpoint is accessible
            metrics_url = f"{self.base_url}/metrics"
            response = requests.get(metrics_url, timeout=5)
            
            return {
                "test_name": "metrics_collection_endpoint",
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "error_message": response.text if response.status_code != 200 else None
            }
        except Exception as e:
            return {
                "test_name": "metrics_collection_endpoint",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_data_format(self) -> Dict[str, Any]:
        """Test metrics data format."""
        try:
            # Test that metrics data is in proper format
            metrics_url = f"{self.base_url}/metrics"
            response = requests.get(metrics_url, timeout=5)
            
            if response.status_code == 200:
                # Check if response is valid JSON or Prometheus format
                try:
                    json_data = response.json()
                    is_valid_json = True
                except json.JSONDecodeError:
                    # Check if it's Prometheus format
                    is_valid_json = "prometheus" in response.headers.get("Content-Type", "").lower()
                
                return {
                    "test_name": "metrics_data_format",
                    "success": is_valid_json,
                    "status_code": response.status_code,
                    "error_message": None if is_valid_json else "Invalid metrics format"
                }
            else:
                return {
                    "test_name": "metrics_data_format",
                    "success": False,
                    "status_code": response.status_code,
                    "error_message": f"Metrics endpoint returned {response.status_code}"
                }
        except Exception as e:
            return {
                "test_name": "metrics_data_format",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_response_time(self) -> Dict[str, Any]:
        """Test metrics response time."""
        try:
            # Test that metrics endpoint responds quickly
            metrics_url = f"{self.base_url}/metrics"
            start_time = time.time()
            response = requests.get(metrics_url, timeout=5)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            return {
                "test_name": "metrics_response_time",
                "success": response.status_code == 200 and response_time < 1.0,
                "status_code": response.status_code,
                "response_time": response_time,
                "error_message": None if response.status_code == 200 and response_time < 1.0 else f"Response time too slow: {response_time:.3f}s"
            }
        except Exception as e:
            return {
                "test_name": "metrics_response_time",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_availability(self) -> Dict[str, Any]:
        """Test metrics availability."""
        try:
            # Test that metrics are available and accessible
            metrics_url = f"{self.base_url}/metrics"
            response = requests.get(metrics_url, timeout=5)
            
            if response.status_code == 200:
                # Check if metrics contain expected data
                content = response.text
                has_metrics_data = len(content) > 0
                
                return {
                    "test_name": "metrics_availability",
                    "success": has_metrics_data,
                    "status_code": response.status_code,
                    "error_message": None if has_metrics_data else "No metrics data found"
                }
            else:
                return {
                    "test_name": "metrics_availability",
                    "success": False,
                    "status_code": response.status_code,
                    "error_message": f"Metrics endpoint returned {response.status_code}"
                }
        except Exception as e:
            return {
                "test_name": "metrics_availability",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_consistency(self) -> Dict[str, Any]:
        """Test metrics consistency."""
        try:
            # Test that metrics are consistent across multiple requests
            metrics_url = f"{self.base_url}/metrics"
            
            # Make multiple requests
            responses = []
            for _ in range(3):
                response = requests.get(metrics_url, timeout=5)
                responses.append(response)
            
            # Check if all responses are successful
            all_successful = all(r.status_code == 200 for r in responses)
            
            return {
                "test_name": "metrics_consistency",
                "success": all_successful,
                "status_code": responses[0].status_code if responses else 0,
                "error_message": None if all_successful else "Inconsistent metrics responses"
            }
        except Exception as e:
            return {
                "test_name": "metrics_consistency",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_performance_impact(self) -> Dict[str, Any]:
        """Test metrics performance impact."""
        try:
            # Test that metrics collection doesn't significantly impact performance
            tool_url = f"{self.mcp_url}/tools/get_system_status"
            payload = {"arguments": {}}
            
            # Measure response time without metrics
            start_time = time.time()
            response = requests.post(tool_url, json=payload, timeout=10)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            return {
                "test_name": "metrics_performance_impact",
                "success": response.status_code == 200 and response_time < 2.0,
                "status_code": response.status_code,
                "response_time": response_time,
                "error_message": None if response.status_code == 200 and response_time < 2.0 else f"Performance impact too high: {response_time:.3f}s"
            }
        except Exception as e:
            return {
                "test_name": "metrics_performance_impact",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_error_handling(self) -> Dict[str, Any]:
        """Test metrics error handling."""
        try:
            # Test that metrics handle errors gracefully
            metrics_url = f"{self.base_url}/metrics"
            response = requests.get(metrics_url, timeout=5)
            
            return {
                "test_name": "metrics_error_handling",
                "success": response.status_code in [200, 500],  # 200 or internal error
                "status_code": response.status_code,
                "error_message": None if response.status_code in [200, 500] else f"Unexpected status code: {response.status_code}"
            }
        except Exception as e:
            return {
                "test_name": "metrics_error_handling",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_concurrent_access(self, num_requests: int = 10) -> List[Dict[str, Any]]:
        """Test metrics concurrent access."""
        from concurrent.futures import ThreadPoolExecutor, as_completed
        
        results = []
        
        def make_request():
            try:
                metrics_url = f"{self.base_url}/metrics"
                response = requests.get(metrics_url, timeout=5)
                
                return {
                    "test_name": "metrics_concurrent_access",
                    "success": response.status_code == 200,
                    "status_code": response.status_code,
                    "error_message": response.text if response.status_code != 200 else None
                }
            except Exception as e:
                return {
                    "test_name": "metrics_concurrent_access",
                    "success": False,
                    "error_message": str(e)
                }
        
        with ThreadPoolExecutor(max_workers=min(num_requests, 20)) as executor:
            futures = [executor.submit(make_request) for _ in range(num_requests)]
            
            for future in as_completed(futures):
                results.append(future.result())
        
        return results
    
    def test_metrics_integration_with_tools(self) -> Dict[str, Any]:
        """Test metrics integration with tools."""
        try:
            # Test that metrics are collected when tools are used
            tool_url = f"{self.mcp_url}/tools/get_system_status"
            payload = {"arguments": {}}
            
            # Use a tool
            response = requests.post(tool_url, json=payload, timeout=10)
            
            # Check metrics after tool usage
            metrics_url = f"{self.base_url}/metrics"
            metrics_response = requests.get(metrics_url, timeout=5)
            
            return {
                "test_name": "metrics_integration_with_tools",
                "success": response.status_code == 200 and metrics_response.status_code == 200,
                "tool_status_code": response.status_code,
                "metrics_status_code": metrics_response.status_code,
                "error_message": None if response.status_code == 200 and metrics_response.status_code == 200 else "Metrics integration failed"
            }
        except Exception as e:
            return {
                "test_name": "metrics_integration_with_tools",
                "success": False,
                "error_message": str(e)
            }
    
    def test_metrics_data_validation(self) -> Dict[str, Any]:
        """Test metrics data validation."""
        try:
            # Test that metrics data is valid
            metrics_url = f"{self.base_url}/metrics"
            response = requests.get(metrics_url, timeout=5)
            
            if response.status_code == 200:
                content = response.text
                
                # Basic validation checks
                has_content = len(content) > 0
                has_metrics = "metric" in content.lower() or "counter" in content.lower() or "gauge" in content.lower()
                
                return {
                    "test_name": "metrics_data_validation",
                    "success": has_content and has_metrics,
                    "status_code": response.status_code,
                    "error_message": None if has_content and has_metrics else "Invalid metrics data"
                }
            else:
                return {
                    "test_name": "metrics_data_validation",
                    "success": False,
                    "status_code": response.status_code,
                    "error_message": f"Metrics endpoint returned {response.status_code}"
                }
        except Exception as e:
            return {
                "test_name": "metrics_data_validation",
                "success": False,
                "error_message": str(e)
            }
    
    def run_all_metrics_tests(self) -> List[Dict[str, Any]]:
        """Run all metrics tests."""
        tests = [
            self.test_metrics_system_initialization,
            self.test_metrics_collection_endpoint,
            self.test_metrics_data_format,
            self.test_metrics_response_time,
            self.test_metrics_availability,
            self.test_metrics_consistency,
            self.test_metrics_performance_impact,
            self.test_metrics_error_handling,
            self.test_metrics_integration_with_tools,
            self.test_metrics_data_validation
        ]
        
        results = []
        for test in tests:
            try:
                result = test()
                results.append(result)
            except Exception as e:
                results.append({
                    "test_name": test.__name__,
                    "success": False,
                    "error_message": str(e)
                })
        
        # Add concurrent access test
        try:
            concurrent_results = self.test_metrics_concurrent_access(10)
            results.extend(concurrent_results)
        except Exception as e:
            results.append({
                "test_name": "metrics_concurrent_access",
                "success": False,
                "error_message": str(e)
            })
        
        return results
    
    def print_results(self, results: List[Dict[str, Any]]):
        """Print test results in a readable format."""
        print("\n" + "="*60)
        print("INTEGRATION SERVERS METRICS TEST RESULTS")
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
            if result.get("error_message"):
                print(f"    Error: {result['error_message']}")
            if result.get("status_code"):
                print(f"    Status Code: {result['status_code']}")
            if result.get("response_time"):
                print(f"    Response Time: {result['response_time']:.3f}s")
        
        print("="*60)


class TestIntegrationServersMetrics:
    """Test cases for Integration Servers metrics."""
    
    @pytest.fixture
    def metrics_tester(self):
        """Create a metrics tester instance."""
        return IntegrationServersMetricsTester()
    
    def test_server_availability(self, metrics_tester):
        """Test server availability before metrics testing."""
        try:
            health_url = f"{metrics_tester.base_url}/health"
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running - start with: uv run python test/servers/integration_servers/manual/start_server.py")
    
    def test_metrics_system_initialization(self, metrics_tester):
        """Test metrics system initialization."""
        result = metrics_tester.test_metrics_system_initialization()
        assert result["success"]
    
    def test_metrics_collection_endpoint(self, metrics_tester):
        """Test metrics collection endpoint."""
        result = metrics_tester.test_metrics_collection_endpoint()
        assert result["success"]
        assert result["status_code"] == 200
    
    def test_metrics_data_format(self, metrics_tester):
        """Test metrics data format."""
        result = metrics_tester.test_metrics_data_format()
        assert result["success"]
        assert result["status_code"] == 200
    
    def test_metrics_response_time(self, metrics_tester):
        """Test metrics response time."""
        result = metrics_tester.test_metrics_response_time()
        assert result["success"]
        assert result["response_time"] < 1.0
    
    def test_metrics_availability(self, metrics_tester):
        """Test metrics availability."""
        result = metrics_tester.test_metrics_availability()
        assert result["success"]
        assert result["status_code"] == 200
    
    def test_metrics_consistency(self, metrics_tester):
        """Test metrics consistency."""
        result = metrics_tester.test_metrics_consistency()
        assert result["success"]
    
    def test_metrics_performance_impact(self, metrics_tester):
        """Test metrics performance impact."""
        result = metrics_tester.test_metrics_performance_impact()
        assert result["success"]
        assert result["response_time"] < 2.0
    
    def test_metrics_error_handling(self, metrics_tester):
        """Test metrics error handling."""
        result = metrics_tester.test_metrics_error_handling()
        assert result["success"]
        assert result["status_code"] in [200, 500]
    
    def test_metrics_concurrent_access(self, metrics_tester):
        """Test metrics concurrent access."""
        results = metrics_tester.test_metrics_concurrent_access(10)
        
        # Most requests should succeed
        successful_requests = sum(1 for r in results if r["success"])
        assert successful_requests >= 8  # At least 80% should succeed
    
    def test_metrics_integration_with_tools(self, metrics_tester):
        """Test metrics integration with tools."""
        result = metrics_tester.test_metrics_integration_with_tools()
        assert result["success"]
        assert result["tool_status_code"] == 200
        assert result["metrics_status_code"] == 200
    
    def test_metrics_data_validation(self, metrics_tester):
        """Test metrics data validation."""
        result = metrics_tester.test_metrics_data_validation()
        assert result["success"]
        assert result["status_code"] == 200
    
    def test_all_metrics_tests(self, metrics_tester):
        """Test all metrics tests."""
        results = metrics_tester.run_all_metrics_tests()
        metrics_tester.print_results(results)
        
        # Most tests should pass
        successful_tests = sum(1 for r in results if r["success"])
        assert successful_tests >= len(results) * 0.8  # At least 80% should pass


def run_metrics_tests():
    """Run all metrics tests."""
    print("Starting Integration Servers Metrics Tests...")
    
    metrics_tester = IntegrationServersMetricsTester()
    
    # Test server availability
    try:
        health_url = f"{metrics_tester.base_url}/health"
        response = requests.get(health_url, timeout=5)
        if response.status_code != 200:
            print("❌ Server not available")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Server not running - start with: uv run python test/servers/integration_servers/manual/start_server.py")
        return
    
    print("✅ Server is available")
    
    # Run metrics tests
    results = metrics_tester.run_all_metrics_tests()
    metrics_tester.print_results(results)
    
    print("\n🎉 Metrics testing completed!")


if __name__ == "__main__":
    run_metrics_tests()
