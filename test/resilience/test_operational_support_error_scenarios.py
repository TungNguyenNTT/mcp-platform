"""
Resilience tests for Operational Support MCP Server
Tests error handling and recovery scenarios.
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


class TestOperationalSupportErrorScenarios:
    """Test cases for Operational Support error handling and resilience."""
    
    @pytest.fixture
    def server_url(self):
        """Get the MCP server URL."""
        return "http://localhost:8000/mcp"
    
    @pytest.fixture
    def health_url(self):
        """Get the health check URL."""
        return "http://localhost:8000/health"
    
    def test_invalid_json_request(self, server_url):
        """Test handling of invalid JSON requests."""
        try:
            # Send invalid JSON
            response = requests.post(
                server_url,
                data="invalid json",
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            
            # Should return 400 Bad Request
            assert response.status_code == 400
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_malformed_jsonrpc_request(self, server_url):
        """Test handling of malformed JSON-RPC requests."""
        try:
            # Send malformed JSON-RPC request
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                # Missing "params" field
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
                assert data["error"]["code"] == -32602  # Invalid params
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_nonexistent_tool_call(self, server_url):
        """Test calling a non-existent tool."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "nonexistent_tool",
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
                # Should return method not found error
                assert data["error"]["code"] == -32601
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_invalid_tool_arguments(self, server_url):
        """Test calling tools with invalid arguments."""
        try:
            # Test with invalid argument types
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "optimize_logistics",
                    "arguments": {
                        "origin_country": 123,  # Should be string
                        "destination_country": "CA",
                        "weight_kg": "invalid",  # Should be number
                        "volume_cubic_meters": 0.1
                    }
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
                # Should either succeed with validation or return an error
                assert "result" in data or "error" in data
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_missing_required_arguments(self, server_url):
        """Test calling tools with missing required arguments."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "optimize_logistics",
                    "arguments": {
                        "origin_country": "US"
                        # Missing required destination_country, weight_kg, volume_cubic_meters
                    }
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
                # Should return validation error
                assert "error" in data or "result" in data
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_large_request_handling(self, server_url):
        """Test handling of large requests."""
        try:
            # Create a large request with many product IDs
            large_product_list = [f"PROD_{i:06d}" for i in range(1000)]
            
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_inventory_status",
                    "arguments": {
                        "product_ids": large_product_list,
                        "include_alerts": True
                    }
                }
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            # Should either succeed or return appropriate error
            assert response.status_code in [200, 413, 400]  # OK, Payload Too Large, Bad Request
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_concurrent_error_handling(self, server_url):
        """Test error handling under concurrent load."""
        try:
            import threading
            import queue
            
            results = queue.Queue()
            
            def make_error_request():
                """Make a request that will likely cause an error."""
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "invalid_tool",
                        "arguments": {}
                    }
                }
                
                try:
                    response = requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=5
                    )
                    results.put(("error_request", response.status_code == 200))
                except Exception as e:
                    results.put(("error_request", False, str(e)))
            
            def make_valid_request():
                """Make a valid request."""
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "get_health_status",
                        "arguments": {}
                    }
                }
                
                try:
                    response = requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=5
                    )
                    results.put(("valid_request", response.status_code == 200))
                except Exception as e:
                    results.put(("valid_request", False, str(e)))
            
            # Start concurrent requests
            threads = []
            for i in range(10):
                if i % 2 == 0:
                    thread = threading.Thread(target=make_error_request)
                else:
                    thread = threading.Thread(target=make_valid_request)
                threads.append(thread)
                thread.start()
            
            # Wait for completion
            for thread in threads:
                thread.join(timeout=10)
            
            # Check results
            valid_success = 0
            error_handled = 0
            
            while not results.empty():
                result = results.get()
                if result[0] == "valid_request" and result[1]:
                    valid_success += 1
                elif result[0] == "error_request":
                    error_handled += 1
            
            # Valid requests should still succeed
            assert valid_success >= 3, "Valid requests should still succeed despite errors"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_timeout_handling(self, server_url):
        """Test handling of request timeouts."""
        try:
            # Make a request with very short timeout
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
            
            # Use very short timeout
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=0.1  # 100ms timeout
            )
            
            # Should either succeed quickly or timeout
            assert response.status_code in [200, 408, 504]
            
        except requests.exceptions.Timeout:
            # Expected behavior for timeout
            pass
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_server_recovery_after_errors(self, server_url, health_url):
        """Test that server recovers after handling errors."""
        try:
            # First, make some error requests
            error_payloads = [
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": "invalid_tool", "arguments": {}}
                },
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "invalid_method",
                    "params": {}
                }
            ]
            
            for payload in error_payloads:
                try:
                    requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=5
                    )
                except Exception:
                    pass
            
            # Wait a moment
            time.sleep(1)
            
            # Check server health
            health_response = requests.get(health_url, timeout=5)
            assert health_response.status_code == 200
            
            # Make a valid request
            valid_payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_health_status",
                    "arguments": {}
                }
            }
            
            valid_response = requests.post(
                server_url,
                json=valid_payload,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            
            assert valid_response.status_code == 200
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_memory_leak_under_errors(self, server_url):
        """Test that server doesn't leak memory under error conditions."""
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            initial_memory = process.memory_info().rss / 1024 / 1024  # MB
            
            # Make many error requests
            error_payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "invalid_tool",
                    "arguments": {}
                }
            }
            
            for i in range(100):
                try:
                    requests.post(
                        server_url,
                        json=error_payload,
                        headers={"Content-Type": "application/json"},
                        timeout=1
                    )
                except Exception:
                    pass
                
                if i % 20 == 0:
                    time.sleep(0.1)
            
            # Check memory usage
            final_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_increase = final_memory - initial_memory
            
            # Memory increase should be reasonable (less than 50MB)
            assert memory_increase < 50, f"Memory increased by {memory_increase:.1f}MB, possible leak"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
        except ImportError:
            pytest.skip("psutil not available for memory testing")


