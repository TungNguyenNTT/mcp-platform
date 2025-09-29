"""
Monitoring and Metrics Tests for DS Product Research MCP Server
"""

import pytest
import asyncio
import httpx
import json
import time
from typing import Dict, Any, List
from dataclasses import dataclass
import statistics


@dataclass
class MetricData:
    """Container for metric data."""
    name: str
    value: float
    timestamp: str
    labels: Dict[str, str] = None


class MetricsCollector:
    """Collects metrics from DS Product Research MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.client = httpx.AsyncClient(timeout=30.0)
        self.metrics: List[MetricData] = []
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call a tool and collect timing metrics."""
        payload = {
            "name": tool_name,
            "arguments": arguments or {}
        }
        
        start_time = time.time()
        try:
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            end_time = time.time()
            
            # Collect response time metric
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            self.metrics.append(MetricData(
                name="response_time",
                value=response_time,
                timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                labels={"tool": tool_name, "status": "success"}
            ))
            
            return result
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            # Collect error metric
            self.metrics.append(MetricData(
                name="response_time",
                value=response_time,
                timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                labels={"tool": tool_name, "status": "error"}
            ))
            
            return {"error": str(e)}
    
    async def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics from the server."""
        return await self.call_tool("get_ds_research_performance_metrics", {
            "duration_minutes": 60
        })
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get health status from the server."""
        return await self.call_tool("get_ds_research_health_status", {})
    
    def get_collected_metrics(self) -> Dict[str, Any]:
        """Get collected metrics summary."""
        if not self.metrics:
            return {"error": "No metrics collected"}
        
        response_times = [m.value for m in self.metrics if m.name == "response_time"]
        success_count = len([m for m in self.metrics if m.labels and m.labels.get("status") == "success"])
        error_count = len([m for m in self.metrics if m.labels and m.labels.get("status") == "error"])
        
        return {
            "total_requests": len(self.metrics),
            "successful_requests": success_count,
            "failed_requests": error_count,
            "success_rate": (success_count / len(self.metrics)) * 100 if self.metrics else 0,
            "error_rate": (error_count / len(self.metrics)) * 100 if self.metrics else 0,
            "response_times": {
                "min": min(response_times) if response_times else 0,
                "max": max(response_times) if response_times else 0,
                "avg": statistics.mean(response_times) if response_times else 0,
                "p50": statistics.median(response_times) if response_times else 0,
                "p95": statistics.quantiles(response_times, n=20)[18] if len(response_times) > 20 else max(response_times) if response_times else 0,
                "p99": statistics.quantiles(response_times, n=100)[98] if len(response_times) > 100 else max(response_times) if response_times else 0,
            }
        }


