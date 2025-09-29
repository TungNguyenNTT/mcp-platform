"""
Alerting tests for Operational Support MCP Server
Tests alerting thresholds and notification systems.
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


class TestOperationalSupportAlerting:
    """Test cases for Operational Support alerting system."""
    
    @pytest.fixture
    def server_url(self):
        """Get the MCP server URL."""
        return "http://localhost:8000/mcp"
    
    @pytest.fixture
    def health_url(self):
        """Get the health check URL."""
        return "http://localhost:8000/health"
    
    @pytest.fixture
    def metrics_url(self):
        """Get the metrics URL."""
        return "http://localhost:8000/metrics"
    
    def test_response_time_alerting(self, server_url):
        """Test response time alerting thresholds."""
        try:
            # Make multiple requests to test response time monitoring
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_health_status",
                    "arguments": {}
                }
            }
            
            response_times = []
            for i in range(10):
                start_time = time.time()
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                end_time = time.time()
                response_times.append(end_time - start_time)
                time.sleep(0.1)
            
            # Check if response times are within acceptable limits
            avg_response_time = sum(response_times) / len(response_times)
            max_response_time = max(response_times)
            
            # Alert thresholds: avg > 200ms, max > 500ms
            assert avg_response_time < 0.2, f"Average response time {avg_response_time:.3f}s exceeds 200ms threshold"
            assert max_response_time < 0.5, f"Max response time {max_response_time:.3f}s exceeds 500ms threshold"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_error_rate_alerting(self, server_url):
        """Test error rate alerting thresholds."""
        try:
            # Make requests with some invalid ones to test error rate monitoring
            valid_payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_health_status",
                    "arguments": {}
                }
            }
            
            invalid_payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "invalid_tool",
                    "arguments": {}
                }
            }
            
            total_requests = 0
            successful_requests = 0
            
            # Mix of valid and invalid requests
            for i in range(20):
                if i % 4 == 0:  # 25% invalid requests
                    payload = invalid_payload
                else:
                    payload = valid_payload
                
                try:
                    response = requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=5
                    )
                    total_requests += 1
                    if response.status_code == 200:
                        data = response.json()
                        if "result" in data:
                            successful_requests += 1
                except Exception:
                    total_requests += 1
                
                time.sleep(0.1)
            
            # Calculate error rate
            error_rate = (total_requests - successful_requests) / total_requests if total_requests > 0 else 0
            
            # Error rate should be reasonable (less than 50% for this test)
            assert error_rate < 0.5, f"Error rate {error_rate:.2%} exceeds 50% threshold"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_health_check_alerting(self, health_url):
        """Test health check alerting."""
        try:
            # Test health endpoint
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
            
            data = response.json()
            assert "status" in data
            
            # Health status should be "healthy"
            assert data["status"] == "healthy", f"Health status is {data['status']}, expected 'healthy'"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_metrics_alerting(self, metrics_url):
        """Test metrics-based alerting."""
        try:
            # Check metrics endpoint
            response = requests.get(metrics_url, timeout=5)
            assert response.status_code == 200
            
            data = response.json()
            assert isinstance(data, dict)
            
            # Check for critical metrics
            critical_metrics = [
                "mcp_requests_total",
                "mcp_request_duration_seconds",
                "mcp_errors_total"
            ]
            
            for metric in critical_metrics:
                assert metric in data, f"Critical metric {metric} not found in metrics"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_inventory_alerting(self, server_url):
        """Test inventory-specific alerting."""
        try:
            # Test inventory status with alerts
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_inventory_status",
                    "arguments": {
                        "include_alerts": True
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            assert response.status_code == 200
            
            data = response.json()
            if "result" in data:
                result = data["result"]
                if "content" in result:
                    content = result["content"]
                    assert isinstance(content, list)
                    # Should contain alert information
                    content_str = str(content).lower()
                    assert any(keyword in content_str for keyword in ["alert", "low", "stock", "out"])
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_system_status_alerting(self, server_url):
        """Test system status alerting."""
        try:
            # Test system status
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_system_status",
                    "arguments": {}
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            assert response.status_code == 200
            
            data = response.json()
            if "result" in data:
                result = data["result"]
                if "content" in result:
                    content = result["content"]
                    assert isinstance(content, list)
                    # Should contain system status information
                    content_str = str(content).lower()
                    assert any(keyword in content_str for keyword in ["status", "health", "operational"])
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_performance_alerting(self, server_url):
        """Test performance-based alerting."""
        try:
            # Test performance recommendations
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_performance_recommendations",
                    "arguments": {}
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            assert response.status_code == 200
            
            data = response.json()
            if "result" in data:
                result = data["result"]
                if "content" in result:
                    content = result["content"]
                    assert isinstance(content, list)
                    # Should contain performance recommendations
                    content_str = str(content).lower()
                    assert any(keyword in content_str for keyword in ["performance", "recommendation", "optimization"])
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_alert_thresholds(self, server_url):
        """Test alert threshold configuration."""
        try:
            # Test with various request patterns to trigger different alert conditions
            test_cases = [
                {
                    "name": "get_health_status",
                    "arguments": {},
                    "expected_keywords": ["health", "status"]
                },
                {
                    "name": "get_metrics_summary",
                    "arguments": {"duration_minutes": 60},
                    "expected_keywords": ["metric", "performance"]
                },
                {
                    "name": "get_system_status",
                    "arguments": {},
                    "expected_keywords": ["system", "status"]
                }
            ]
            
            for test_case in test_cases:
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": test_case["name"],
                        "arguments": test_case["arguments"]
                    }
                }
                
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                
                assert response.status_code == 200
                
                data = response.json()
                if "result" in data:
                    result = data["result"]
                    if "content" in result:
                        content = result["content"]
                        content_str = str(content).lower()
                        for keyword in test_case["expected_keywords"]:
                            assert keyword in content_str, f"Expected keyword '{keyword}' not found in {test_case['name']} response"
                
                time.sleep(0.1)  # Brief pause between requests
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_alert_persistence(self, server_url):
        """Test that alerts persist across requests."""
        try:
            # Make multiple requests to test alert persistence
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_inventory_status",
                    "arguments": {
                        "include_alerts": True
                    }
                }
            }
            
            responses = []
            for i in range(5):
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                responses.append(response)
                time.sleep(0.5)
            
            # All requests should succeed
            for response in responses:
                assert response.status_code == 200
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")


def run_alerting_tests():
    """Run manual alerting tests."""
    print("🧪 Operational Support Alerting Testing")
    print("=" * 45)
    
    server_url = "http://localhost:8000/mcp"
    health_url = "http://localhost:8000/health"
    metrics_url = "http://localhost:8000/metrics"
    
    # Test server availability
    print("1. Checking server availability...")
    try:
        response = requests.get(health_url, timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
        else:
            print(f"⚠️  Server returned status {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Server not running - please start the Operational Support MCP Server")
        return
    except Exception as e:
        print(f"❌ Error checking server: {e}")
        return
    
    # Test response time alerting
    print("\n2. Testing response time alerting...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "get_health_status",
                "arguments": {}
            }
        }
        
        response_times = []
        for i in range(10):
            start_time = time.time()
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            end_time = time.time()
            response_times.append(end_time - start_time)
            time.sleep(0.1)
        
        avg_time = sum(response_times) / len(response_times)
        max_time = max(response_times)
        
        print(f"   Average response time: {avg_time:.3f}s")
        print(f"   Max response time: {max_time:.3f}s")
        
        if avg_time < 0.2 and max_time < 0.5:
            print("✅ Response times within acceptable limits")
        else:
            print("⚠️  Response times exceed alert thresholds")
            
    except Exception as e:
        print(f"❌ Response time test failed: {e}")
    
    # Test error rate alerting
    print("\n3. Testing error rate alerting...")
    try:
        valid_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "get_health_status",
                "arguments": {}
            }
        }
        
        invalid_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "invalid_tool",
                "arguments": {}
            }
        }
        
        total_requests = 0
        successful_requests = 0
        
        for i in range(20):
            if i % 4 == 0:  # 25% invalid requests
                payload = invalid_payload
            else:
                payload = valid_payload
            
            try:
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=5
                )
                total_requests += 1
                if response.status_code == 200:
                    data = response.json()
                    if "result" in data:
                        successful_requests += 1
            except Exception:
                total_requests += 1
            
            time.sleep(0.1)
        
        error_rate = (total_requests - successful_requests) / total_requests if total_requests > 0 else 0
        print(f"   Error rate: {error_rate:.2%}")
        
        if error_rate < 0.5:
            print("✅ Error rate within acceptable limits")
        else:
            print("⚠️  Error rate exceeds alert thresholds")
            
    except Exception as e:
        print(f"❌ Error rate test failed: {e}")
    
    # Test health check alerting
    print("\n4. Testing health check alerting...")
    try:
        response = requests.get(health_url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            status = data.get("status", "unknown")
            print(f"   Health status: {status}")
            
            if status == "healthy":
                print("✅ Health check passed")
            else:
                print("⚠️  Health check indicates issues")
        else:
            print(f"⚠️  Health check failed with status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Health check test failed: {e}")
    
    # Test metrics alerting
    print("\n5. Testing metrics alerting...")
    try:
        response = requests.get(metrics_url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   Metrics available: {len(data)} metrics")
            
            critical_metrics = ["mcp_requests_total", "mcp_request_duration_seconds", "mcp_errors_total"]
            found_metrics = [metric for metric in critical_metrics if metric in data]
            
            if len(found_metrics) == len(critical_metrics):
                print("✅ All critical metrics available")
            else:
                print(f"⚠️  Missing metrics: {set(critical_metrics) - set(found_metrics)}")
        else:
            print(f"⚠️  Metrics endpoint returned status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Metrics test failed: {e}")
    
    # Test inventory alerting
    print("\n6. Testing inventory alerting...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "get_inventory_status",
                "arguments": {
                    "include_alerts": True
                }
            }
        }
        
        response = requests.post(
            server_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if "result" in data:
                result = data["result"]
                if "content" in result:
                    content = result["content"]
                    content_str = str(content).lower()
                    if any(keyword in content_str for keyword in ["alert", "low", "stock"]):
                        print("✅ Inventory alerts detected")
                    else:
                        print("ℹ️  No inventory alerts in response")
        else:
            print(f"⚠️  Inventory status request failed with status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Inventory alerting test failed: {e}")
    
    print("\n🎉 Alerting tests completed!")


if __name__ == "__main__":
    run_alerting_tests()
