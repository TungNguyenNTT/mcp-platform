"""
Enterprise Data Models MCP Server Metrics Testing

Monitoring and observability testing for Enterprise Data Models MCP Server.
"""

import asyncio
import json
import logging
import requests
import time
from typing import Dict, Any, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


class TestEnterpriseDataModelsMetrics:
    """Test suite for Enterprise Data Models MCP Server metrics and monitoring."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        
    def test_metrics_collection(self) -> bool:
        """Test metrics collection functionality."""
        try:
            logger.info("Testing metrics collection...")
            
            # Test get_model_performance_metrics tool
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_model_performance_metrics",
                    "arguments": {}
                },
                timeout=10
            )
            
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            # Parse the response content
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict) and "text" in content:
                metrics_data = json.loads(content["text"])
            else:
                metrics_data = json.loads(content)
            
            # Check for performance metrics
            assert "performance_metrics" in metrics_data
            
            performance_metrics = metrics_data["performance_metrics"]
            expected_metrics = [
                "model_validation_avg_ms",
                "serialization_avg_ms",
                "deserialization_avg_ms",
                "model_creation_avg_ms"
            ]
            
            for metric in expected_metrics:
                assert metric in performance_metrics
                assert isinstance(performance_metrics[metric], (int, float))
                assert performance_metrics[metric] >= 0
            
            logger.info("✅ Metrics collection test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Metrics collection test failed: {e}")
            return False
    
    def test_metrics_summary(self) -> bool:
        """Test comprehensive metrics summary."""
        try:
            logger.info("Testing metrics summary...")
            
            # Test get_metrics_summary tool
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_metrics_summary",
                    "arguments": {}
                },
                timeout=10
            )
            
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            # Parse the response content
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict) and "text" in content:
                summary_data = json.loads(content["text"])
            else:
                summary_data = json.loads(content)
            
            # Check for system metrics
            assert "system_metrics" in summary_data
            system_metrics = summary_data["system_metrics"]
            
            expected_system_metrics = [
                "cpu_usage_percent",
                "memory_usage_percent",
                "uptime_seconds"
            ]
            
            for metric in expected_system_metrics:
                assert metric in system_metrics
                assert isinstance(system_metrics[metric], (int, float))
                assert system_metrics[metric] >= 0
            
            # Check for business metrics
            assert "business_metrics" in summary_data
            business_metrics = summary_data["business_metrics"]
            
            expected_business_metrics = [
                "total_models_available",
                "model_validation_requests",
                "model_creation_requests"
            ]
            
            for metric in expected_business_metrics:
                assert metric in business_metrics
                assert isinstance(business_metrics[metric], (int, float))
                assert business_metrics[metric] >= 0
            
            logger.info("✅ Metrics summary test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Metrics summary test failed: {e}")
            return False
    
    def test_health_status_monitoring(self) -> bool:
        """Test health status monitoring."""
        try:
            logger.info("Testing health status monitoring...")
            
            # Test health endpoint
            health_response = requests.get(f"{self.base_url}/health", timeout=10)
            assert health_response.status_code == 200
            
            health_data = health_response.json()
            assert "status" in health_data
            assert health_data["status"] in ["healthy", "degraded", "unhealthy"]
            assert "timestamp" in health_data
            
            # Test health status tool
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_health_status",
                    "arguments": {}
                },
                timeout=10
            )
            
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            # Parse the response content
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict) and "text" in content:
                health_tool_data = json.loads(content["text"])
            else:
                health_tool_data = json.loads(content)
            
            # Check health tool data
            assert "overall_status" in health_tool_data
            assert "status_code" in health_tool_data
            assert "components" in health_tool_data
            
            assert health_tool_data["status_code"] == 200
            assert health_tool_data["overall_status"] == "healthy"
            
            components = health_tool_data["components"]
            expected_components = [
                "mcp_server",
                "model_validation",
                "serialization"
            ]
            
            for component in expected_components:
                assert component in components
                assert "status" in components[component]
                assert components[component]["status"] == "healthy"
            
            logger.info("✅ Health status monitoring test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Health status monitoring test failed: {e}")
            return False
    
    def test_performance_metrics_accuracy(self) -> bool:
        """Test accuracy of performance metrics."""
        try:
            logger.info("Testing performance metrics accuracy...")
            
            # Make several requests to generate metrics
            test_requests = [
                {"name": "get_product_model", "arguments": {}},
                {"name": "get_user_model", "arguments": {}},
                {"name": "validate_model_data", "arguments": {"model_name": "Product", "data": {"name": "Test"}}},
                {"name": "serialize_model_to_database", "arguments": {"model_name": "Product", "data": {"name": "Test"}, "database_type": "postgresql"}},
            ]
            
            request_times = []
            
            for request in test_requests:
                start_time = time.time()
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json=request,
                    timeout=10
                )
                end_time = time.time()
                
                if response.status_code == 200:
                    request_times.append(end_time - start_time)
                
                time.sleep(0.1)
            
            # Get performance metrics
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_model_performance_metrics",
                    "arguments": {}
                },
                timeout=10
            )
            
            assert response.status_code == 200
            
            result = response.json()
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict) and "text" in content:
                metrics_data = json.loads(content["text"])
            else:
                metrics_data = json.loads(content)
            
            performance_metrics = metrics_data["performance_metrics"]
            
            # Check if metrics are reasonable
            for metric_name, metric_value in performance_metrics.items():
                assert isinstance(metric_value, (int, float))
                assert metric_value >= 0
                assert metric_value < 10000  # Should be less than 10 seconds
            
            # Compare with actual request times
            if request_times:
                avg_actual_time = sum(request_times) / len(request_times)
                avg_metric_time = performance_metrics.get("model_validation_avg_ms", 0) / 1000
                
                # Metrics should be within reasonable range of actual times
                assert abs(avg_actual_time - avg_metric_time) < 1.0  # Within 1 second
            
            logger.info("✅ Performance metrics accuracy test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Performance metrics accuracy test failed: {e}")
            return False
    
    def test_metrics_under_load(self) -> bool:
        """Test metrics collection under load."""
        try:
            logger.info("Testing metrics under load...")
            
            import concurrent.futures
            import threading
            
            def make_request():
                try:
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": "get_product_model",
                            "arguments": {}
                        },
                        timeout=10
                    )
                    return response.status_code == 200
                except Exception:
                    return False
            
            # Make concurrent requests
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                futures = [executor.submit(make_request) for _ in range(20)]
                results = [future.result() for future in futures]
            
            success_count = sum(results)
            logger.info(f"Load test: {success_count}/20 requests successful")
            
            # Get metrics after load
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_metrics_summary",
                    "arguments": {}
                },
                timeout=10
            )
            
            assert response.status_code == 200
            
            result = response.json()
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict) and "text" in content:
                summary_data = json.loads(content["text"])
            else:
                summary_data = json.loads(content)
            
            # Check if metrics reflect the load
            business_metrics = summary_data.get("business_metrics", {})
            assert "model_validation_requests" in business_metrics
            assert business_metrics["model_validation_requests"] >= 0
            
            logger.info("✅ Metrics under load test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Metrics under load test failed: {e}")
            return False
    
    def test_metrics_consistency(self) -> bool:
        """Test consistency of metrics over time."""
        try:
            logger.info("Testing metrics consistency...")
            
            # Get metrics multiple times
            metrics_data = []
            
            for i in range(5):
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "get_model_performance_metrics",
                        "arguments": {}
                    },
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    content = result["content"]
                    if isinstance(content, list) and content:
                        content = content[0]
                    
                    if isinstance(content, dict) and "text" in content:
                        data = json.loads(content["text"])
                    else:
                        data = json.loads(content)
                    
                    metrics_data.append(data)
                
                time.sleep(1)
            
            # Check consistency
            assert len(metrics_data) >= 3  # At least 3 successful requests
            
            # All metrics should have the same structure
            first_metrics = metrics_data[0]["performance_metrics"]
            for data in metrics_data[1:]:
                current_metrics = data["performance_metrics"]
                assert set(first_metrics.keys()) == set(current_metrics.keys())
                
                # Values should be reasonable
                for key, value in current_metrics.items():
                    assert isinstance(value, (int, float))
                    assert value >= 0
            
            logger.info("✅ Metrics consistency test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Metrics consistency test failed: {e}")
            return False
    
    def test_alerting_thresholds(self) -> bool:
        """Test alerting thresholds and monitoring."""
        try:
            logger.info("Testing alerting thresholds...")
            
            # Test various metrics to ensure they're within acceptable ranges
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_metrics_summary",
                    "arguments": {}
                },
                timeout=10
            )
            
            assert response.status_code == 200
            
            result = response.json()
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict) and "text" in content:
                summary_data = json.loads(content["text"])
            else:
                summary_data = json.loads(content)
            
            system_metrics = summary_data.get("system_metrics", {})
            business_metrics = summary_data.get("business_metrics", {})
            
            # Check system metrics thresholds
            if "cpu_usage_percent" in system_metrics:
                cpu_usage = system_metrics["cpu_usage_percent"]
                assert 0 <= cpu_usage <= 100, f"CPU usage {cpu_usage}% is out of range"
            
            if "memory_usage_percent" in system_metrics:
                memory_usage = system_metrics["memory_usage_percent"]
                assert 0 <= memory_usage <= 100, f"Memory usage {memory_usage}% is out of range"
            
            if "uptime_seconds" in system_metrics:
                uptime = system_metrics["uptime_seconds"]
                assert uptime >= 0, f"Uptime {uptime} seconds is negative"
            
            # Check business metrics thresholds
            if "total_models_available" in business_metrics:
                total_models = business_metrics["total_models_available"]
                assert total_models >= 18, f"Total models {total_models} is below expected minimum"
            
            if "model_validation_requests" in business_metrics:
                validation_requests = business_metrics["model_validation_requests"]
                assert validation_requests >= 0, f"Validation requests {validation_requests} is negative"
            
            logger.info("✅ Alerting thresholds test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Alerting thresholds test failed: {e}")
            return False
    
    def run_all_metrics_tests(self) -> Dict[str, bool]:
        """Run all metrics tests and return results."""
        logger.info("🧪 Starting Enterprise Data Models metrics tests...")
        
        tests = [
            ("Metrics Collection", self.test_metrics_collection),
            ("Metrics Summary", self.test_metrics_summary),
            ("Health Status Monitoring", self.test_health_status_monitoring),
            ("Performance Metrics Accuracy", self.test_performance_metrics_accuracy),
            ("Metrics Under Load", self.test_metrics_under_load),
            ("Metrics Consistency", self.test_metrics_consistency),
            ("Alerting Thresholds", self.test_alerting_thresholds),
        ]
        
        results = {}
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            try:
                result = test_func()
                results[test_name] = result
                if result:
                    passed += 1
            except Exception as e:
                logger.error(f"❌ {test_name} failed with exception: {e}")
                results[test_name] = False
        
        logger.info(f"📊 Metrics Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            logger.info("🎉 All metrics tests passed!")
        else:
            logger.warning(f"⚠️  {total - passed} metrics tests failed")
        
        return results


def main():
    """Main function to run metrics tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Enterprise Data Models metrics")
    parser.add_argument("--url", default="http://localhost:8000", help="Server URL")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run metrics tests
    tester = TestEnterpriseDataModelsMetrics(args.url)
    results = tester.run_all_metrics_tests()
    
    # Exit with appropriate code
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
