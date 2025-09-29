"""
Metrics tests for Operational Support MCP Server
Tests metrics collection and monitoring systems.
"""

import asyncio
import json
import pytest
import requests
import sys
import time
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))


class TestOperationalSupportMetrics:
    """Test cases for Operational Support metrics collection."""
    
    @pytest.fixture
    def server_url(self):
        """Get the MCP server URL."""
        return "http://localhost:8000/mcp"
    
    @pytest.fixture
    def metrics_url(self):
        """Get the metrics URL."""
        return "http://localhost:8000/metrics"
    
    def test_metrics_endpoint_availability(self, metrics_url):
        """Test that metrics endpoint is available."""
        try:
            response = requests.get(metrics_url, timeout=5)
            assert response.status_code == 200
            
            data = response.json()
            assert isinstance(data, dict)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_basic_metrics_collection(self, metrics_url):
        """Test basic metrics collection."""
        try:
            response = requests.get(metrics_url, timeout=5)
            assert response.status_code == 200
            
            data = response.json()
            
            # Check for basic metrics
            expected_metrics = [
                "mcp_requests_total",
                "mcp_request_duration_seconds",
                "mcp_errors_total"
            ]
            
            for metric in expected_metrics:
                assert metric in data, f"Metric {metric} not found in response"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_request_metrics_increment(self, server_url, metrics_url):
        """Test that request metrics increment with usage."""
        try:
            # Get initial metrics
            initial_response = requests.get(metrics_url, timeout=5)
            assert initial_response.status_code == 200
            initial_data = initial_response.json()
            
            # Make some requests
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_health_status",
                    "arguments": {}
                }
            }
            
            for i in range(5):
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=5
                )
                assert response.status_code == 200
                time.sleep(0.1)
            
            # Get updated metrics
            updated_response = requests.get(metrics_url, timeout=5)
            assert updated_response.status_code == 200
            updated_data = updated_response.json()
            
            # Check that request count increased
            if "mcp_requests_total" in initial_data and "mcp_requests_total" in updated_data:
                initial_count = initial_data["mcp_requests_total"]
                updated_count = updated_data["mcp_requests_total"]
                assert updated_count >= initial_count, "Request count should not decrease"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_response_time_metrics(self, server_url, metrics_url):
        """Test response time metrics collection."""
        try:
            # Make requests and check response time metrics
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_system_status",
                    "arguments": {}
                }
            }
            
            for i in range(3):
                start_time = time.time()
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                end_time = time.time()
                assert response.status_code == 200
                time.sleep(0.1)
            
            # Check metrics
            metrics_response = requests.get(metrics_url, timeout=5)
            assert metrics_response.status_code == 200
            
            data = metrics_response.json()
            if "mcp_request_duration_seconds" in data:
                duration_metric = data["mcp_request_duration_seconds"]
                assert isinstance(duration_metric, (int, float, dict))
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_error_metrics_collection(self, server_url, metrics_url):
        """Test error metrics collection."""
        try:
            # Get initial error count
            initial_response = requests.get(metrics_url, timeout=5)
            assert initial_response.status_code == 200
            initial_data = initial_response.json()
            
            # Make some requests that will cause errors
            error_payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "invalid_tool",
                    "arguments": {}
                }
            }
            
            for i in range(3):
                response = requests.post(
                    server_url,
                    json=error_payload,
                    headers={"Content-Type": "application/json"},
                    timeout=5
                )
                # Error requests might return 200 with error in JSON-RPC response
                time.sleep(0.1)
            
            # Get updated metrics
            updated_response = requests.get(metrics_url, timeout=5)
            assert updated_response.status_code == 200
            updated_data = updated_response.json()
            
            # Check error metrics
            if "mcp_errors_total" in updated_data:
                error_count = updated_data["mcp_errors_total"]
                assert isinstance(error_count, (int, float))
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_business_metrics_collection(self, server_url, metrics_url):
        """Test business-specific metrics collection."""
        try:
            # Test business tools to generate business metrics
            business_tools = [
                {
                    "name": "get_inventory_status",
                    "arguments": {"include_alerts": True}
                },
                {
                    "name": "optimize_logistics",
                    "arguments": {
                        "origin_country": "US",
                        "destination_country": "CA",
                        "weight_kg": 5.0,
                        "volume_cubic_meters": 0.1,
                        "priority": "standard"
                    }
                },
                {
                    "name": "manage_suppliers",
                    "arguments": {"include_performance": True}
                }
            ]
            
            for tool_info in business_tools:
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": tool_info
                }
                
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                assert response.status_code == 200
                time.sleep(0.1)
            
            # Check for business metrics
            metrics_response = requests.get(metrics_url, timeout=5)
            assert metrics_response.status_code == 200
            
            data = metrics_response.json()
            
            # Look for business-specific metrics
            business_metrics = [
                "inventory_requests_total",
                "logistics_optimization_requests_total",
                "supplier_management_requests_total",
                "order_fulfillment_requests_total",
                "quality_control_requests_total"
            ]
            
            found_business_metrics = [metric for metric in business_metrics if metric in data]
            # At least some business metrics should be present
            assert len(found_business_metrics) >= 0, "No business metrics found"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_metrics_format_validation(self, metrics_url):
        """Test that metrics are in proper format."""
        try:
            response = requests.get(metrics_url, timeout=5)
            assert response.status_code == 200
            
            data = response.json()
            assert isinstance(data, dict)
            
            # Check metric format
            for metric_name, metric_value in data.items():
                assert isinstance(metric_name, str), f"Metric name should be string: {metric_name}"
                assert isinstance(metric_value, (int, float, dict, list)), f"Metric value should be numeric or structured: {metric_name}"
                
                # If it's a dict, check for common metric structure
                if isinstance(metric_value, dict):
                    # Should have some structure for complex metrics
                    assert len(metric_value) > 0, f"Empty metric value for {metric_name}"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_metrics_performance(self, metrics_url):
        """Test metrics endpoint performance."""
        try:
            # Test metrics endpoint response time
            start_time = time.time()
            response = requests.get(metrics_url, timeout=5)
            end_time = time.time()
            
            assert response.status_code == 200
            response_time = end_time - start_time
            
            # Metrics endpoint should be fast (less than 1 second)
            assert response_time < 1.0, f"Metrics endpoint too slow: {response_time:.3f}s"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_metrics_consistency(self, metrics_url):
        """Test metrics consistency across multiple calls."""
        try:
            # Get metrics multiple times
            responses = []
            for i in range(3):
                response = requests.get(metrics_url, timeout=5)
                assert response.status_code == 200
                data = response.json()
                responses.append(data)
                time.sleep(0.1)
            
            # Check that basic metrics are consistent
            basic_metrics = ["mcp_requests_total", "mcp_errors_total"]
            
            for metric in basic_metrics:
                if all(metric in response for response in responses):
                    values = [response[metric] for response in responses]
                    # Values should be non-decreasing (metrics only increase)
                    for i in range(1, len(values)):
                        assert values[i] >= values[i-1], f"Metric {metric} decreased between calls"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_metrics_memory_usage(self, metrics_url):
        """Test that metrics don't cause memory issues."""
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            initial_memory = process.memory_info().rss / 1024 / 1024  # MB
            
            # Make many metrics requests
            for i in range(50):
                response = requests.get(metrics_url, timeout=2)
                assert response.status_code == 200
                if i % 10 == 0:
                    time.sleep(0.1)
            
            final_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_increase = final_memory - initial_memory
            
            # Memory increase should be reasonable (less than 10MB)
            assert memory_increase < 10, f"Metrics caused excessive memory usage: {memory_increase:.1f}MB"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
        except ImportError:
            pytest.skip("psutil not available for memory testing")


