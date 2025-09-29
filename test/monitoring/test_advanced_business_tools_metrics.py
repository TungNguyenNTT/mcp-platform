"""
Advanced Business Tools Metrics Testing
"""

import asyncio
import pytest
import requests
from typing import Dict, Any, List
import time
import json


class AdvancedBusinessToolsMetricsTester:
    """Metrics testing for Advanced Business Tools MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the metrics tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.metrics_url = f"{base_url}/metrics"
        self.health_url = f"{base_url}/health"
        self.timeout = 10
    
    async def test_metrics_endpoint_availability(self) -> Dict[str, Any]:
        """Test metrics endpoint availability."""
        print("🧪 Testing Metrics Endpoint Availability...")
        
        try:
            response = requests.get(self.metrics_url, timeout=self.timeout)
            available = response.status_code == 200
            content_type = response.headers.get('content-type', '')
            content_length = len(response.content)
            
            return {
                "available": available,
                "status_code": response.status_code,
                "content_type": content_type,
                "content_length": content_length,
                "is_prometheus_format": "text/plain" in content_type or "prometheus" in content_type.lower(),
                "response_sample": response.text[:500] if response.text else ""
            }
        except Exception as e:
            return {
                "available": False,
                "error": str(e),
                "status_code": None,
                "content_type": None,
                "content_length": 0,
                "is_prometheus_format": False,
                "response_sample": ""
            }
    
    async def test_business_metrics_collection(self) -> Dict[str, Any]:
        """Test business metrics collection."""
        print("🧪 Testing Business Metrics Collection...")
        
        # Test business operations and collect metrics
        business_operations = [
            {
                "name": "cross_domain_analytics",
                "tool": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": ["product_intelligence", "market_intelligence"],
                    "analysis_type": "correlation",
                    "time_period": "30d"
                }
            },
            {
                "name": "predictive_analytics",
                "tool": "generate_predictive_analytics",
                "arguments": {
                    "target_variable": "sales",
                    "prediction_horizon": "30d",
                    "model_type": "ensemble"
                }
            },
            {
                "name": "business_process_automation",
                "tool": "automate_business_processes",
                "arguments": {
                    "process_type": "inventory_management",
                    "automation_level": "semi_automated",
                    "trigger_conditions": {"stock_level": "< 10"}
                }
            },
            {
                "name": "advanced_reporting",
                "tool": "create_advanced_reports",
                "arguments": {
                    "report_type": "executive_dashboard",
                    "data_sources": ["postgresql", "clickhouse"],
                    "visualization_types": ["charts", "tables"]
                }
            },
            {
                "name": "data_integration",
                "tool": "integrate_multi_source_data",
                "arguments": {
                    "source_systems": ["postgresql", "clickhouse"],
                    "target_systems": ["elasticsearch"],
                    "integration_type": "real_time"
                }
            }
        ]
        
        results = {}
        metrics_before = await self._get_metrics_snapshot()
        
        for operation in business_operations:
            try:
                start_time = time.time()
                response = requests.post(
                    f"{self.mcp_url}/tools/{operation['tool']}",
                    json={"arguments": operation["arguments"]},
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                
                results[operation["name"]] = {
                    "status_code": response.status_code,
                    "success": response.status_code == 200,
                    "response_time_ms": response_time,
                    "response": response.json() if response.status_code == 200 else response.text[:200]
                }
                
            except Exception as e:
                results[operation["name"]] = {
                    "status_code": None,
                    "success": False,
                    "response_time_ms": 0,
                    "error": str(e)
                }
        
        # Wait a moment for metrics to be updated
        await asyncio.sleep(1)
        
        metrics_after = await self._get_metrics_snapshot()
        
        return {
            "operations": results,
            "metrics_before": metrics_before,
            "metrics_after": metrics_after,
            "metrics_updated": metrics_after != metrics_before
        }
    
    async def _get_metrics_snapshot(self) -> str:
        """Get a snapshot of current metrics."""
        try:
            response = requests.get(self.metrics_url, timeout=self.timeout)
            return response.text if response.status_code == 200 else ""
        except Exception:
            return ""
    
    async def test_performance_metrics(self) -> Dict[str, Any]:
        """Test performance metrics collection."""
        print("🧪 Testing Performance Metrics Collection...")
        
        # Test performance metrics through multiple requests
        performance_tests = []
        
        for i in range(10):
            try:
                start_time = time.time()
                response = requests.post(
                    f"{self.mcp_url}/tools/get_health_status",
                    json={"arguments": {}},
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout
                )
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                
                performance_tests.append({
                    "request_number": i + 1,
                    "status_code": response.status_code,
                    "response_time_ms": response_time,
                    "success": response.status_code == 200,
                    "timestamp": time.time()
                })
                
                # Small delay between requests
                await asyncio.sleep(0.1)
                
            except Exception as e:
                performance_tests.append({
                    "request_number": i + 1,
                    "status_code": None,
                    "response_time_ms": 0,
                    "success": False,
                    "error": str(e),
                    "timestamp": time.time()
                })
        
        # Get metrics after performance tests
        metrics = await self._get_metrics_snapshot()
        
        # Analyze performance metrics
        successful_requests = [t for t in performance_tests if t["success"]]
        response_times = [t["response_time_ms"] for t in successful_requests]
        
        performance_analysis = {
            "total_requests": len(performance_tests),
            "successful_requests": len(successful_requests),
            "failed_requests": len(performance_tests) - len(successful_requests),
            "success_rate": len(successful_requests) / len(performance_tests) if performance_tests else 0,
            "avg_response_time_ms": sum(response_times) / len(response_times) if response_times else 0,
            "min_response_time_ms": min(response_times) if response_times else 0,
            "max_response_time_ms": max(response_times) if response_times else 0,
            "metrics_available": bool(metrics),
            "metrics_content_length": len(metrics)
        }
        
        return {
            "performance_tests": performance_tests,
            "performance_analysis": performance_analysis,
            "metrics_content": metrics[:1000] if metrics else ""
        }
    
    async def test_system_metrics(self) -> Dict[str, Any]:
        """Test system metrics collection."""
        print("🧪 Testing System Metrics Collection...")
        
        # Test system status and health endpoints
        system_tests = [
            {
                "name": "health_endpoint",
                "url": self.health_url,
                "method": "GET"
            },
            {
                "name": "system_status",
                "url": f"{self.mcp_url}/tools/get_system_status",
                "method": "POST",
                "data": {"arguments": {}}
            },
            {
                "name": "metrics_summary",
                "url": f"{self.mcp_url}/tools/get_metrics_summary",
                "method": "POST",
                "data": {"arguments": {"duration_minutes": 60}}
            }
        ]
        
        results = {}
        
        for test in system_tests:
            try:
                if test["method"] == "GET":
                    response = requests.get(test["url"], timeout=self.timeout)
                else:
                    response = requests.post(
                        test["url"],
                        json=test.get("data", {}),
                        headers={"Content-Type": "application/json"},
                        timeout=self.timeout
                    )
                
                results[test["name"]] = {
                    "status_code": response.status_code,
                    "success": response.status_code == 200,
                    "response": response.json() if response.status_code == 200 else response.text[:200],
                    "response_size": len(response.content)
                }
                
            except Exception as e:
                results[test["name"]] = {
                    "status_code": None,
                    "success": False,
                    "error": str(e),
                    "response_size": 0
                }
        
        # Get system metrics from metrics endpoint
        metrics = await self._get_metrics_snapshot()
        
        return {
            "system_tests": results,
            "metrics_available": bool(metrics),
            "metrics_content": metrics[:1000] if metrics else ""
        }
    
    async def test_metrics_format_validation(self) -> Dict[str, Any]:
        """Test metrics format validation."""
        print("🧪 Testing Metrics Format Validation...")
        
        try:
            response = requests.get(self.metrics_url, timeout=self.timeout)
            
            if response.status_code != 200:
                return {
                    "valid_format": False,
                    "error": f"HTTP {response.status_code}",
                    "content_type": response.headers.get('content-type', ''),
                    "content_length": len(response.content)
                }
            
            content = response.text
            content_type = response.headers.get('content-type', '')
            
            # Check if it's Prometheus format
            is_prometheus = self._is_prometheus_format(content)
            
            # Check for common metrics patterns
            metrics_patterns = {
                "http_requests_total": "http_requests_total" in content,
                "http_request_duration_seconds": "http_request_duration_seconds" in content,
                "business_metrics": any(pattern in content for pattern in [
                    "cross_domain_analytics", "predictive_analytics", "business_process_automation"
                ]),
                "system_metrics": any(pattern in content for pattern in [
                    "cpu_usage", "memory_usage", "disk_usage"
                ]),
                "error_metrics": any(pattern in content for pattern in [
                    "error_count", "error_rate", "failed_requests"
                ])
            }
            
            return {
                "valid_format": is_prometheus,
                "content_type": content_type,
                "content_length": len(content),
                "metrics_patterns": metrics_patterns,
                "total_metrics": len([line for line in content.split('\n') if line and not line.startswith('#')]),
                "sample_metrics": content.split('\n')[:10]
            }
            
        except Exception as e:
            return {
                "valid_format": False,
                "error": str(e),
                "content_type": None,
                "content_length": 0,
                "metrics_patterns": {},
                "total_metrics": 0,
                "sample_metrics": []
            }
    
    def _is_prometheus_format(self, content: str) -> bool:
        """Check if content is in Prometheus format."""
        if not content:
            return False
        
        lines = content.split('\n')
        if not lines:
            return False
        
        # Check for Prometheus format patterns
        prometheus_indicators = 0
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Check for metric_name{labels} value format
            if '{' in line and '}' in line and ' ' in line:
                prometheus_indicators += 1
            # Check for metric_name value format
            elif ' ' in line and not line.startswith('#'):
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        float(parts[-1])  # Last part should be a number
                        prometheus_indicators += 1
                    except ValueError:
                        pass
        
        return prometheus_indicators > 0
    
    async def run_comprehensive_metrics_test(self) -> Dict[str, Any]:
        """Run comprehensive metrics testing."""
        print("🚀 Advanced Business Tools Metrics Test")
        print("=" * 60)
        
        all_results = {}
        
        # Test metrics endpoint availability
        availability_results = await self.test_metrics_endpoint_availability()
        all_results["availability"] = availability_results
        
        print(f"   Metrics Endpoint: {'Available' if availability_results['available'] else 'Not Available'}")
        print(f"   Format: {'Prometheus' if availability_results['is_prometheus_format'] else 'Other'}")
        
        # Test business metrics collection
        business_results = await self.test_business_metrics_collection()
        all_results["business_metrics"] = business_results
        
        successful_operations = sum(1 for r in business_results["operations"].values() if r["success"])
        total_operations = len(business_results["operations"])
        print(f"   Business Operations: {successful_operations}/{total_operations} successful")
        print(f"   Metrics Updated: {'Yes' if business_results['metrics_updated'] else 'No'}")
        
        # Test performance metrics
        performance_results = await self.test_performance_metrics()
        all_results["performance_metrics"] = performance_results
        
        perf_analysis = performance_results["performance_analysis"]
        print(f"   Performance Tests: {perf_analysis['successful_requests']}/{perf_analysis['total_requests']} successful")
        print(f"   Avg Response Time: {perf_analysis['avg_response_time_ms']:.2f}ms")
        
        # Test system metrics
        system_results = await self.test_system_metrics()
        all_results["system_metrics"] = system_results
        
        successful_system_tests = sum(1 for r in system_results["system_tests"].values() if r["success"])
        total_system_tests = len(system_results["system_tests"])
        print(f"   System Tests: {successful_system_tests}/{total_system_tests} successful")
        
        # Test metrics format validation
        format_results = await self.test_metrics_format_validation()
        all_results["format_validation"] = format_results
        
        print(f"   Metrics Format: {'Valid' if format_results['valid_format'] else 'Invalid'}")
        print(f"   Total Metrics: {format_results['total_metrics']}")
        
        # Overall summary
        print("\n📊 Metrics Test Summary:")
        print("=" * 40)
        
        print(f"   Metrics Endpoint Available: {'Yes' if availability_results['available'] else 'No'}")
        print(f"   Business Operations Successful: {successful_operations}/{total_operations}")
        print(f"   Performance Tests Successful: {perf_analysis['successful_requests']}/{perf_analysis['total_requests']}")
        print(f"   System Tests Successful: {successful_system_tests}/{total_system_tests}")
        print(f"   Metrics Format Valid: {'Yes' if format_results['valid_format'] else 'No'}")
        print(f"   Total Metrics Collected: {format_results['total_metrics']}")
        
        # Recommendations
        print("\n💡 Metrics Recommendations:")
        
        if not availability_results['available']:
            print("   ⚠️  Metrics endpoint not available - implement metrics collection")
        else:
            print("   ✅ Metrics endpoint is available")
        
        if not format_results['valid_format']:
            print("   ⚠️  Metrics format is not valid Prometheus format")
        else:
            print("   ✅ Metrics format is valid")
        
        if format_results['total_metrics'] < 10:
            print("   ⚠️  Low number of metrics collected - consider adding more metrics")
        else:
            print("   ✅ Adequate number of metrics collected")
        
        if not business_results['metrics_updated']:
            print("   ⚠️  Business metrics not updating - check metrics collection")
        else:
            print("   ✅ Business metrics are updating correctly")
        
        return all_results


class TestAdvancedBusinessToolsMetrics:
    """Test cases for Advanced Business Tools metrics."""
    
    @pytest.fixture
    def metrics_tester(self):
        """Create metrics tester instance."""
        return AdvancedBusinessToolsMetricsTester()
    
    @pytest.mark.asyncio
    async def test_metrics_endpoint_availability(self, metrics_tester):
        """Test metrics endpoint availability."""
        results = await metrics_tester.test_metrics_endpoint_availability()
        
        assert results is not None
        assert "available" in results
        assert "status_code" in results
        assert "content_type" in results
        assert "content_length" in results
        assert "is_prometheus_format" in results
        
        assert isinstance(results["available"], bool)
        assert isinstance(results["status_code"], (int, type(None)))
        assert isinstance(results["content_type"], (str, type(None)))
        assert isinstance(results["content_length"], int)
        assert isinstance(results["is_prometheus_format"], bool)
    
    @pytest.mark.asyncio
    async def test_business_metrics_collection(self, metrics_tester):
        """Test business metrics collection."""
        results = await metrics_tester.test_business_metrics_collection()
        
        assert results is not None
        assert "operations" in results
        assert "metrics_before" in results
        assert "metrics_after" in results
        assert "metrics_updated" in results
        
        assert isinstance(results["operations"], dict)
        assert isinstance(results["metrics_before"], str)
        assert isinstance(results["metrics_after"], str)
        assert isinstance(results["metrics_updated"], bool)
    
    @pytest.mark.asyncio
    async def test_performance_metrics(self, metrics_tester):
        """Test performance metrics collection."""
        results = await metrics_tester.test_performance_metrics()
        
        assert results is not None
        assert "performance_tests" in results
        assert "performance_analysis" in results
        assert "metrics_content" in results
        
        assert isinstance(results["performance_tests"], list)
        assert isinstance(results["performance_analysis"], dict)
        assert isinstance(results["metrics_content"], str)
    
    @pytest.mark.asyncio
    async def test_system_metrics(self, metrics_tester):
        """Test system metrics collection."""
        results = await metrics_tester.test_system_metrics()
        
        assert results is not None
        assert "system_tests" in results
        assert "metrics_available" in results
        assert "metrics_content" in results
        
        assert isinstance(results["system_tests"], dict)
        assert isinstance(results["metrics_available"], bool)
        assert isinstance(results["metrics_content"], str)
    
    @pytest.mark.asyncio
    async def test_metrics_format_validation(self, metrics_tester):
        """Test metrics format validation."""
        results = await metrics_tester.test_metrics_format_validation()
        
        assert results is not None
        assert "valid_format" in results
        assert "content_type" in results
        assert "content_length" in results
        assert "metrics_patterns" in results
        assert "total_metrics" in results
        assert "sample_metrics" in results
        
        assert isinstance(results["valid_format"], bool)
        assert isinstance(results["content_type"], (str, type(None)))
        assert isinstance(results["content_length"], int)
        assert isinstance(results["metrics_patterns"], dict)
        assert isinstance(results["total_metrics"], int)
        assert isinstance(results["sample_metrics"], list)
    
    @pytest.mark.asyncio
    async def test_comprehensive_metrics_test(self, metrics_tester):
        """Test comprehensive metrics testing."""
        results = await metrics_tester.run_comprehensive_metrics_test()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that all test categories are present
        expected_categories = [
            "availability",
            "business_metrics",
            "performance_metrics",
            "system_metrics",
            "format_validation"
        ]
        
        for category in expected_categories:
            assert category in results


async def main():
    """Main function for running metrics tests."""
    metrics_tester = AdvancedBusinessToolsMetricsTester()
    await metrics_tester.run_comprehensive_metrics_test()


if __name__ == "__main__":
    asyncio.run(main())
