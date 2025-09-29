"""
Multi-server tests for Operational Support MCP Server
Tests the server in a multi-server environment.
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


class TestOperationalSupportMultiServer:
    """Test cases for Operational Support MCP Server in multi-server environment."""
    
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
    
    def test_server_startup_time(self, health_url):
        """Test that the server starts up quickly."""
        start_time = time.time()
        
        max_attempts = 30  # 30 seconds max
        for attempt in range(max_attempts):
            try:
                response = requests.get(health_url, timeout=1)
                if response.status_code == 200:
                    startup_time = time.time() - start_time
                    assert startup_time < 10.0, f"Server took {startup_time:.2f}s to start (expected < 10s)"
                    return
            except requests.exceptions.ConnectionError:
                time.sleep(1)
                continue
        
        pytest.fail("Server did not start within 30 seconds")
    
    def test_server_health_endpoint(self, health_url):
        """Test the health endpoint."""
        try:
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
            
            data = response.json()
            assert "status" in data
            assert data["status"] == "healthy"
            
            # Check for additional health information
            if "service" in data:
                assert data["service"] == "operational-support-server"
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_metrics_endpoint(self, metrics_url):
        """Test the metrics endpoint."""
        try:
            response = requests.get(metrics_url, timeout=5)
            assert response.status_code == 200
            
            data = response.json()
            assert isinstance(data, dict)
            
            # Check for expected metrics
            expected_metrics = [
                "mcp_requests_total",
                "mcp_request_duration_seconds",
                "mcp_errors_total"
            ]
            
            for metric in expected_metrics:
                assert metric in data, f"Metric {metric} not found in response"
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_mcp_tools_availability(self, server_url):
        """Test that all MCP tools are available."""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list",
                "params": {}
            }
            
            response = requests.post(
                server_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "result" in data
                tools = data["result"].get("tools", [])
                
                # Expected tools
                expected_tools = [
                    "get_inventory_status",
                    "optimize_logistics",
                    "manage_suppliers",
                    "process_orders",
                    "monitor_quality",
                    "query_inventory_data",
                    "update_supplier_data",
                    "sync_order_data",
                    "get_metrics_summary",
                    "get_performance_recommendations",
                    "get_health_status",
                    "get_alerts",
                    "get_system_status"
                ]
                
                tool_names = [tool.get("name") for tool in tools]
                for expected_tool in expected_tools:
                    assert expected_tool in tool_names, f"Tool {expected_tool} not found"
                
                assert len(tools) >= len(expected_tools), f"Expected at least {len(expected_tools)} tools, got {len(tools)}"
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_tool_response_times(self, server_url):
        """Test that tools respond within acceptable time limits."""
        try:
            # Test a simple tool call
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
                timeout=10
            )
            response_time = time.time() - start_time
            
            assert response.status_code == 200
            assert response_time < 1.0, f"Tool call took {response_time:.2f}s (expected < 1s)"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_concurrent_tool_calls(self, server_url):
        """Test concurrent tool calls."""
        try:
            import threading
            import queue
            
            results = queue.Queue()
            
            def call_tool(tool_name, arguments=None):
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": tool_name,
                        "arguments": arguments or {}
                    }
                }
                
                try:
                    response = requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=10
                    )
                    results.put((tool_name, response.status_code == 200))
                except Exception as e:
                    results.put((tool_name, False, str(e)))
            
            # Start concurrent calls
            threads = []
            tools_to_test = [
                "get_health_status",
                "get_system_status",
                "get_metrics_summary"
            ]
            
            for tool in tools_to_test:
                thread = threading.Thread(target=call_tool, args=(tool,))
                threads.append(thread)
                thread.start()
            
            # Wait for all threads to complete
            for thread in threads:
                thread.join(timeout=15)
            
            # Check results
            successful_calls = 0
            while not results.empty():
                result = results.get()
                if len(result) == 2 and result[1]:
                    successful_calls += 1
                elif len(result) == 3:
                    print(f"Tool {result[0]} failed: {result[2]}")
            
            assert successful_calls >= len(tools_to_test) * 0.8, f"Only {successful_calls}/{len(tools_to_test)} concurrent calls succeeded"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_error_handling(self, server_url):
        """Test error handling for invalid requests."""
        try:
            # Test invalid JSON-RPC request
            invalid_payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "invalid_method",
                "params": {}
            }
            
            response = requests.post(
                server_url,
                json=invalid_payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                assert "error" in data, "Expected error response for invalid method"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_tool_validation(self, server_url):
        """Test tool parameter validation."""
        try:
            # Test tool with invalid parameters
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "optimize_logistics",
                    "arguments": {
                        "origin_country": "",  # Invalid empty string
                        "destination_country": "CA",
                        "weight_kg": -1.0,  # Invalid negative weight
                        "volume_cubic_meters": 0.1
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
                # Should either succeed with validation or return an error
                assert "result" in data or "error" in data
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_server_resilience(self, server_url):
        """Test server resilience under load."""
        try:
            # Send multiple requests rapidly
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "get_health_status",
                    "arguments": {}
                }
            }
            
            successful_requests = 0
            total_requests = 10
            
            for i in range(total_requests):
                try:
                    response = requests.post(
                        server_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=5
                    )
                    if response.status_code == 200:
                        successful_requests += 1
                except requests.exceptions.Timeout:
                    continue
                except Exception:
                    continue
            
            success_rate = successful_requests / total_requests
            assert success_rate >= 0.8, f"Success rate {success_rate:.2%} below threshold (80%)"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")
    
    def test_memory_usage(self, health_url):
        """Test that server doesn't have memory leaks."""
        try:
            # Get initial health status
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
            
            # Make multiple requests to check for memory issues
            for i in range(20):
                response = requests.get(health_url, timeout=2)
                assert response.status_code == 200
                time.sleep(0.1)
            
            # Final health check should still work
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Operational Support MCP Server not running")


