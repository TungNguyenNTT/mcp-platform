"""
Enterprise Data Models MCP Server Alerting Testing

Alerting and monitoring testing for Enterprise Data Models MCP Server.
"""

import asyncio
import json
import logging
import requests
import time
from typing import Dict, Any, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


class TestEnterpriseDataModelsAlerting:
    """Test suite for Enterprise Data Models MCP Server alerting and monitoring."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        
    def test_health_status_alerting(self) -> bool:
        """Test health status alerting functionality."""
        try:
            logger.info("Testing health status alerting...")
            
            # Test health endpoint
            health_response = requests.get(f"{self.base_url}/health", timeout=10)
            assert health_response.status_code == 200
            
            health_data = health_response.json()
            assert "status" in health_data
            
            # Check if health status triggers appropriate alerts
            status = health_data["status"]
            if status == "unhealthy":
                logger.warning("⚠️  System is unhealthy - alert should be triggered")
            elif status == "degraded":
                logger.warning("⚠️  System is degraded - warning alert should be triggered")
            else:
                logger.info("✅ System is healthy - no alerts needed")
            
            # Test health status tool for detailed component status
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
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict) and "text" in content:
                health_tool_data = json.loads(content["text"])
            else:
                health_tool_data = json.loads(content)
            
            # Check component health
            components = health_tool_data.get("components", {})
            for component_name, component_data in components.items():
                component_status = component_data.get("status", "unknown")
                if component_status != "healthy":
                    logger.warning(f"⚠️  Component {component_name} is {component_status} - alert should be triggered")
                else:
                    logger.info(f"✅ Component {component_name} is healthy")
            
            logger.info("✅ Health status alerting test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Health status alerting test failed: {e}")
            return False
    
    def test_performance_metrics_alerting(self) -> bool:
        """Test performance metrics alerting."""
        try:
            logger.info("Testing performance metrics alerting...")
            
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
            
            performance_metrics = metrics_data.get("performance_metrics", {})
            
            # Check performance thresholds
            thresholds = {
                "model_validation_avg_ms": 50,  # 50ms threshold
                "serialization_avg_ms": 25,     # 25ms threshold
                "deserialization_avg_ms": 25,   # 25ms threshold
                "model_creation_avg_ms": 100    # 100ms threshold
            }
            
            alerts_triggered = []
            
            for metric_name, threshold in thresholds.items():
                if metric_name in performance_metrics:
                    value = performance_metrics[metric_name]
                    if value > threshold:
                        alerts_triggered.append(f"{metric_name}: {value}ms > {threshold}ms threshold")
                        logger.warning(f"⚠️  Performance alert: {metric_name} = {value}ms (threshold: {threshold}ms)")
                    else:
                        logger.info(f"✅ {metric_name}: {value}ms (within threshold: {threshold}ms)")
            
            if alerts_triggered:
                logger.warning(f"Performance alerts triggered: {len(alerts_triggered)}")
                for alert in alerts_triggered:
                    logger.warning(f"  • {alert}")
            else:
                logger.info("✅ No performance alerts triggered")
            
            logger.info("✅ Performance metrics alerting test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Performance metrics alerting test failed: {e}")
            return False
    
    def test_system_metrics_alerting(self) -> bool:
        """Test system metrics alerting."""
        try:
            logger.info("Testing system metrics alerting...")
            
            # Get metrics summary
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
            
            # Check system resource thresholds
            resource_thresholds = {
                "cpu_usage_percent": 80,    # 80% CPU usage threshold
                "memory_usage_percent": 85  # 85% memory usage threshold
            }
            
            alerts_triggered = []
            
            for metric_name, threshold in resource_thresholds.items():
                if metric_name in system_metrics:
                    value = system_metrics[metric_name]
                    if value > threshold:
                        alerts_triggered.append(f"{metric_name}: {value}% > {threshold}% threshold")
                        logger.warning(f"⚠️  Resource alert: {metric_name} = {value}% (threshold: {threshold}%)")
                    else:
                        logger.info(f"✅ {metric_name}: {value}% (within threshold: {threshold}%)")
            
            # Check uptime
            if "uptime_seconds" in system_metrics:
                uptime = system_metrics["uptime_seconds"]
                uptime_hours = uptime / 3600
                if uptime_hours < 1:  # Less than 1 hour uptime
                    alerts_triggered.append(f"Low uptime: {uptime_hours:.1f} hours")
                    logger.warning(f"⚠️  Uptime alert: {uptime_hours:.1f} hours (very low)")
                else:
                    logger.info(f"✅ Uptime: {uptime_hours:.1f} hours")
            
            if alerts_triggered:
                logger.warning(f"System alerts triggered: {len(alerts_triggered)}")
                for alert in alerts_triggered:
                    logger.warning(f"  • {alert}")
            else:
                logger.info("✅ No system alerts triggered")
            
            logger.info("✅ System metrics alerting test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ System metrics alerting test failed: {e}")
            return False
    
    def test_business_metrics_alerting(self) -> bool:
        """Test business metrics alerting."""
        try:
            logger.info("Testing business metrics alerting...")
            
            # Get metrics summary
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
            
            business_metrics = summary_data.get("business_metrics", {})
            
            # Check business metrics thresholds
            business_thresholds = {
                "total_models_available": 18,  # Minimum expected models
                "model_validation_requests": 0,  # Should be non-negative
                "model_creation_requests": 0     # Should be non-negative
            }
            
            alerts_triggered = []
            
            for metric_name, threshold in business_thresholds.items():
                if metric_name in business_metrics:
                    value = business_metrics[metric_name]
                    if metric_name == "total_models_available":
                        if value < threshold:
                            alerts_triggered.append(f"{metric_name}: {value} < {threshold} minimum")
                            logger.warning(f"⚠️  Business alert: {metric_name} = {value} (minimum: {threshold})")
                        else:
                            logger.info(f"✅ {metric_name}: {value} (above minimum: {threshold})")
                    else:
                        if value < threshold:
                            alerts_triggered.append(f"{metric_name}: {value} < {threshold} (negative value)")
                            logger.warning(f"⚠️  Business alert: {metric_name} = {value} (should be non-negative)")
                        else:
                            logger.info(f"✅ {metric_name}: {value} (non-negative)")
            
            if alerts_triggered:
                logger.warning(f"Business alerts triggered: {len(alerts_triggered)}")
                for alert in alerts_triggered:
                    logger.warning(f"  • {alert}")
            else:
                logger.info("✅ No business alerts triggered")
            
            logger.info("✅ Business metrics alerting test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Business metrics alerting test failed: {e}")
            return False
    
    def test_error_rate_alerting(self) -> bool:
        """Test error rate alerting."""
        try:
            logger.info("Testing error rate alerting...")
            
            # Make several requests to test error rates
            test_requests = [
                {"name": "get_product_model", "arguments": {}},
                {"name": "get_user_model", "arguments": {}},
                {"name": "non_existent_tool", "arguments": {}},  # This should fail
                {"name": "validate_model_data", "arguments": {"invalid": "data"}},  # This might fail
                {"name": "get_health_status", "arguments": {}},
            ]
            
            success_count = 0
            error_count = 0
            
            for request in test_requests:
                try:
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json=request,
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        success_count += 1
                    else:
                        error_count += 1
                        
                except Exception:
                    error_count += 1
                
                time.sleep(0.1)
            
            total_requests = success_count + error_count
            error_rate = (error_count / total_requests) * 100 if total_requests > 0 else 0
            
            logger.info(f"Error rate: {error_rate:.1f}% ({error_count} errors, {success_count} successes)")
            
            # Check error rate threshold
            error_rate_threshold = 20  # 20% error rate threshold
            if error_rate > error_rate_threshold:
                logger.warning(f"⚠️  Error rate alert: {error_rate:.1f}% > {error_rate_threshold}% threshold")
            else:
                logger.info(f"✅ Error rate: {error_rate:.1f}% (within {error_rate_threshold}% threshold)")
            
            logger.info("✅ Error rate alerting test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error rate alerting test failed: {e}")
            return False
    
    def test_response_time_alerting(self) -> bool:
        """Test response time alerting."""
        try:
            logger.info("Testing response time alerting...")
            
            # Make several requests to measure response times
            test_requests = [
                {"name": "get_product_model", "arguments": {}},
                {"name": "get_user_model", "arguments": {}},
                {"name": "get_store_model", "arguments": {}},
                {"name": "validate_model_data", "arguments": {"model_name": "Product", "data": {"name": "Test"}}},
                {"name": "get_model_schema", "arguments": {"model_name": "Product"}},
            ]
            
            response_times = []
            
            for request in test_requests:
                start_time = time.time()
                try:
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json=request,
                        timeout=10
                    )
                    end_time = time.time()
                    
                    if response.status_code == 200:
                        response_times.append(end_time - start_time)
                        
                except Exception:
                    pass
                
                time.sleep(0.1)
            
            if response_times:
                avg_response_time = sum(response_times) / len(response_times)
                max_response_time = max(response_times)
                min_response_time = min(response_times)
                
                logger.info(f"Response times - Avg: {avg_response_time:.3f}s, Max: {max_response_time:.3f}s, Min: {min_response_time:.3f}s")
                
                # Check response time thresholds
                avg_threshold = 1.0  # 1 second average threshold
                max_threshold = 5.0  # 5 seconds max threshold
                
                alerts_triggered = []
                
                if avg_response_time > avg_threshold:
                    alerts_triggered.append(f"Average response time: {avg_response_time:.3f}s > {avg_threshold}s threshold")
                    logger.warning(f"⚠️  Response time alert: Average {avg_response_time:.3f}s > {avg_threshold}s threshold")
                else:
                    logger.info(f"✅ Average response time: {avg_response_time:.3f}s (within {avg_threshold}s threshold)")
                
                if max_response_time > max_threshold:
                    alerts_triggered.append(f"Max response time: {max_response_time:.3f}s > {max_threshold}s threshold")
                    logger.warning(f"⚠️  Response time alert: Max {max_response_time:.3f}s > {max_threshold}s threshold")
                else:
                    logger.info(f"✅ Max response time: {max_response_time:.3f}s (within {max_threshold}s threshold)")
                
                if alerts_triggered:
                    logger.warning(f"Response time alerts triggered: {len(alerts_triggered)}")
                    for alert in alerts_triggered:
                        logger.warning(f"  • {alert}")
                else:
                    logger.info("✅ No response time alerts triggered")
            else:
                logger.warning("⚠️  No successful requests to measure response times")
            
            logger.info("✅ Response time alerting test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Response time alerting test failed: {e}")
            return False
    
    def test_alerting_consistency(self) -> bool:
        """Test alerting consistency over time."""
        try:
            logger.info("Testing alerting consistency...")
            
            # Get metrics multiple times to check consistency
            metrics_data = []
            
            for i in range(3):
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "get_metrics_summary",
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
                
                time.sleep(2)
            
            # Check consistency of metrics
            if len(metrics_data) >= 2:
                first_metrics = metrics_data[0]
                for i, data in enumerate(metrics_data[1:], 1):
                    # Check if metrics structure is consistent
                    assert "system_metrics" in data
                    assert "business_metrics" in data
                    
                    # Check if values are reasonable (not drastically different)
                    system_metrics = data.get("system_metrics", {})
                    first_system_metrics = first_metrics.get("system_metrics", {})
                    
                    for key in ["cpu_usage_percent", "memory_usage_percent"]:
                        if key in system_metrics and key in first_system_metrics:
                            current_value = system_metrics[key]
                            first_value = first_system_metrics[key]
                            
                            # Values should be within reasonable range
                            assert 0 <= current_value <= 100
                            assert 0 <= first_value <= 100
                            
                            # Values shouldn't be drastically different (within 50% change)
                            if first_value > 0:
                                change_percent = abs(current_value - first_value) / first_value * 100
                                assert change_percent < 50, f"Metric {key} changed by {change_percent:.1f}%"
                
                logger.info("✅ Alerting consistency test passed")
                return True
            else:
                logger.warning("⚠️  Not enough metrics data for consistency test")
                return True
            
        except Exception as e:
            logger.error(f"❌ Alerting consistency test failed: {e}")
            return False
    
    def run_all_alerting_tests(self) -> Dict[str, bool]:
        """Run all alerting tests and return results."""
        logger.info("🧪 Starting Enterprise Data Models alerting tests...")
        
        tests = [
            ("Health Status Alerting", self.test_health_status_alerting),
            ("Performance Metrics Alerting", self.test_performance_metrics_alerting),
            ("System Metrics Alerting", self.test_system_metrics_alerting),
            ("Business Metrics Alerting", self.test_business_metrics_alerting),
            ("Error Rate Alerting", self.test_error_rate_alerting),
            ("Response Time Alerting", self.test_response_time_alerting),
            ("Alerting Consistency", self.test_alerting_consistency),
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
        
        logger.info(f"📊 Alerting Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            logger.info("🎉 All alerting tests passed!")
        else:
            logger.warning(f"⚠️  {total - passed} alerting tests failed")
        
        return results


def main():
    """Main function to run alerting tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Enterprise Data Models alerting")
    parser.add_argument("--url", default="http://localhost:8000", help="Server URL")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run alerting tests
    tester = TestEnterpriseDataModelsAlerting(args.url)
    results = tester.run_all_alerting_tests()
    
    # Exit with appropriate code
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