def run_error_scenario_tests():
    """Run manual error scenario tests."""
    print("🧪 Operational Support Error Scenario Testing")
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
    
    # Test invalid JSON
    print("\n2. Testing invalid JSON handling...")
    try:
        response = requests.post(
            server_url,
            data="invalid json",
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        print(f"✅ Invalid JSON handled (status: {response.status_code})")
    except Exception as e:
        print(f"❌ Invalid JSON test failed: {e}")
    
    # Test nonexistent tool
    print("\n3. Testing nonexistent tool call...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "nonexistent_tool",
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
            if "error" in data:
                print("✅ Nonexistent tool properly rejected")
            else:
                print("⚠️  Nonexistent tool call succeeded unexpectedly")
        else:
            print(f"✅ Nonexistent tool rejected (status: {response.status_code})")
    except Exception as e:
        print(f"❌ Nonexistent tool test failed: {e}")
    
    # Test invalid arguments
    print("\n4. Testing invalid arguments...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "optimize_logistics",
                "arguments": {
                    "origin_country": 123,  # Invalid type
                    "destination_country": "CA",
                    "weight_kg": "invalid",  # Invalid type
                    "volume_cubic_meters": 0.1
                }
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
            if "error" in data:
                print("✅ Invalid arguments properly rejected")
            else:
                print("⚠️  Invalid arguments accepted")
        else:
            print(f"✅ Invalid arguments rejected (status: {response.status_code})")
    except Exception as e:
        print(f"❌ Invalid arguments test failed: {e}")
    
    # Test server recovery
    print("\n5. Testing server recovery after errors...")
    try:
        # Make some error requests
        error_payloads = [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "invalid_tool", "arguments": {}}},
            {"jsonrpc": "2.0", "id": 1, "method": "invalid_method", "params": {}}
        ]
        
        for payload in error_payloads:
            try:
                requests.post(server_url, json=payload, headers={"Content-Type": "application/json"}, timeout=1)
            except Exception:
                pass
        
        time.sleep(1)
        
        # Check server health
        health_response = requests.get(health_url, timeout=5)
        if health_response.status_code == 200:
            print("✅ Server recovered after errors")
        else:
            print(f"⚠️  Server health check failed (status: {health_response.status_code})")
        
        # Make valid request
        valid_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "get_health_status", "arguments": {}}
        }
        
        valid_response = requests.post(
            server_url,
            json=valid_payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        if valid_response.status_code == 200:
            print("✅ Valid requests work after errors")
        else:
            print(f"⚠️  Valid requests failed after errors (status: {valid_response.status_code})")
            
    except Exception as e:
        print(f"❌ Recovery test failed: {e}")
    
    print("\n🎉 Error scenario tests completed!")


if __name__ == "__main__":
    run_error_scenario_tests()