class TestMetricsCollection:
    """Test metrics collection functionality."""
    
    @pytest.fixture
    async def collector(self):
        """Create metrics collector."""
        collector = MetricsCollector()
        yield collector
        await collector.close()
    
    @pytest.mark.asyncio
    async def test_basic_metrics_collection(self, collector):
        """Test basic metrics collection."""
        # Make some requests to collect metrics
        tools_to_test = [
            ("list_markets", {"filters": {"category": "Electronics"}, "pagination": {"page": 1, "page_size": 10}}),
            ("get_product_detail", {"product_id": "product_123"}),
            ("analyze_sales_volume", {"product_id": "product_123", "time_period": "30d"}),
            ("search_markets", {"query": "wireless headphones"}),
        ]
        
        for tool_name, args in tools_to_test:
            result = await collector.call_tool(tool_name, args)
            assert "markets" in result or "product_id" in result or "error" in result
        
        # Check collected metrics
        metrics = collector.get_collected_metrics()
        assert metrics["total_requests"] == len(tools_to_test)
        assert metrics["successful_requests"] >= 0
        assert metrics["failed_requests"] >= 0
        assert metrics["success_rate"] >= 0
        assert metrics["error_rate"] >= 0
        
        print(f"✅ Basic metrics collection - {metrics['total_requests']} requests, {metrics['success_rate']:.1f}% success rate")
    
    @pytest.mark.asyncio
    async def test_response_time_metrics(self, collector):
        """Test response time metrics collection."""
        # Make multiple requests to get response time statistics
        for i in range(10):
            await collector.call_tool("list_markets", {
                "filters": {"category": "Electronics"},
                "pagination": {"page": 1, "page_size": 10}
            })
        
        metrics = collector.get_collected_metrics()
        response_times = metrics["response_times"]
        
        assert response_times["min"] > 0
        assert response_times["max"] > 0
        assert response_times["avg"] > 0
        assert response_times["p50"] > 0
        assert response_times["p95"] > 0
        assert response_times["p99"] > 0
        
        # Check that percentiles are ordered correctly
        assert response_times["p50"] <= response_times["p95"]
        assert response_times["p95"] <= response_times["p99"]
        
        print(f"✅ Response time metrics - P50: {response_times['p50']:.2f}ms, P95: {response_times['p95']:.2f}ms, P99: {response_times['p99']:.2f}ms")
    
    @pytest.mark.asyncio
    async def test_error_rate_metrics(self, collector):
        """Test error rate metrics collection."""
        # Make some successful requests
        for i in range(5):
            await collector.call_tool("list_markets", {
                "filters": {"category": "Electronics"},
                "pagination": {"page": 1, "page_size": 10}
            })
        
        # Make some requests that will fail
        for i in range(3):
            await collector.call_tool("non_existent_tool", {"test": "data"})
        
        metrics = collector.get_collected_metrics()
        
        assert metrics["total_requests"] == 8
        assert metrics["successful_requests"] == 5
        assert metrics["failed_requests"] == 3
        assert metrics["success_rate"] == 62.5
        assert metrics["error_rate"] == 37.5
        
        print(f"✅ Error rate metrics - {metrics['success_rate']:.1f}% success, {metrics['error_rate']:.1f}% error")
    
    @pytest.mark.asyncio
    async def test_server_performance_metrics(self, collector):
        """Test server performance metrics endpoint."""
        result = await collector.get_performance_metrics()
        
        # Check that performance metrics are returned
        expected_metrics = [
            "response_time_p50",
            "response_time_p95", 
            "response_time_p99",
            "error_rate",
            "throughput",
            "timestamp"
        ]
        
        for metric in expected_metrics:
            assert metric in result, f"Missing metric: {metric}"
        
        # Check metric values are reasonable
        assert result["response_time_p50"] > 0
        assert result["response_time_p95"] > 0
        assert result["response_time_p99"] > 0
        assert 0 <= result["error_rate"] <= 100
        assert result["throughput"] >= 0
        
        print(f"✅ Server performance metrics - P95: {result['response_time_p95']}ms, Error rate: {result['error_rate']:.2f}%")
    
    @pytest.mark.asyncio
    async def test_health_status_metrics(self, collector):
        """Test health status metrics."""
        result = await collector.get_health_status()
        
        # Check that health status is returned
        assert "status" in result
        assert "components" in result
        assert "timestamp" in result
        
        # Check status values
        assert result["status"] in ["healthy", "unhealthy", "degraded"]
        
        # Check components
        components = result["components"]
        assert isinstance(components, dict)
        
        print(f"✅ Health status metrics - Status: {result['status']}, Components: {len(components)}")


class TestPerformanceBenchmarks:
    """Test performance benchmarks."""
    
    @pytest.fixture
    async def collector(self):
        """Create metrics collector."""
        collector = MetricsCollector()
        yield collector
        await collector.close()
    
    @pytest.mark.asyncio
    async def test_critical_tools_performance(self, collector):
        """Test performance of critical tools."""
        critical_tools = [
            ("list_markets", {"filters": {"category": "Electronics"}, "pagination": {"page": 1, "page_size": 10}}),
            ("get_product_detail", {"product_id": "product_123"}),
            ("analyze_sales_volume", {"product_id": "product_123", "time_period": "30d"}),
            ("search_markets", {"query": "wireless headphones"}),
        ]
        
        tool_performance = {}
        
        for tool_name, args in critical_tools:
            # Make multiple requests to get average performance
            response_times = []
            for i in range(5):
                start_time = time.time()
                result = await collector.call_tool(tool_name, args)
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                response_times.append(response_time)
            
            avg_response_time = statistics.mean(response_times)
            tool_performance[tool_name] = {
                "avg_response_time": avg_response_time,
                "min_response_time": min(response_times),
                "max_response_time": max(response_times)
            }
            
            # Check performance thresholds
            assert avg_response_time < 100, f"{tool_name} average response time {avg_response_time:.2f}ms exceeds 100ms threshold"
        
        print("✅ Critical tools performance benchmarks:")
        for tool, perf in tool_performance.items():
            print(f"   {tool}: {perf['avg_response_time']:.2f}ms avg")
    
    @pytest.mark.asyncio
    async def test_concurrent_performance(self, collector):
        """Test performance under concurrent load."""
        async def make_request():
            """Make a single request."""
            return await collector.call_tool("list_markets", {
                "filters": {"category": "Electronics"},
                "pagination": {"page": 1, "page_size": 10}
            })
        
        # Test with different concurrency levels
        concurrency_levels = [1, 5, 10, 20]
        
        for concurrency in concurrency_levels:
            start_time = time.time()
            
            # Make concurrent requests
            tasks = [make_request() for _ in range(concurrency)]
            results = await asyncio.gather(*tasks)
            
            end_time = time.time()
            total_time = end_time - start_time
            throughput = concurrency / total_time
            
            # All requests should complete
            assert len(results) == concurrency
            
            print(f"✅ Concurrent performance ({concurrency} users): {throughput:.2f} req/s")
    
    @pytest.mark.asyncio
    async def test_memory_usage_metrics(self, collector):
        """Test memory usage metrics."""
        # Make many requests to test memory usage
        for i in range(100):
            await collector.call_tool("list_markets", {
                "filters": {"category": "Electronics"},
                "pagination": {"page": 1, "page_size": 10}
            })
        
        # Check that server is still responsive
        health_result = await collector.get_health_status()
        assert "status" in health_result
        
        print("✅ Memory usage test - Server remained responsive after 100 requests")


