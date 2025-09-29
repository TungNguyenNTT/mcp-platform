#!/usr/bin/env python3
"""
Metrics collection testing for Dropshipping Automation Server
Tests monitoring and metrics collection functionality
"""

import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_mcp_adapters import MultiServerMCPClient

@dataclass
class MetricsTestResult:
    """Result of a metrics test"""
    test_name: str
    metrics_collected: bool
    response_time_metrics: Dict[str, float]
    error_rate: float
    throughput: float
    system_health: str
    business_metrics: Dict[str, Any]

class MetricsTester:
    """Tester for metrics collection and monitoring"""
    
    def __init__(self, server_url: str = "http://localhost:8000/mcp"):
        self.server_url = server_url
        self.client = None
        
    async def connect(self) -> bool:
        """Connect to MCP server"""
        try:
            self.client = MultiServerMCPClient()
            await self.client.connect(self.server_url)
            print(f"✅ Connected to MCP server at {self.server_url}")
            return True
        except Exception as e:
            print(f"❌ Failed to connect to MCP server: {e}")
            return False
    
    async def test_system_metrics(self) -> MetricsTestResult:
        """Test system metrics collection"""
        print("🧪 Testing system metrics collection...")
        
        # Test system status tool
        start_time = time.time()
        try:
            result = await self.client.call_tool("get_system_status", {})
            end_time = time.time()
            response_time = end_time - start_time
            
            # Check if result contains metrics
            metrics_collected = isinstance(result, dict) and len(result) > 0
            
            response_time_metrics = {
                "avg_response_time": response_time,
                "min_response_time": response_time,
                "max_response_time": response_time
            }
            
            return MetricsTestResult(
                test_name="System Metrics",
                metrics_collected=metrics_collected,
                response_time_metrics=response_time_metrics,
                error_rate=0.0,
                throughput=1.0 / response_time if response_time > 0 else 0,
                system_health="healthy" if metrics_collected else "unhealthy",
                business_metrics=result if isinstance(result, dict) else {}
            )
            
        except Exception as e:
            return MetricsTestResult(
                test_name="System Metrics",
                metrics_collected=False,
                response_time_metrics={},
                error_rate=1.0,
                throughput=0.0,
                system_health="unhealthy",
                business_metrics={"error": str(e)}
            )
    
    async def test_health_metrics(self) -> MetricsTestResult:
        """Test health metrics collection"""
        print("🧪 Testing health metrics collection...")
        
        start_time = time.time()
        try:
            result = await self.client.call_tool("get_health_status", {})
            end_time = time.time()
            response_time = end_time - start_time
            
            # Check if result contains health metrics
            metrics_collected = isinstance(result, dict) and len(result) > 0
            
            response_time_metrics = {
                "avg_response_time": response_time,
                "min_response_time": response_time,
                "max_response_time": response_time
            }
            
            return MetricsTestResult(
                test_name="Health Metrics",
                metrics_collected=metrics_collected,
                response_time_metrics=response_time_metrics,
                error_rate=0.0,
                throughput=1.0 / response_time if response_time > 0 else 0,
                system_health="healthy" if metrics_collected else "unhealthy",
                business_metrics=result if isinstance(result, dict) else {}
            )
            
        except Exception as e:
            return MetricsTestResult(
                test_name="Health Metrics",
                metrics_collected=False,
                response_time_metrics={},
                error_rate=1.0,
                throughput=0.0,
                system_health="unhealthy",
                business_metrics={"error": str(e)}
            )
    
    async def test_performance_metrics(self) -> MetricsTestResult:
        """Test performance metrics collection"""
        print("🧪 Testing performance metrics collection...")
        
        # Test multiple requests to get performance data
        tools_to_test = [
            "get_system_status",
            "get_health_status", 
            "get_metrics_summary"
        ]
        
        response_times = []
        successful_requests = 0
        failed_requests = 0
        all_metrics = {}
        
        for tool_name in tools_to_test:
            start_time = time.time()
            try:
                result = await self.client.call_tool(tool_name, {})
                end_time = time.time()
                response_time = end_time - start_time
                response_times.append(response_time)
                successful_requests += 1
                
                if isinstance(result, dict):
                    all_metrics.update(result)
                    
            except Exception as e:
                failed_requests += 1
                print(f"  Warning: {tool_name} failed - {e}")
        
        # Calculate performance metrics
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            min_response_time = min(response_times)
            max_response_time = max(response_times)
        else:
            avg_response_time = 0.0
            min_response_time = 0.0
            max_response_time = 0.0
        
        total_requests = successful_requests + failed_requests
        error_rate = failed_requests / total_requests if total_requests > 0 else 0
        throughput = successful_requests / sum(response_times) if response_times else 0
        
        return MetricsTestResult(
            test_name="Performance Metrics",
            metrics_collected=len(all_metrics) > 0,
            response_time_metrics={
                "avg_response_time": avg_response_time,
                "min_response_time": min_response_time,
                "max_response_time": max_response_time
            },
            error_rate=error_rate,
            throughput=throughput,
            system_health="healthy" if error_rate < 0.1 else "degraded" if error_rate < 0.5 else "unhealthy",
            business_metrics=all_metrics
        )
    
    async def test_business_metrics(self) -> MetricsTestResult:
        """Test business metrics collection"""
        print("🧪 Testing business metrics collection...")
        
        # Test business-specific tools
        business_tools = [
            ("automate_dropshipping_workflow", {
                "workflow_name": "metrics_test",
                "workflow_type": "test",
                "workflow_config": {
                    "platforms": ["shopify"],
                    "automation_level": "basic"
                }
            }),
            ("monitor_automation_performance", {}),
            ("process_automation_analytics", {})
        ]
        
        response_times = []
        successful_requests = 0
        failed_requests = 0
        business_metrics = {}
        
        for tool_name, args in business_tools:
            start_time = time.time()
            try:
                result = await self.client.call_tool(tool_name, args)
                end_time = time.time()
                response_time = end_time - start_time
                response_times.append(response_time)
                successful_requests += 1
                
                if isinstance(result, dict):
                    business_metrics[tool_name] = result
                    
            except Exception as e:
                failed_requests += 1
                print(f"  Warning: {tool_name} failed - {e}")
        
        # Calculate metrics
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            min_response_time = min(response_times)
            max_response_time = max(response_times)
        else:
            avg_response_time = 0.0
            min_response_time = 0.0
            max_response_time = 0.0
        
        total_requests = successful_requests + failed_requests
        error_rate = failed_requests / total_requests if total_requests > 0 else 0
        throughput = successful_requests / sum(response_times) if response_times else 0
        
        return MetricsTestResult(
            test_name="Business Metrics",
            metrics_collected=len(business_metrics) > 0,
            response_time_metrics={
                "avg_response_time": avg_response_time,
                "min_response_time": min_response_time,
                "max_response_time": max_response_time
            },
            error_rate=error_rate,
            throughput=throughput,
            system_health="healthy" if error_rate < 0.1 else "degraded" if error_rate < 0.5 else "unhealthy",
            business_metrics=business_metrics
        )
    
    async def test_metrics_under_load(self) -> MetricsTestResult:
        """Test metrics collection under load"""
        print("🧪 Testing metrics collection under load...")
        
        # Create concurrent requests
        async def load_request(request_id: int):
            start_time = time.time()
            try:
                result = await self.client.call_tool("get_system_status", {})
                end_time = time.time()
                response_time = end_time - start_time
                return True, response_time, result
            except Exception as e:
                end_time = time.time()
                response_time = end_time - start_time
                return False, response_time, str(e)
        
        # Run concurrent requests
        num_requests = 10
        tasks = [load_request(i) for i in range(num_requests)]
        
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        total_time = time.time() - start_time
        
        # Analyze results
        response_times = []
        successful_requests = 0
        failed_requests = 0
        all_metrics = {}
        
        for result in results:
            if isinstance(result, tuple):
                success, response_time, data = result
                response_times.append(response_time)
                if success:
                    successful_requests += 1
                    if isinstance(data, dict):
                        all_metrics.update(data)
                else:
                    failed_requests += 1
            else:
                failed_requests += 1
        
        # Calculate metrics
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            min_response_time = min(response_times)
            max_response_time = max(response_times)
        else:
            avg_response_time = 0.0
            min_response_time = 0.0
            max_response_time = 0.0
        
        total_requests = successful_requests + failed_requests
        error_rate = failed_requests / total_requests if total_requests > 0 else 0
        throughput = successful_requests / total_time if total_time > 0 else 0
        
        return MetricsTestResult(
            test_name="Metrics Under Load",
            metrics_collected=len(all_metrics) > 0,
            response_time_metrics={
                "avg_response_time": avg_response_time,
                "min_response_time": min_response_time,
                "max_response_time": max_response_time
            },
            error_rate=error_rate,
            throughput=throughput,
            system_health="healthy" if error_rate < 0.1 else "degraded" if error_rate < 0.5 else "unhealthy",
            business_metrics=all_metrics
        )
    
    def print_test_result(self, result: MetricsTestResult):
        """Print formatted test result"""
        print(f"\n📊 {result.test_name}")
        print("-" * 50)
        print(f"Metrics Collected: {'Yes' if result.metrics_collected else 'No'}")
        print(f"System Health: {result.system_health}")
        print(f"Error Rate: {result.error_rate:.1%}")
        print(f"Throughput: {result.throughput:.2f} requests/second")
        
        if result.response_time_metrics:
            print(f"Response Time Metrics:")
            for metric, value in result.response_time_metrics.items():
                print(f"  {metric}: {value:.3f}s")
        
        if result.business_metrics:
            print(f"Business Metrics: {len(result.business_metrics)} metrics collected")
            for key, value in list(result.business_metrics.items())[:3]:
                print(f"  {key}: {str(value)[:50]}{'...' if len(str(value)) > 50 else ''}")
        
        # Assessment
        if result.metrics_collected and result.error_rate < 0.1:
            print("✅ Metrics collection working well")
        elif result.metrics_collected:
            print("⚠️  Metrics collected but with some errors")
        else:
            print("❌ Metrics collection not working properly")
    
    async def run_all_metrics_tests(self) -> bool:
        """Run all metrics collection tests"""
        print("🚀 Starting Dropshipping Automation Metrics Collection Tests")
        print("=" * 70)
        
        # Connect to server
        if not await self.connect():
            return False
        
        # Run all metrics tests
        tests = [
            self.test_system_metrics,
            self.test_health_metrics,
            self.test_performance_metrics,
            self.test_business_metrics,
            self.test_metrics_under_load
        ]
        
        results = []
        for test_func in tests:
            try:
                result = await test_func()
                self.print_test_result(result)
                results.append(result)
            except Exception as e:
                print(f"❌ Test {test_func.__name__} failed with exception: {e}")
                results.append(None)
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 METRICS COLLECTION TEST SUMMARY")
        print("=" * 70)
        
        if results:
            valid_results = [r for r in results if r is not None]
            if valid_results:
                total_tests = len(valid_results)
                successful_tests = sum(1 for r in valid_results if r.metrics_collected and r.error_rate < 0.1)
                
                print(f"Tests Passed: {successful_tests}/{total_tests} ({successful_tests/total_tests*100:.1f}%)")
                
                # Overall metrics summary
                all_response_times = []
                total_requests = 0
                total_successful = 0
                
                for result in valid_results:
                    if result.response_time_metrics:
                        all_response_times.append(result.response_time_metrics.get("avg_response_time", 0))
                    total_requests += result.response_time_metrics.get("total_requests", 1)
                    total_successful += int((1 - result.error_rate) * total_requests)
                
                if all_response_times:
                    overall_avg_response_time = sum(all_response_times) / len(all_response_times)
                    print(f"Overall Average Response Time: {overall_avg_response_time:.3f}s")
                
                if total_requests > 0:
                    overall_success_rate = total_successful / total_requests
                    print(f"Overall Success Rate: {overall_success_rate:.1%}")
                
                # Health assessment
                healthy_tests = sum(1 for r in valid_results if r.system_health == "healthy")
                print(f"Healthy Systems: {healthy_tests}/{total_tests}")
                
                if successful_tests >= total_tests * 0.8:
                    print("✅ Metrics collection is working well")
                    return True
                elif successful_tests >= total_tests * 0.6:
                    print("⚠️  Metrics collection needs improvement")
                    return False
                else:
                    print("❌ Metrics collection is not working properly")
                    return False
            else:
                print("❌ No valid test results")
                return False
        else:
            print("❌ No test results available")
            return False

async def main():
    """Main test function"""
    tester = MetricsTester()
    success = await tester.run_all_metrics_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
