"""
Load Tests for Platform BI MCP Server

This module contains performance and load tests for the Platform BI MCP server,
including HTTP endpoint load testing, concurrent user simulation, and server performance benchmarks.
"""

import asyncio
import pytest
import time
import httpx
from datetime import datetime, date, timedelta
from decimal import Decimal
from uuid import UUID
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import AsyncMock, MagicMock, patch

from bases.mcp.platform_bi.core import PlatformBIMCPServer, create_platform_bi_server


class TestPlatformBIServerLoadPerformance:
    """Load and performance tests for Platform BI MCP Server."""
    
    @pytest.fixture
    def server(self):
        """Create a test server instance."""
        return create_platform_bi_server()
    
    @pytest.fixture
    def sample_tool_requests(self):
        """Create sample tool requests for load testing."""
        return {
            'get_sales_dashboard': {
                'start_date': '2024-12-01',
                'end_date': '2024-12-31',
                'customer_id': None,
                'product_id': None,
                'currency': 'USD'
            },
            'analyze_revenue_trends': {
                'start_date': '2024-12-01',
                'end_date': '2024-12-31',
                'analysis_type': 'monthly',
                'include_forecast': True,
                'forecast_periods': 30
            },
            'get_customer_analytics': {
                'customer_id': None,
                'segment': None,
                'analysis_type': 'segment',
                'include_predictions': True
            },
            'calculate_roi': {
                'start_date': '2024-12-01',
                'end_date': '2024-12-31',
                'campaign_id': None,
                'include_comparison': True
            },
            'generate_business_report': {
                'report_type': 'monthly',
                'start_date': '2024-12-01',
                'end_date': '2024-12-31',
                'include_charts': True,
                'format': 'json'
            }
        }
    
    @pytest.mark.asyncio
    async def test_sales_dashboard_tool_load_performance(self, server, sample_tool_requests):
        """Test sales dashboard tool performance under load."""
        request_args = sample_tool_requests['get_sales_dashboard']
        
        # Test single tool call performance
        start_time = time.time()
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func(**request_args)
        single_request_time = time.time() - start_time
        
        # Performance assertions
        assert single_request_time < 2.5, f"Single tool call took {single_request_time:.2f}s, expected < 2.5s"
        assert result is not None
        assert "total_revenue" in result
    
    @pytest.mark.asyncio
    async def test_concurrent_tool_requests(self, server, sample_tool_requests):
        """Test concurrent tool requests."""
        request_args = sample_tool_requests['get_sales_dashboard']
        concurrent_requests = 10
        
        # Execute concurrent tool calls
        start_time = time.time()
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        
        tasks = [tool_func(**request_args) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Performance assertions
        assert len(results) == concurrent_requests
        assert total_time < 6.0, f"Concurrent tool calls took {total_time:.2f}s, expected < 6.0s"
        
        # Verify all results are valid
        for result in results:
            assert result is not None
            assert "total_revenue" in result
            assert result["total_revenue"] > 0
    
    @pytest.mark.asyncio
    async def test_mixed_tool_workload_performance(self, server, sample_tool_requests):
        """Test mixed tool workload performance."""
        tools = await server.mcp.get_tools()
        
        # Create mixed workload with different tools
        tasks = []
        
        # Sales dashboard requests
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        tasks.extend([tool_func(**sample_tool_requests['get_sales_dashboard']) for _ in range(2)])
        
        # Revenue analysis requests
        tool_func = tools.get("analyze_revenue_trends")
        if tool_func:
            tool_func = tool_func.fn
        tasks.extend([tool_func(**sample_tool_requests['analyze_revenue_trends']) for _ in range(2)])
        
        # Customer analytics requests
        tool_func = tools.get("get_customer_analytics")
        if tool_func:
            tool_func = tool_func.fn
        tasks.extend([tool_func(**sample_tool_requests['get_customer_analytics']) for _ in range(2)])
        
        # Execute mixed workload
        start_time = time.time()
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Performance assertions
        assert len(results) == 6
        assert total_time < 10.0, f"Mixed workload took {total_time:.2f}s, expected < 10.0s"
        
        # Verify all results are valid
        for result in results:
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_high_concurrency_tool_requests(self, server, sample_tool_requests):
        """Test high concurrency tool requests."""
        request_args = sample_tool_requests['get_sales_dashboard']
        concurrent_requests = 50
        
        # Execute high concurrency tool calls
        start_time = time.time()
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        
        tasks = [tool_func(**request_args) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Performance assertions
        assert len(results) == concurrent_requests
        assert total_time < 15.0, f"High concurrency took {total_time:.2f}s, expected < 15.0s"
        
        # Calculate average response time
        avg_response_time = total_time / concurrent_requests
        assert avg_response_time < 0.8, f"Average response time {avg_response_time:.2f}s, expected < 0.8s"
    
    @pytest.mark.asyncio
    async def test_tool_response_time_consistency(self, server, sample_tool_requests):
        """Test tool response time consistency across multiple calls."""
        request_args = sample_tool_requests['get_sales_dashboard']
        num_requests = 15
        response_times = []
        
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        
        # Execute multiple tool calls and measure response times
        for _ in range(num_requests):
            start_time = time.time()
            result = await tool_func(**request_args)
            response_time = time.time() - start_time
            response_times.append(response_time)
            assert result is not None
            assert "total_revenue" in result
        
        # Calculate statistics
        avg_response_time = sum(response_times) / len(response_times)
        max_response_time = max(response_times)
        min_response_time = min(response_times)
        
        # Consistency assertions
        assert avg_response_time < 1.5, f"Average response time {avg_response_time:.2f}s, expected < 1.5s"
        assert max_response_time < 3.0, f"Max response time {max_response_time:.2f}s, expected < 3.0s"
        assert min_response_time > 0.01, f"Min response time {min_response_time:.2f}s, expected > 0.01s"
        
        # Check for outliers (response times > 2x average)
        outliers = [rt for rt in response_times if rt > 2 * avg_response_time]
        assert len(outliers) <= 2, f"Too many outliers: {len(outliers)} out of {num_requests}"
    
    @pytest.mark.asyncio
    async def test_server_initialization_performance(self):
        """Test server initialization performance."""
        # Measure server creation time
        start_time = time.time()
        server = create_platform_bi_server()
        init_time = time.time() - start_time
        
        # Performance assertions
        assert init_time < 1.0, f"Server initialization took {init_time:.2f}s, expected < 1.0s"
        assert server is not None
        assert hasattr(server, 'mcp')
        assert hasattr(server, 'service')
    
    @pytest.mark.asyncio
    async def test_tools_enumeration_performance(self, server):
        """Test tools enumeration performance."""
        # Measure tools enumeration time
        start_time = time.time()
        tools = await server.mcp.get_tools()
        enum_time = time.time() - start_time
        
        # Performance assertions
        assert enum_time < 0.5, f"Tools enumeration took {enum_time:.2f}s, expected < 0.5s"
        assert tools is not None
        assert len(tools) >= 10  # Should have multiple tools
        
        # Verify expected tools are present
        expected_tools = [
            "get_sales_dashboard",
            "analyze_revenue_trends",
            "get_customer_analytics",
            "calculate_roi",
            "generate_business_report"
        ]
        for tool_name in expected_tools:
            assert tool_name in tools, f"Expected tool {tool_name} not found"
    
    @pytest.mark.asyncio
    async def test_memory_usage_under_tool_load(self, server, sample_tool_requests):
        """Test memory usage under tool load."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        
        # Execute multiple tool calls
        request_args = sample_tool_requests['get_sales_dashboard']
        tasks = [tool_func(**request_args) for _ in range(25)]
        results = await asyncio.gather(*tasks)
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory usage assertions
        assert memory_increase < 150, f"Memory increased by {memory_increase:.2f}MB, expected < 150MB"
        assert len(results) == 25
        
        # Verify all results are valid
        for result in results:
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_error_handling_under_load(self, server):
        """Test error handling under load with invalid tool calls."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        
        # Create invalid request
        invalid_request = {
            'start_date': 'invalid-date',
            'end_date': '2024-12-31',
            'currency': 'USD'
        }
        
        concurrent_requests = 5
        
        # Execute concurrent invalid tool calls
        start_time = time.time()
        tasks = [tool_func(**invalid_request) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        total_time = time.time() - start_time
        
        # Error handling assertions
        assert len(results) == concurrent_requests
        assert total_time < 4.0, f"Error handling took {total_time:.2f}s, expected < 4.0s"
        
        # Some requests might succeed with default values, others might raise exceptions
        # The important thing is that the server doesn't crash
        for result in results:
            # Result should either be a valid response or an exception
            assert result is not None or isinstance(result, Exception)
    
    @pytest.mark.asyncio
    async def test_server_health_under_load(self, server, sample_tool_requests):
        """Test server health under load."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        
        # Execute load test
        request_args = sample_tool_requests['get_sales_dashboard']
        concurrent_requests = 20
        
        start_time = time.time()
        tasks = [tool_func(**request_args) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Verify server is still healthy after load
        is_ready = await server.is_ready()
        metrics = await server.get_metrics()
        
        # Health assertions
        assert is_ready is True, "Server should be ready after load test"
        assert metrics is not None
        assert "mcp_requests_total" in metrics
        assert len(results) == concurrent_requests
        
        # All requests should complete successfully
        for result in results:
            assert result is not None
            assert "total_revenue" in result


class TestPlatformBIServerScalability:
    """Scalability tests for Platform BI MCP Server."""
    
    @pytest.fixture
    def server(self):
        """Create a test server instance."""
        return create_platform_bi_server()
    
    @pytest.mark.asyncio
    async def test_scalability_with_increasing_tool_load(self, server):
        """Test scalability with increasing tool load."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        
        request_args = {
            'start_date': '2024-12-01',
            'end_date': '2024-12-31',
            'currency': 'USD'
        }
        
        load_levels = [1, 5, 10, 20, 30]
        response_times = []
        
        for load in load_levels:
            start_time = time.time()
            tasks = [tool_func(**request_args) for _ in range(load)]
            results = await asyncio.gather(*tasks)
            total_time = time.time() - start_time
            
            avg_response_time = total_time / load
            response_times.append(avg_response_time)
            
            # Verify all requests completed successfully
            assert len(results) == load
            for result in results:
                assert result is not None
                assert "total_revenue" in result
        
        # Scalability assertions
        # Response time should not increase dramatically with load
        max_response_time = max(response_times)
        min_response_time = min(response_times)
        
        # Allow some increase but not more than 4x
        assert max_response_time < 4 * min_response_time, \
            f"Response time increased too much: {max_response_time:.2f}s vs {min_response_time:.2f}s"
    
    @pytest.mark.asyncio
    async def test_resource_utilization_under_tool_load(self, server):
        """Test resource utilization under tool load."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        
        # Baseline measurements
        baseline_cpu = process.cpu_percent()
        baseline_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        
        request_args = {
            'start_date': '2024-12-01',
            'end_date': '2024-12-31',
            'currency': 'USD'
        }
        
        # Execute load test
        concurrent_requests = 25
        start_time = time.time()
        tasks = [tool_func(**request_args) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Resource utilization measurements
        peak_cpu = process.cpu_percent()
        peak_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Resource utilization assertions
        assert len(results) == concurrent_requests
        assert total_time < 12.0, f"Load test took {total_time:.2f}s, expected < 12.0s"
        
        # Memory usage should be reasonable
        memory_increase = peak_memory - baseline_memory
        assert memory_increase < 250, f"Memory increased by {memory_increase:.2f}MB, expected < 250MB"
        
        # CPU usage should be reasonable (allow for measurement variability)
        assert peak_cpu < 100, f"Peak CPU usage {peak_cpu}%, expected < 100%"
    
    @pytest.mark.asyncio
    async def test_concurrent_different_tools_performance(self, server):
        """Test performance with concurrent different tool calls."""
        tools = await server.mcp.get_tools()
        
        # Create tasks for different tools
        tasks = []
        
        # Sales dashboard
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        tasks.append(tool_func(
            start_date='2024-12-01',
            end_date='2024-12-31',
            currency='USD'
        ))
        
        # Revenue analysis
        tool_func = tools.get("analyze_revenue_trends")
        if tool_func:
            tool_func = tool_func.fn
        tasks.append(tool_func(
            start_date='2024-12-01',
            end_date='2024-12-31',
            analysis_type='monthly',
            include_forecast=True,
            forecast_periods=30
        ))
        
        # Customer analytics
        tool_func = tools.get("get_customer_analytics")
        if tool_func:
            tool_func = tool_func.fn
        tasks.append(tool_func(
            customer_id=None,
            segment=None,
            analysis_type='segment',
            include_predictions=True
        ))
        
        # ROI calculation
        tool_func = tools.get("calculate_roi")
        if tool_func:
            tool_func = tool_func.fn
        tasks.append(tool_func(
            start_date='2024-12-01',
            end_date='2024-12-31',
            campaign_id=None,
            include_comparison=True
        ))
        
        # Execute concurrent different tool calls
        start_time = time.time()
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Performance assertions
        assert len(results) == 4
        assert total_time < 8.0, f"Concurrent different tools took {total_time:.2f}s, expected < 8.0s"
        
        # Verify all results are valid
        for result in results:
            assert result is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