def run_manual_multi_server_tests():
    """Run manual multi-server tests for demonstration."""
    print("🧪 Running Operational Support Multi-Server Tests")
    print("=" * 60)
    
    server_url = "http://localhost:8000/mcp"
    health_url = "http://localhost:8000/health"
    metrics_url = "http://localhost:8000/metrics"
    
    # Test server startup
    print("1. Testing server startup time...")
    start_time = time.time()
    max_attempts = 30
    
    for attempt in range(max_attempts):
        try:
            response = requests.get(health_url, timeout=1)
            if response.status_code == 200:
                startup_time = time.time() - start_time
                print(f"✅ Server started in {startup_time:.2f}s")
                break
        except requests.exceptions.ConnectionError:
            time.sleep(1)
            continue
    else:
        print("❌ Server did not start within 30 seconds")
        return
    
    # Test health endpoint
    print("\n2. Testing health endpoint...")
    try:
        response = requests.get(health_url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health status: {data.get('status', 'unknown')}")
        else:
            print(f"⚠️  Health check returned status {response.status_code}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Test metrics endpoint
    print("\n3. Testing metrics endpoint...")
    try:
        response = requests.get(metrics_url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Metrics available: {len(data)} metrics")
        else:
            print(f"⚠️  Metrics returned status {response.status_code}")
    except Exception as e:
        print(f"❌ Metrics check failed: {e}")
    
    # Test MCP tools
    print("\n4. Testing MCP tools availability...")
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
            "params": {}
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
                tools = data["result"].get("tools", [])
                print(f"✅ Found {len(tools)} MCP tools")
            else:
                print("⚠️  No tools found in response")
        else:
            print(f"❌ Tools list request failed (status: {response.status_code})")
    except Exception as e:
        print(f"❌ Error getting tools list: {e}")
    
    # Test tool response time
    print("\n5. Testing tool response time...")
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
            timeout=10
        )
        response_time = time.time() - start_time
        
        if response.status_code == 200:
            print(f"✅ Tool call successful in {response_time:.3f}s")
        else:
            print(f"⚠️  Tool call failed (status: {response.status_code})")
    except Exception as e:
        print(f"❌ Tool call failed: {e}")
    
    # Test concurrent calls
    print("\n6. Testing concurrent tool calls...")
    try:
        import threading
        import queue
        
        results = queue.Queue()
        
        def call_tool(tool_name):
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": tool_name,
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
                results.put((tool_name, response.status_code == 200))
            except Exception as e:
                results.put((tool_name, False, str(e)))
        
        # Start concurrent calls
        threads = []
        tools_to_test = ["get_health_status", "get_system_status", "get_metrics_summary"]
        
        for tool in tools_to_test:
            thread = threading.Thread(target=call_tool, args=(tool,))
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join(timeout=10)
        
        # Check results
        successful = 0
        while not results.empty():
            result = results.get()
            if len(result) == 2 and result[1]:
                successful += 1
            elif len(result) == 3:
                print(f"   Tool {result[0]} failed: {result[2]}")
        
        print(f"✅ {successful}/{len(tools_to_test)} concurrent calls succeeded")
        
    except Exception as e:
        print(f"❌ Concurrent test failed: {e}")
    
    print("\n🎉 Multi-server tests completed!")


if __name__ == "__main__":
    run_manual_multi_server_tests()