class TestAlerting:
    """Test alerting functionality."""
    
    @pytest.fixture
    async def collector(self):
        """Create metrics collector."""
        collector = MetricsCollector()
        yield collector
        await collector.close()
    
    @pytest.mark.asyncio
    async def test_high_error_rate_alert(self, collector):
        """Test alerting for high error rates."""
        # Generate high error rate
        for i in range(10):
            await collector.call_tool("non_existent_tool", {"test": "data"})
        
        metrics = collector.get_collected_metrics()
        
        # Check if error rate is high enough to trigger alert
        if metrics["error_rate"] > 50:
            print("⚠️  High error rate detected - alert should be triggered")
        else:
            print("✅ Error rate within acceptable limits")
    
    @pytest.mark.asyncio
    async def test_high_response_time_alert(self, collector):
        """Test alerting for high response times."""
        # Make requests and collect response times
        response_times = []
        for i in range(10):
            start_time = time.time()
            await collector.call_tool("list_markets", {
                "filters": {"category": "Electronics"},
                "pagination": {"page": 1, "page_size": 10}
            })
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            response_times.append(response_time)
        
        avg_response_time = statistics.mean(response_times)
        p95_response_time = statistics.quantiles(response_times, n=20)[18] if len(response_times) > 20 else max(response_times)
        
        # Check if response times are high enough to trigger alert
        if avg_response_time > 200 or p95_response_time > 500:
            print("⚠️  High response time detected - alert should be triggered")
        else:
            print("✅ Response times within acceptable limits")
    
    @pytest.mark.asyncio
    async def test_health_status_alert(self, collector):
        """Test alerting for health status changes."""
        health_result = await collector.get_health_status()
        
        if health_result.get("status") == "unhealthy":
            print("⚠️  Unhealthy status detected - alert should be triggered")
        elif health_result.get("status") == "degraded":
            print("⚠️  Degraded status detected - alert should be triggered")
        else:
            print("✅ Health status is healthy")


class TestMetricsPersistence:
    """Test metrics persistence and historical data."""
    
    @pytest.fixture
    async def collector(self):
        """Create metrics collector."""
        collector = MetricsCollector()
        yield collector
        await collector.close()
    
    @pytest.mark.asyncio
    async def test_metrics_timestamp_accuracy(self, collector):
        """Test that metrics have accurate timestamps."""
        # Make a request and check timestamp
        await collector.call_tool("list_markets", {
            "filters": {"category": "Electronics"},
            "pagination": {"page": 1, "page_size": 10}
        })
        
        metrics = collector.get_collected_metrics()
        assert metrics["total_requests"] == 1
        
        # Check that timestamp is recent
        latest_metric = collector.metrics[-1]
        timestamp = latest_metric.timestamp
        
        # Parse timestamp and check it's recent (within last minute)
        import datetime
        metric_time = datetime.datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        now = datetime.datetime.now(datetime.timezone.utc)
        time_diff = (now - metric_time).total_seconds()
        
        assert time_diff < 60, f"Metric timestamp is too old: {time_diff} seconds"
        
        print("✅ Metrics timestamp accuracy verified")
    
    @pytest.mark.asyncio
    async def test_metrics_labeling(self, collector):
        """Test that metrics have proper labels."""
        # Make requests to different tools
        await collector.call_tool("list_markets", {"filters": {"category": "Electronics"}})
        await collector.call_tool("get_product_detail", {"product_id": "product_123"})
        await collector.call_tool("non_existent_tool", {"test": "data"})
        
        # Check that metrics have proper labels
        for metric in collector.metrics:
            assert metric.labels is not None
            assert "tool" in metric.labels
            assert "status" in metric.labels
            assert metric.labels["status"] in ["success", "error"]
        
        print("✅ Metrics labeling verified")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