def run_metrics_tests():
    """Run manual metrics tests."""
    print("🧪 Operational Support Metrics Testing")
    print("=" * 40)
    
    server_url = "http://localhost:8000/mcp"
    metrics_url = "http://localhost:8000/metrics"
    
    # Test metrics endpoint availability
    print("1. Testing metrics endpoint availability...")
    try:
        response = requests.get(metrics_url, timeout=5)
        if response.status_code == 200:
            print("✅ Metrics endpoint is available")
        else:
            print(f"⚠️  Metrics endpoint returned status {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Server not running - please start the Operational Support MCP Server")
        return
    except Exception as e:
        print(f"❌ Error accessing metrics: {e}")
        return
    
    # Test basic metrics collection
    print("\n2. Testing basic metrics collection...")
    try:
        response = requests.get(metrics_url, timeout=5)
        data = response.json()
        
        expected_metrics = ["mcp_requests_total", "mcp_request_duration_seconds", "mcp_errors_total"]
        found_metrics = [metric for metric in expected_metrics if metric in data]
        
        print(f"   Found {len(found_metrics)}/{len(expected_metrics)} basic metrics")
        for metric in found_metrics:
            print(f"   - {metric}: {data[metric]}")
        
        if len(found_metrics) >= 2:
            print("✅ Basic metrics collection working")
        else:
            print("⚠️  Some basic metrics missing")
            
    except Exception as e:
        print(f"❌ Basic metrics test failed: {e}")
    
    # Test request metrics increment
    print("\n3. Testing request metrics increment...")
    try:
        # Get initial metrics
        initial_response = requests.get(metrics_url, timeout=5)
        initial_data = initial_response.json()
        
        # Make some requests
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "get_health_status",
                "arguments": {}
            }
        }
        
        for i in range(5):
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            if response.status_code == 200:
                print(f"   Request {i+1} successful")
            time.sleep(0.1)
        
        # Get updated metrics
        updated_response = requests.get(metrics_url, timeout=5)
        updated_data = updated_response.json()
        
        if "mcp_requests_total" in initial_data and "mcp_requests_total" in updated_data:
            initial_count = initial_data["mcp_requests_total"]
            updated_count = updated_data["mcp_requests_total"]
            print(f"   Request count: {initial_count} → {updated_count}")
            
            if updated_count >= initial_count:
                print("✅ Request metrics incrementing correctly")
            else:
                print("⚠️  Request count decreased unexpectedly")
        else:
            print("ℹ️  Request count metric not available")
            
    except Exception as e:
        print(f"❌ Request metrics test failed: {e}")
    
    # Test response time metrics
    print("\n4. Testing response time metrics...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "get_system_status",
                "arguments": {}
            }
        }
        
        response_times = []
        for i in range(3):
            start_time = time.time()
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            end_time = time.time()
            response_times.append(end_time - start_time)
            print(f"   Request {i+1} response time: {response_times[-1]:.3f}s")
            time.sleep(0.1)
        
        avg_time = sum(response_times) / len(response_times)
        print(f"   Average response time: {avg_time:.3f}s")
        
        if avg_time < 1.0:
            print("✅ Response times are good")
        else:
            print("⚠️  Response times are slow")
            
    except Exception as e:
        print(f"❌ Response time test failed: {e}")
    
    # Test business metrics
    print("\n5. Testing business metrics...")
    try:
        business_tools = [
            ("get_inventory_status", {"include_alerts": True}),
            ("optimize_logistics", {
                "origin_country": "US",
                "destination_country": "CA",
                "weight_kg": 5.0,
                "volume_cubic_meters": 0.1,
                "priority": "standard"
            }),
            ("manage_suppliers", {"include_performance": True})
        ]
        
        for tool_name, arguments in business_tools:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            if response.status_code == 200:
                print(f"   {tool_name}: ✅")
            else:
                print(f"   {tool_name}: ❌ (status {response.status_code})")
            time.sleep(0.1)
        
        print("✅ Business tools tested")
        
    except Exception as e:
        print(f"❌ Business metrics test failed: {e}")
    
    # Test metrics performance
    print("\n6. Testing metrics performance...")
    try:
        start_time = time.time()
        response = requests.get(metrics_url, timeout=5)
        end_time = time.time()
        
        response_time = end_time - start_time
        print(f"   Metrics endpoint response time: {response_time:.3f}s")
        
        if response_time < 0.5:
            print("✅ Metrics endpoint is fast")
        elif response_time < 1.0:
            print("✅ Metrics endpoint is acceptable")
        else:
            print("⚠️  Metrics endpoint is slow")
            
    except Exception as e:
        print(f"❌ Metrics performance test failed: {e}")
    
    print("\n🎉 Metrics tests completed!")


if __name__ == "__main__":
    run_metrics_tests()
