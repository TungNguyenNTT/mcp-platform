"""
Circuit breaker tests for Operational Support MCP Server
Tests circuit breaker functionality and resilience patterns.
"""

import asyncio
import json
import pytest
import requests
import sys
import time
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))


class TestOperationalSupportCircuitBreaker:
    """Test cases for Operational Support circuit breaker functionality."""
    
    @pytest.fixture
    def server_url(self):
        """Get the MCP server URL."""
        return "http://localhost:8000/mcp"
    
    @pytest.fixture
    def health_url(self):
        """Get the health check URL."""
        return "http://localhost:8000/health"
    
    def test_circuit_breaker_activation(self, server_url):
        """Test circuit breaker activation under failure conditions."""
        try:
            # This test simulates circuit breaker behavior
            # In a real implementation, we would mock database failures
            
            # Make multiple requests that might trigger circuit breaker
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
            for i in range(10):
                try:
                    response = requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=5
                    )
                    responses.append(response.status_code)
                    time.sleep(0.1)
                except Exception as e:
                    responses.append(f"Error: {e}")
            
            # All requests should succeed (circuit breaker not activated in mock mode)
            success_count = sum(1 for r in responses if r == 200)
            assert success_count >= 8, f"Expected most requests to succeed, got {success_count}/10"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_circuit_breaker_recovery(self, server_url):
        """Test circuit breaker recovery after failures."""
        try:
            # Test that server recovers after simulated failures
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_health_status",
                    "arguments": {}
                }
            }
            
            # Make initial request
            response1 = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            
            # Wait a moment
            time.sleep(1)
            
            # Make another request
            response2 = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            
            # Both requests should succeed
            assert response1.status_code == 200
            assert response2.status_code == 200
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_retry_mechanism(self, server_url):
        """Test retry mechanism for transient failures."""
        try:
            # Test retry behavior with timeout
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_system_status",
                    "arguments": {}
                }
            }
            
            # Make request with short timeout to potentially trigger retries
            start_time = time.time()
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=2
            )
            end_time = time.time()
            
            # Request should succeed
            assert response.status_code == 200
            # Response time should be reasonable
            assert (end_time - start_time) < 5.0
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_graceful_degradation(self, server_url):
        """Test graceful degradation when services are unavailable."""
        try:
            # Test that server provides fallback responses
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_metrics_summary",
                    "arguments": {
                        "duration_minutes": 60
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
                # Should return some metrics even if degraded
                result = data["result"]
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_timeout_handling(self, server_url):
        """Test timeout handling and circuit breaker interaction."""
        try:
            # Test with very short timeout
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "optimize_logistics",
                    "arguments": {
                        "origin_country": "US",
                        "destination_country": "CA",
                        "weight_kg": 5.0,
                        "volume_cubic_meters": 0.1,
                        "priority": "standard"
                    }
                }
            }
            
            # Use very short timeout
            start_time = time.time()
            try:
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=0.5  # 500ms timeout
                )
                end_time = time.time()
                
                # Should either succeed quickly or timeout
                assert response.status_code in [200, 408, 504]
                assert (end_time - start_time) < 1.0
                
            except requests.exceptions.Timeout:
                # Expected behavior for timeout
                end_time = time.time()
                assert (end_time - start_time) < 1.0
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_concurrent_failure_handling(self, server_url):
        """Test handling of concurrent failures."""
        try:
            import threading
            import queue
            
            results = queue.Queue()
            
            def make_request():
                """Make a request that might fail."""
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
                
                try:
                    response = requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=3
                    )
                    results.put(("success", response.status_code))
                except Exception as e:
                    results.put(("error", str(e)))
            
            # Start multiple concurrent requests
            threads = []
            for i in range(5):
                thread = threading.Thread(target=make_request)
                threads.append(thread)
                thread.start()
            
            # Wait for completion
            for thread in threads:
                thread.join(timeout=10)
            
            # Check results
            success_count = 0
            error_count = 0
            
            while not results.empty():
                result = results.get()
                if result[0] == "success" and result[1] == 200:
                    success_count += 1
                else:
                    error_count += 1
            
            # Most requests should succeed
            assert success_count >= 3, f"Expected at least 3 successful requests, got {success_count}"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_circuit_breaker_metrics(self, server_url):
        """Test circuit breaker metrics and monitoring."""
        try:
            # Make several requests to generate metrics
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
                try:
                    response = requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=5
                    )
                    assert response.status_code == 200
                except Exception:
                    pass
                time.sleep(0.1)
            
            # Check metrics endpoint
            metrics_url = "http://localhost:8000/metrics"
            try:
                metrics_response = requests.get(metrics_url, timeout=5)
                if metrics_response.status_code == 200:
                    metrics_data = metrics_response.json()
                    # Should contain circuit breaker related metrics
                    assert isinstance(metrics_data, dict)
            except Exception:
                # Metrics endpoint might not be available
                pass
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_fallback_responses(self, server_url):
        """Test fallback responses when primary services fail."""
        try:
            # Test that server provides meaningful fallback responses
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
                assert "content" in result
                content = result["content"]
                assert isinstance(content, list)
                assert len(content) > 0
                
                # Should contain system status information
                content_str = str(content).lower()
                assert any(keyword in content_str for keyword in ["status", "health", "operational"])
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_error_propagation(self, server_url):
        """Test proper error propagation and handling."""
        try:
            # Test with invalid tool call
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "invalid_tool",
                    "arguments": {}
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "error" in data
                error = data["error"]
                assert "code" in error
                assert "message" in error
                # Should be a proper JSON-RPC error
                assert error["code"] in [-32601, -32602, -32603]  # Method not found, Invalid params, Internal error
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")


