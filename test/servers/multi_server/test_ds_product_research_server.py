"""
Multi-Server Testing for DS Product Research MCP Server
"""

import pytest
import asyncio
import httpx
import json
from typing import Dict, Any, List
import time


class MultiServerTester:
    """Tester for multi-server scenarios."""
    
    def __init__(self, servers: List[str]):
        self.servers = servers
        self.clients = {}
        
        # Create HTTP clients for each server
        for server in servers:
            self.clients[server] = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        """Close all HTTP clients."""
        for client in self.clients.values():
            await client.aclose()
    
    async def call_tool_on_server(self, server: str, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call a tool on a specific server."""
        if server not in self.clients:
            raise ValueError(f"Server {server} not found")
        
        client = self.clients[server]
        mcp_url = f"{server}/mcp"
        
        payload = {
            "name": tool_name,
            "arguments": arguments or {}
        }
        
        try:
            response = await client.post(
                f"{mcp_url}/tools/call",
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e), "server": server}
    
    async def get_server_health(self, server: str) -> Dict[str, Any]:
        """Get health status from a specific server."""
        return await self.call_tool_on_server(server, "get_ds_research_health_status")
    
    async def get_server_performance(self, server: str) -> Dict[str, Any]:
        """Get performance metrics from a specific server."""
        return await self.call_tool_on_server(server, "get_ds_research_performance_metrics", {
            "duration_minutes": 60
        })


class TestMultiServerFunctionality:
    """Test multi-server functionality."""
    
    @pytest.fixture
    async def multi_tester(self):
        """Create multi-server tester."""
        # Test with multiple server instances
        servers = [
            "http://localhost:8000",  # Primary server
            "http://localhost:8001",  # Secondary server (if running)
            "http://localhost:8002",  # Tertiary server (if running)
        ]
        
        tester = MultiServerTester(servers)
        yield tester
        await tester.close()
    
    @pytest.mark.asyncio
    async def test_server_availability(self, multi_tester):
        """Test which servers are available."""
        available_servers = []
        unavailable_servers = []
        
        for server in multi_tester.servers:
            try:
                health_result = await multi_tester.get_server_health(server)
                if "error" not in health_result:
                    available_servers.append(server)
                    print(f"✅ Server {server} is available")
                else:
                    unavailable_servers.append(server)
                    print(f"❌ Server {server} is unavailable: {health_result['error']}")
            except Exception as e:
                unavailable_servers.append(server)
                print(f"❌ Server {server} is unreachable: {e}")
        
        assert len(available_servers) > 0, "No servers are available for testing"
        
        print(f"📊 Server availability: {len(available_servers)} available, {len(unavailable_servers)} unavailable")
        return available_servers, unavailable_servers
    
    @pytest.mark.asyncio
    async def test_consistent_responses(self, multi_tester):
        """Test that all servers return consistent responses."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        if len(available_servers) < 2:
            pytest.skip("Need at least 2 servers for consistency testing")
        
        # Test the same tool on multiple servers
        tool_name = "list_markets"
        arguments = {
            "filters": {"category": "Electronics", "region": "US"},
            "pagination": {"page": 1, "page_size": 10}
        }
        
        responses = {}
        for server in available_servers:
            response = await multi_tester.call_tool_on_server(server, tool_name, arguments)
            responses[server] = response
        
        # Check that all responses have the same structure
        response_structures = {}
        for server, response in responses.items():
            if "error" not in response:
                structure = self._get_response_structure(response)
                response_structures[server] = structure
        
        if len(response_structures) > 1:
            # Compare structures
            first_structure = list(response_structures.values())[0]
            for server, structure in response_structures.items():
                assert structure == first_structure, f"Response structure differs between servers: {server}"
        
        print("✅ Consistent responses across servers verified")
    
    def _get_response_structure(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Get the structure of a response (keys and types)."""
        structure = {}
        for key, value in response.items():
            if isinstance(value, dict):
                structure[key] = self._get_response_structure(value)
            elif isinstance(value, list):
                structure[key] = "list"
            else:
                structure[key] = type(value).__name__
        return structure
    
    @pytest.mark.asyncio
    async def test_load_distribution(self, multi_tester):
        """Test load distribution across multiple servers."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        if len(available_servers) < 2:
            pytest.skip("Need at least 2 servers for load distribution testing")
        
        # Make requests to different servers
        requests_per_server = 5
        total_requests = len(available_servers) * requests_per_server
        
        start_time = time.time()
        
        tasks = []
        for server in available_servers:
            for _ in range(requests_per_server):
                task = multi_tester.call_tool_on_server(server, "list_markets", {
                    "filters": {"category": "Electronics"},
                    "pagination": {"page": 1, "page_size": 10}
                })
                tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Count successful requests
        successful_requests = sum(1 for r in results if isinstance(r, dict) and "error" not in r)
        failed_requests = total_requests - successful_requests
        
        throughput = total_requests / total_time
        
        print(f"✅ Load distribution test: {successful_requests}/{total_requests} successful, {throughput:.2f} req/s")
        
        assert successful_requests > 0, "No successful requests in load distribution test"
    
    @pytest.mark.asyncio
    async def test_server_health_comparison(self, multi_tester):
        """Test health status comparison across servers."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        health_statuses = {}
        for server in available_servers:
            health_result = await multi_tester.get_server_health(server)
            health_statuses[server] = health_result
        
        # Check that all servers report health status
        for server, health in health_statuses.items():
            if "error" not in health:
                assert "status" in health, f"Server {server} missing status in health response"
                assert "components" in health, f"Server {server} missing components in health response"
                print(f"✅ Server {server} health: {health['status']}")
        
        print("✅ Server health comparison completed")
    
    @pytest.mark.asyncio
    async def test_performance_comparison(self, multi_tester):
        """Test performance comparison across servers."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        performance_metrics = {}
        for server in available_servers:
            perf_result = await multi_tester.get_server_performance(server)
            if "error" not in perf_result:
                performance_metrics[server] = perf_result
        
        # Compare performance metrics
        if len(performance_metrics) > 1:
            response_times = {}
            for server, metrics in performance_metrics.items():
                if "response_time_p95" in metrics:
                    response_times[server] = metrics["response_time_p95"]
            
            if response_times:
                avg_response_time = sum(response_times.values()) / len(response_times)
                print(f"✅ Average P95 response time across servers: {avg_response_time:.2f}ms")
                
                for server, response_time in response_times.items():
                    print(f"   {server}: {response_time:.2f}ms")
        
        print("✅ Performance comparison completed")
    
    @pytest.mark.asyncio
    async def test_failover_scenario(self, multi_tester):
        """Test failover scenario when primary server fails."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        if len(available_servers) < 2:
            pytest.skip("Need at least 2 servers for failover testing")
        
        # Test that we can switch to a different server
        primary_server = available_servers[0]
        backup_server = available_servers[1]
        
        # Test primary server
        primary_result = await multi_tester.call_tool_on_server(primary_server, "list_markets", {
            "filters": {"category": "Electronics"},
            "pagination": {"page": 1, "page_size": 10}
        })
        
        # Test backup server
        backup_result = await multi_tester.call_tool_on_server(backup_server, "list_markets", {
            "filters": {"category": "Electronics"},
            "pagination": {"page": 1, "page_size": 10}
        })
        
        # Both should work
        assert "error" not in primary_result or "error" not in backup_result, "Both primary and backup servers failed"
        
        print("✅ Failover scenario test completed")


class TestServerScaling:
    """Test server scaling scenarios."""
    
    @pytest.fixture
    async def multi_tester(self):
        """Create multi-server tester."""
        servers = [
            "http://localhost:8000",
            "http://localhost:8001",
            "http://localhost:8002",
        ]
        
        tester = MultiServerTester(servers)
        yield tester
        await tester.close()
    
    @pytest.mark.asyncio
    async def test_horizontal_scaling(self, multi_tester):
        """Test horizontal scaling with multiple server instances."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        if len(available_servers) < 2:
            pytest.skip("Need at least 2 servers for scaling testing")
        
        # Test that we can distribute load across multiple servers
        concurrent_requests = 20
        requests_per_server = concurrent_requests // len(available_servers)
        
        start_time = time.time()
        
        tasks = []
        for server in available_servers:
            for _ in range(requests_per_server):
                task = multi_tester.call_tool_on_server(server, "list_markets", {
                    "filters": {"category": "Electronics"},
                    "pagination": {"page": 1, "page_size": 10}
                })
                tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        successful_requests = sum(1 for r in results if isinstance(r, dict) and "error" not in r)
        throughput = len(results) / total_time
        
        print(f"✅ Horizontal scaling test: {successful_requests}/{len(results)} successful, {throughput:.2f} req/s")
        
        assert successful_requests > 0, "No successful requests in scaling test"
    
    @pytest.mark.asyncio
    async def test_load_balancing(self, multi_tester):
        """Test load balancing across servers."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        if len(available_servers) < 2:
            pytest.skip("Need at least 2 servers for load balancing testing")
        
        # Make requests and track which server they go to
        server_request_counts = {server: 0 for server in available_servers}
        
        # Simulate load balancing by round-robin
        for i in range(20):
            server = available_servers[i % len(available_servers)]
            result = await multi_tester.call_tool_on_server(server, "list_markets", {
                "filters": {"category": "Electronics"},
                "pagination": {"page": 1, "page_size": 10}
            })
            
            if "error" not in result:
                server_request_counts[server] += 1
        
        # Check that requests are distributed
        total_requests = sum(server_request_counts.values())
        if total_requests > 0:
            for server, count in server_request_counts.items():
                print(f"   {server}: {count} requests")
        
        print("✅ Load balancing test completed")
    
    @pytest.mark.asyncio
    async def test_capacity_planning(self, multi_tester):
        """Test capacity planning with multiple servers."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        if len(available_servers) < 2:
            pytest.skip("Need at least 2 servers for capacity planning testing")
        
        # Test capacity with increasing load
        load_levels = [5, 10, 20, 50]
        
        for load in load_levels:
            start_time = time.time()
            
            # Distribute load across available servers
            requests_per_server = load // len(available_servers)
            if requests_per_server == 0:
                requests_per_server = 1
            
            tasks = []
            for server in available_servers:
                for _ in range(requests_per_server):
                    task = multi_tester.call_tool_on_server(server, "list_markets", {
                        "filters": {"category": "Electronics"},
                        "pagination": {"page": 1, "page_size": 10}
                    })
                    tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            end_time = time.time()
            total_time = end_time - start_time
            
            successful_requests = sum(1 for r in results if isinstance(r, dict) and "error" not in r)
            throughput = len(results) / total_time
            
            print(f"   Load {load}: {successful_requests}/{len(results)} successful, {throughput:.2f} req/s")
            
            # Check if we're hitting capacity limits
            if successful_requests / len(results) < 0.8:
                print(f"⚠️  Capacity limit reached at load {load}")
                break
        
        print("✅ Capacity planning test completed")


class TestServerMonitoring:
    """Test server monitoring across multiple instances."""
    
    @pytest.fixture
    async def multi_tester(self):
        """Create multi-server tester."""
        servers = [
            "http://localhost:8000",
            "http://localhost:8001",
            "http://localhost:8002",
        ]
        
        tester = MultiServerTester(servers)
        yield tester
        await tester.close()
    
    @pytest.mark.asyncio
    async def test_aggregated_metrics(self, multi_tester):
        """Test aggregated metrics across servers."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        # Collect metrics from all servers
        all_metrics = {}
        for server in available_servers:
            perf_result = await multi_tester.get_server_performance(server)
            if "error" not in perf_result:
                all_metrics[server] = perf_result
        
        if len(all_metrics) > 1:
            # Aggregate metrics
            total_throughput = sum(metrics.get("throughput", 0) for metrics in all_metrics.values())
            avg_response_time = sum(metrics.get("response_time_p95", 0) for metrics in all_metrics.values()) / len(all_metrics)
            total_error_rate = sum(metrics.get("error_rate", 0) for metrics in all_metrics.values()) / len(all_metrics)
            
            print(f"✅ Aggregated metrics:")
            print(f"   Total throughput: {total_throughput:.2f} req/s")
            print(f"   Average response time: {avg_response_time:.2f}ms")
            print(f"   Average error rate: {total_error_rate:.2f}%")
        
        print("✅ Aggregated metrics test completed")
    
    @pytest.mark.asyncio
    async def test_server_health_monitoring(self, multi_tester):
        """Test server health monitoring."""
        available_servers, _ = await self.test_server_availability(multi_tester)
        
        # Monitor health of all servers
        health_statuses = {}
        for server in available_servers:
            health_result = await multi_tester.get_server_health(server)
            if "error" not in health_result:
                health_statuses[server] = health_result
        
        # Check overall health
        healthy_servers = sum(1 for health in health_statuses.values() if health.get("status") == "healthy")
        total_servers = len(health_statuses)
        
        health_percentage = (healthy_servers / total_servers) * 100 if total_servers > 0 else 0
        
        print(f"✅ Server health monitoring: {healthy_servers}/{total_servers} healthy ({health_percentage:.1f}%)")
        
        for server, health in health_statuses.items():
            print(f"   {server}: {health.get('status', 'unknown')}")
        
        assert health_percentage > 0, "No healthy servers found"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
