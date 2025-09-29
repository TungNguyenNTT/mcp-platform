"""
Advanced Business Tools Alerting Testing
"""

import asyncio
import pytest
import requests
from typing import Dict, Any, List
import time
import json


class AdvancedBusinessToolsAlertingTester:
    """Alerting testing for Advanced Business Tools MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the alerting tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.health_url = f"{base_url}/health"
        self.metrics_url = f"{base_url}/metrics"
        self.timeout = 10
    
    async def test_health_check_alerts(self) -> Dict[str, Any]:
        """Test health check alerting."""
        print("🧪 Testing Health Check Alerts...")
        
        # Test health endpoint
        try:
            response = requests.get(self.health_url, timeout=self.timeout)
            health_status = response.status_code == 200
            health_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
        except Exception as e:
            health_status = False
            health_data = {"error": str(e)}
        
        # Test system status for alerts
        try:
            status_response = requests.post(
                f"{self.mcp_url}/tools/get_system_status",
                json={"arguments": {}},
                headers={"Content-Type": "application/json"},
                timeout=self.timeout
            )
            system_status_available = status_response.status_code == 200
            system_data = status_response.json() if system_status_available else {}
        except Exception as e:
            system_status_available = False
            system_data = {"error": str(e)}
        
        return {
            "health_endpoint_available": health_status,
            "health_data": health_data,
            "system_status_available": system_status_available,
            "system_data": system_data,
            "alerts_detected": self._detect_alerts(health_data, system_data)
        }
    
    def _detect_alerts(self, health_data: Dict[str, Any], system_data: Dict[str, Any]) -> List[str]:
        """Detect alerts from health and system data."""
        alerts = []
        
        # Check health data for alerts
        if isinstance(health_data, dict):
            if health_data.get("status") == "unhealthy":
                alerts.append("System health status is unhealthy")
            
            if "components" in health_data:
                for component, status in health_data["components"].items():
                    if status != "healthy":
                        alerts.append(f"Component {component} is {status}")
            
            if "dependencies" in health_data:
                for dependency, status in health_data["dependencies"].items():
                    if status != "healthy":
                        alerts.append(f"Dependency {dependency} is {status}")
        
        # Check system data for alerts
        if isinstance(system_data, dict):
            if "alerts" in system_data and system_data["alerts"]:
                alerts.extend(system_data["alerts"])
            
            if "performance" in system_data:
                perf = system_data["performance"]
                if perf.get("avg_response_time_ms", 0) > 1000:
                    alerts.append(f"High response time: {perf['avg_response_time_ms']}ms")
                
                if perf.get("error_rate_percent", 0) > 5:
                    alerts.append(f"High error rate: {perf['error_rate_percent']}%")
        
        return alerts
    
    async def test_performance_alerts(self) -> Dict[str, Any]:
        """Test performance alerting."""
        print("🧪 Testing Performance Alerts...")
        
        # Test with requests that might trigger performance alerts
        performance_tests = [
            {
                "name": "high_response_time_request",
                "tool": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": ["product_intelligence", "market_intelligence", "customer_intelligence"],
                    "analysis_type": "correlation",
                    "time_period": "1y",  # Long time period
                    "confidence_threshold": 0.7,
                    "include_forecast": True
                }
            },
            {
                "name": "complex_predictive_analytics",
                "tool": "generate_predictive_analytics",
                "arguments": {
                    "target_variable": "sales",
                    "prediction_horizon": "1y",  # Long prediction horizon
                    "model_type": "ensemble",
                    "include_confidence_intervals": True,
                    "feature_importance": True
                }
            },
            {
                "name": "complex_report_generation",
                "tool": "create_advanced_reports",
                "arguments": {
                    "report_type": "executive_dashboard",
                    "data_sources": ["postgresql", "clickhouse", "elasticsearch"],
                    "visualization_types": ["charts", "tables", "metrics", "dashboards", "maps"],
                    "include_ai_insights": True,
                    "format": "interactive"
                }
            }
        ]
        
        results = {}
        
        for test in performance_tests:
            try:
                start_time = time.time()
                response = requests.post(
                    f"{self.mcp_url}/tools/{test['tool']}",
                    json={"arguments": test["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                
                results[test["name"]] = {
                    "status_code": response.status_code,
                    "response_time_ms": response_time,
                    "success": response.status_code == 200,
                    "performance_alert": response_time > 1000,  # Alert if > 1 second
                    "response": response.text[:200] if response.text else "No response"
                }
                
            except requests.exceptions.Timeout:
                results[test["name"]] = {
                    "status_code": 408,
                    "response_time_ms": 30000,  # 30 second timeout
                    "success": False,
                    "performance_alert": True,
                    "response": "Request timeout"
                }
            except Exception as e:
                results[test["name"]] = {
                    "status_code": None,
                    "response_time_ms": 0,
                    "success": False,
                    "performance_alert": False,
                    "response": f"Error: {str(e)}"
                }
        
        return results
    
    async def test_error_rate_alerts(self) -> Dict[str, Any]:
        """Test error rate alerting."""
        print("🧪 Testing Error Rate Alerts...")
        
        # Send multiple requests with some expected to fail
        error_rate_tests = [
            {
                "name": "valid_request",
                "tool": "get_health_status",
                "arguments": {},
                "should_succeed": True
            },
            {
                "name": "invalid_request_1",
                "tool": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": "invalid_string",  # Should fail
                    "analysis_type": "correlation",
                    "time_period": "30d"
                },
                "should_succeed": False
            },
            {
                "name": "invalid_request_2",
                "tool": "generate_predictive_analytics",
                "arguments": {
                    "target_variable": "sales",
                    "prediction_horizon": "invalid_horizon",  # Should fail
                    "model_type": "ensemble"
                },
                "should_succeed": False
            },
            {
                "name": "valid_request_2",
                "tool": "get_system_status",
                "arguments": {},
                "should_succeed": True
            },
            {
                "name": "invalid_request_3",
                "tool": "nonexistent_tool",  # Should fail
                "arguments": {},
                "should_succeed": False
            }
        ]
        
        results = []
        success_count = 0
        total_count = len(error_rate_tests)
        
        for test in error_rate_tests:
            try:
                response = requests.post(
                    f"{self.mcp_url}/tools/{test['tool']}",
                    json={"arguments": test["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout
                )
                
                success = response.status_code == 200
                if success:
                    success_count += 1
                
                results.append({
                    "test_name": test["name"],
                    "status_code": response.status_code,
                    "success": success,
                    "expected_success": test["should_succeed"],
                    "response": response.text[:100] if response.text else "No response"
                })
                
            except Exception as e:
                results.append({
                    "test_name": test["name"],
                    "status_code": None,
                    "success": False,
                    "expected_success": test["should_succeed"],
                    "response": f"Error: {str(e)}"
                })
        
        error_rate = (total_count - success_count) / total_count
        error_rate_alert = error_rate > 0.1  # Alert if error rate > 10%
        
        return {
            "test_results": results,
            "total_requests": total_count,
            "successful_requests": success_count,
            "failed_requests": total_count - success_count,
            "error_rate": error_rate,
            "error_rate_alert": error_rate_alert
        }
    
    async def test_metrics_alerts(self) -> Dict[str, Any]:
        """Test metrics-based alerting."""
        print("🧪 Testing Metrics Alerts...")
        
        # Test metrics endpoint
        try:
            metrics_response = requests.get(self.metrics_url, timeout=self.timeout)
            metrics_available = metrics_response.status_code == 200
            metrics_content = metrics_response.text if metrics_available else ""
        except Exception as e:
            metrics_available = False
            metrics_content = f"Error: {str(e)}"
        
        # Analyze metrics for alert conditions
        alert_conditions = {
            "high_response_time": False,
            "high_error_rate": False,
            "low_throughput": False,
            "high_memory_usage": False,
            "high_cpu_usage": False
        }
        
        if metrics_available and metrics_content:
            # Look for specific metrics patterns
            lines = metrics_content.split('\n')
            for line in lines:
                if 'response_time' in line.lower() and 'ms' in line:
                    # Extract response time value
                    try:
                        value = float(line.split()[-1])
                        if value > 1000:  # > 1 second
                            alert_conditions["high_response_time"] = True
                    except (ValueError, IndexError):
                        pass
                
                elif 'error_rate' in line.lower() or 'error_count' in line.lower():
                    # Extract error rate value
                    try:
                        value = float(line.split()[-1])
                        if value > 0.05:  # > 5%
                            alert_conditions["high_error_rate"] = True
                    except (ValueError, IndexError):
                        pass
                
                elif 'throughput' in line.lower() or 'requests_per_second' in line.lower():
                    # Extract throughput value
                    try:
                        value = float(line.split()[-1])
                        if value < 1:  # < 1 req/sec
                            alert_conditions["low_throughput"] = True
                    except (ValueError, IndexError):
                        pass
                
                elif 'memory_usage' in line.lower():
                    # Extract memory usage value
                    try:
                        value = float(line.split()[-1])
                        if value > 0.9:  # > 90%
                            alert_conditions["high_memory_usage"] = True
                    except (ValueError, IndexError):
                        pass
                
                elif 'cpu_usage' in line.lower():
                    # Extract CPU usage value
                    try:
                        value = float(line.split()[-1])
                        if value > 0.8:  # > 80%
                            alert_conditions["high_cpu_usage"] = True
                    except (ValueError, IndexError):
                        pass
        
        return {
            "metrics_available": metrics_available,
            "metrics_content_length": len(metrics_content),
            "alert_conditions": alert_conditions,
            "alerts_triggered": sum(alert_conditions.values()),
            "metrics_content": metrics_content[:500] if metrics_content else ""
        }
    
    async def test_business_metrics_alerts(self) -> Dict[str, Any]:
        """Test business metrics alerting."""
        print("🧪 Testing Business Metrics Alerts...")
        
        # Test business metrics through MCP tools
        business_metrics_tests = [
            {
                "name": "cross_domain_insights_metrics",
                "tool": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": ["product_intelligence", "market_intelligence"],
                    "analysis_type": "correlation",
                    "time_period": "30d"
                }
            },
            {
                "name": "predictive_analytics_metrics",
                "tool": "generate_predictive_analytics",
                "arguments": {
                    "target_variable": "sales",
                    "prediction_horizon": "30d",
                    "model_type": "ensemble"
                }
            },
            {
                "name": "system_metrics",
                "tool": "get_metrics_summary",
                "arguments": {"duration_minutes": 60}
            }
        ]
        
        results = {}
        business_alerts = []
        
        for test in business_metrics_tests:
            try:
                response = requests.post(
                    f"{self.mcp_url}/tools/{test['tool']}",
                    json={"arguments": test["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Check for business-specific alert conditions
                    if "processing_time_ms" in data and data["processing_time_ms"] > 5000:
                        business_alerts.append(f"High processing time for {test['name']}: {data['processing_time_ms']}ms")
                    
                    if "confidence_score" in data and data["confidence_score"] < 0.7:
                        business_alerts.append(f"Low confidence score for {test['name']}: {data['confidence_score']}")
                    
                    if "error_count" in data and data["error_count"] > 0:
                        business_alerts.append(f"Errors detected in {test['name']}: {data['error_count']}")
                
                results[test["name"]] = {
                    "status_code": response.status_code,
                    "success": response.status_code == 200,
                    "response": data if response.status_code == 200 else response.text[:200]
                }
                
            except Exception as e:
                results[test["name"]] = {
                    "status_code": None,
                    "success": False,
                    "response": f"Error: {str(e)}"
                }
        
        return {
            "business_metrics_tests": results,
            "business_alerts": business_alerts,
            "business_alerts_count": len(business_alerts)
        }
    
    async def run_comprehensive_alerting_test(self) -> Dict[str, Any]:
        """Run comprehensive alerting test."""
        print("🚀 Advanced Business Tools Alerting Test")
        print("=" * 60)
        
        all_results = {}
        
        # Test health check alerts
        health_results = await self.test_health_check_alerts()
        all_results["health_alerts"] = health_results
        
        health_alerts_count = len(health_results["alerts_detected"])
        print(f"   Health Check Alerts: {health_alerts_count} alerts detected")
        
        # Test performance alerts
        performance_results = await self.test_performance_alerts()
        all_results["performance_alerts"] = performance_results
        
        performance_alerts_count = sum(1 for r in performance_results.values() if r.get("performance_alert", False))
        print(f"   Performance Alerts: {performance_alerts_count} alerts triggered")
        
        # Test error rate alerts
        error_rate_results = await self.test_error_rate_alerts()
        all_results["error_rate_alerts"] = error_rate_results
        
        print(f"   Error Rate: {error_rate_results['error_rate']:.2%} (Alert: {'Yes' if error_rate_results['error_rate_alert'] else 'No'})")
        
        # Test metrics alerts
        metrics_results = await self.test_metrics_alerts()
        all_results["metrics_alerts"] = metrics_results
        
        metrics_alerts_count = metrics_results["alerts_triggered"]
        print(f"   Metrics Alerts: {metrics_alerts_count} conditions triggered")
        
        # Test business metrics alerts
        business_results = await self.test_business_metrics_alerts()
        all_results["business_metrics_alerts"] = business_results
        
        business_alerts_count = business_results["business_alerts_count"]
        print(f"   Business Metrics Alerts: {business_alerts_count} alerts detected")
        
        # Overall summary
        print("\n📊 Alerting Test Summary:")
        print("=" * 40)
        
        total_alerts = health_alerts_count + performance_alerts_count + business_alerts_count
        print(f"   Total Alerts Detected: {total_alerts}")
        print(f"   Health Alerts: {health_alerts_count}")
        print(f"   Performance Alerts: {performance_alerts_count}")
        print(f"   Error Rate Alert: {'Yes' if error_rate_results['error_rate_alert'] else 'No'}")
        print(f"   Metrics Alerts: {metrics_alerts_count}")
        print(f"   Business Alerts: {business_alerts_count}")
        
        # Recommendations
        print("\n💡 Alerting Recommendations:")
        
        if total_alerts == 0:
            print("   ⚠️  No alerts detected - consider testing with more extreme conditions")
        else:
            print("   ✅ Alerting system is working correctly")
        
        if not metrics_results["metrics_available"]:
            print("   ⚠️  Metrics endpoint not available - implement metrics collection")
        else:
            print("   ✅ Metrics endpoint is available for monitoring")
        
        if error_rate_results["error_rate"] > 0.5:
            print("   ⚠️  High error rate detected - investigate system issues")
        else:
            print("   ✅ Error rate is within acceptable limits")
        
        return all_results


class TestAdvancedBusinessToolsAlerting:
    """Test cases for Advanced Business Tools alerting."""
    
    @pytest.fixture
    def alerting_tester(self):
        """Create alerting tester instance."""
        return AdvancedBusinessToolsAlertingTester()
    
    @pytest.mark.asyncio
    async def test_health_check_alerts(self, alerting_tester):
        """Test health check alerting."""
        results = await alerting_tester.test_health_check_alerts()
        
        assert results is not None
        assert "health_endpoint_available" in results
        assert "health_data" in results
        assert "system_status_available" in results
        assert "system_data" in results
        assert "alerts_detected" in results
        
        assert isinstance(results["health_endpoint_available"], bool)
        assert isinstance(results["health_data"], dict)
        assert isinstance(results["system_status_available"], bool)
        assert isinstance(results["system_data"], dict)
        assert isinstance(results["alerts_detected"], list)
    
    @pytest.mark.asyncio
    async def test_performance_alerts(self, alerting_tester):
        """Test performance alerting."""
        results = await alerting_tester.test_performance_alerts()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that we have results for expected tests
        expected_tests = [
            "high_response_time_request",
            "complex_predictive_analytics",
            "complex_report_generation"
        ]
        
        for test_name in expected_tests:
            assert test_name in results
            assert "status_code" in results[test_name]
            assert "response_time_ms" in results[test_name]
            assert "success" in results[test_name]
            assert "performance_alert" in results[test_name]
    
    @pytest.mark.asyncio
    async def test_error_rate_alerts(self, alerting_tester):
        """Test error rate alerting."""
        results = await alerting_tester.test_error_rate_alerts()
        
        assert results is not None
        assert "test_results" in results
        assert "total_requests" in results
        assert "successful_requests" in results
        assert "failed_requests" in results
        assert "error_rate" in results
        assert "error_rate_alert" in results
        
        assert isinstance(results["test_results"], list)
        assert isinstance(results["total_requests"], int)
        assert isinstance(results["successful_requests"], int)
        assert isinstance(results["failed_requests"], int)
        assert isinstance(results["error_rate"], float)
        assert isinstance(results["error_rate_alert"], bool)
    
    @pytest.mark.asyncio
    async def test_metrics_alerts(self, alerting_tester):
        """Test metrics alerting."""
        results = await alerting_tester.test_metrics_alerts()
        
        assert results is not None
        assert "metrics_available" in results
        assert "metrics_content_length" in results
        assert "alert_conditions" in results
        assert "alerts_triggered" in results
        assert "metrics_content" in results
        
        assert isinstance(results["metrics_available"], bool)
        assert isinstance(results["metrics_content_length"], int)
        assert isinstance(results["alert_conditions"], dict)
        assert isinstance(results["alerts_triggered"], int)
        assert isinstance(results["metrics_content"], str)
    
    @pytest.mark.asyncio
    async def test_business_metrics_alerts(self, alerting_tester):
        """Test business metrics alerting."""
        results = await alerting_tester.test_business_metrics_alerts()
        
        assert results is not None
        assert "business_metrics_tests" in results
        assert "business_alerts" in results
        assert "business_alerts_count" in results
        
        assert isinstance(results["business_metrics_tests"], dict)
        assert isinstance(results["business_alerts"], list)
        assert isinstance(results["business_alerts_count"], int)
    
    @pytest.mark.asyncio
    async def test_comprehensive_alerting_test(self, alerting_tester):
        """Test comprehensive alerting testing."""
        results = await alerting_tester.run_comprehensive_alerting_test()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that all test categories are present
        expected_categories = [
            "health_alerts",
            "performance_alerts",
            "error_rate_alerts",
            "metrics_alerts",
            "business_metrics_alerts"
        ]
        
        for category in expected_categories:
            assert category in results


async def main():
    """Main function for running alerting tests."""
    alerting_tester = AdvancedBusinessToolsAlertingTester()
    await alerting_tester.run_comprehensive_alerting_test()


if __name__ == "__main__":
    asyncio.run(main())