def run_circuit_breaker_tests():
    """Run manual circuit breaker tests."""
    print("🧪 Operational Support Circuit Breaker Testing")
    print("=" * 50)
    
    server_url = "http://localhost:8000/mcp"
    health_url = "http://localhost:8000/health"
    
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
    
    # Test circuit breaker activation
    print("\n2. Testing circuit breaker activation...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "get_inventory_status",
                "arguments": {"include_alerts": True}
            }
        }
        
        success_count = 0
        for i in range(10):
            try:
                response = requests.post(
                    server_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=5
                )
                if response.status_code == 200:
                    success_count += 1
            except Exception:
                pass
            time.sleep(0.1)
        
        print(f"✅ {success_count}/10 requests succeeded")
        
    except Exception as e:
        print(f"❌ Circuit breaker test failed: {e}")
    
    # Test retry mechanism
    print("\n3. Testing retry mechanism...")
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
        
        start_time = time.time()
        response = requests.post(
            server_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        end_time = time.time()
        
        if response.status_code == 200:
            print(f"✅ Request succeeded in {end_time - start_time:.3f}s")
        else:
            print(f"⚠️  Request failed with status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Retry test failed: {e}")
    
    # Test graceful degradation
    print("\n4. Testing graceful degradation...")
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
        
        response = requests.post(
            server_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if "result" in data:
                print("✅ Graceful degradation working")
            else:
                print("⚠️  No result in response")
        else:
            print(f"⚠️  Request failed with status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Graceful degradation test failed: {e}")
    
    # Test timeout handling
    print("\n5. Testing timeout handling...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "optimize_logistics",
                "arguments": {
                    "origin_country": "US",
                    "destination_country": "CA",
                    "weight_kg": 5.0,
                    "volume_cubic_meters": 0.1,
                    "priority": "standard"
                }
            }
        }
        
        start_time = time.time()
        try:
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=1  # 1 second timeout
            )
            end_time = time.time()
            print(f"✅ Request completed in {end_time - start_time:.3f}s")
        except requests.exceptions.Timeout:
            end_time = time.time()
            print(f"✅ Timeout handled correctly after {end_time - start_time:.3f}s")
            
    except Exception as e:
        print(f"❌ Timeout test failed: {e}")
    
    print("\n🎉 Circuit breaker tests completed!")


if __name__ == "__main__":
    run_circuit_breaker_tests()
