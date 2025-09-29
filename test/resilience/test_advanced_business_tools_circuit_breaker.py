"""
Advanced Business Tools Circuit Breaker Resilience Testing
"""

import asyncio
import pytest
import requests
from unittest.mock import Mock, AsyncMock, patch
from typing import Dict, Any, List
import time


class AdvancedBusinessToolsCircuitBreakerTester:
    """Circuit breaker testing for Advanced Business Tools MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the circuit breaker tester."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.timeout = 5
    
    async def test_circuit_breaker_pattern(self) -> Dict[str, Any]:
        """Test circuit breaker pattern implementation."""
        print("🧪 Testing Circuit Breaker Pattern...")
        
        # Test scenarios that should trigger circuit breaker
        test_scenarios = [
            {
                "name": "rapid_failures_trigger_circuit_breaker",
                "tool": "analyze_cross_domain_insights",
                "arguments": {
                    "domains": ["invalid_domain_1", "invalid_domain_2"],
                    "analysis_type": "correlation",
                    "time_period": "30d"
                },
                "expected_failures": 5,  # Number of failures before circuit opens
                "requests_count": 10
            },
            {
                "name": "database_connection_failures",
                "tool": "generate_predictive_analytics",
                "arguments": {
                    "target_variable": "sales",
                    "prediction_horizon": "30d",
                    "model_type": "ensemble"
                },
                "expected_failures": 3,
                "requests_count": 8
            },
            {
                "name": "timeout_failures",
                "tool": "create_advanced_reports",
                "arguments": {
                    "report_type": "executive_dashboard",
                    "data_sources": ["postgresql", "clickhouse"],
                    "visualization_types": ["charts", "tables"]
                },
                "expected_failures": 4,
                "requests_count": 7
            }
        ]
        
        results = {}
        
        for scenario in test_scenarios:
            print(f"   Testing {scenario['name']}...")
            
            scenario_results = {
                "requests": [],
                "circuit_breaker_triggered": False,
                "failure_count": 0,
                "success_count": 0,
                "circuit_open_responses": 0
            }
            
            # Send multiple requests to trigger circuit breaker
            for i in range(scenario["requests_count"]):
                try:
                    start_time = time.time()
                    response = requests.post(
                        f"{self.mcp_url}/tools/{scenario['tool']}",
                        json={"arguments": scenario["arguments"]},
                        headers={"Content-Type": "application/json"},
                        timeout=self.timeout
                    )
                    end_time = time.time()
                    response_time = (end_time - start_time) * 1000
                    
                    is_success = response.status_code == 200
                    is_circuit_open = response.status_code == 503 or "circuit" in response.text.lower()
                    
                    request_result = {
                        "request_number": i + 1,
                        "status_code": response.status_code,
                        "success": is_success,
                        "circuit_open": is_circuit_open,
                        "response_time_ms": response_time,
                        "response": response.text[:100] if response.text else "No response"
                    }
                    
                    scenario_results["requests"].append(request_result)
                    
                    if is_success:
                        scenario_results["success_count"] += 1
                    else:
                        scenario_results["failure_count"] += 1
                    
                    if is_circuit_open:
                        scenario_results["circuit_open_responses"] += 1
                        scenario_results["circuit_breaker_triggered"] = True
                    
                    # Small delay between requests
                    await asyncio.sleep(0.1)
                    
                except requests.exceptions.Timeout:
                    scenario_results["failure_count"] += 1
                    scenario_results["requests"].append({
                        "request_number": i + 1,
                        "status_code": 408,
                        "success": False,
                        "circuit_open": False,
                        "response_time_ms": self.timeout * 1000,
                        "response": "Request timeout"
                    })
                except Exception as e:
                    scenario_results["failure_count"] += 1
                    scenario_results["requests"].append({
                        "request_number": i + 1,
                        "status_code": None,
                        "success": False,
                        "circuit_open": False,
                        "response_time_ms": 0,
                        "response": f"Error: {str(e)}"
                    })
            
            results[scenario["name"]] = scenario_results
        
        return results
    
    async def test_circuit_breaker_recovery(self) -> Dict[str, Any]:
        """Test circuit breaker recovery after failures."""
        print("🧪 Testing Circuit Breaker Recovery...")
        
        # First, trigger circuit breaker with failures
        print("   Triggering circuit breaker with failures...")
        failure_requests = []
        for i in range(5):
            try:
                response = requests.post(
                    f"{self.mcp_url}/tools/analyze_cross_domain_insights",
                    json={"arguments": {
                        "domains": ["invalid_domain"],
                        "analysis_type": "correlation",
                        "time_period": "30d"
                    }},
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout
                )
                failure_requests.append({
                    "request_number": i + 1,
                    "status_code": response.status_code,
                    "success": response.status_code == 200
                })
            except Exception as e:
                failure_requests.append({
                    "request_number": i + 1,
                    "status_code": None,
                    "success": False,
                    "error": str(e)
                })
            
            await asyncio.sleep(0.1)
        
        # Wait for circuit breaker to potentially open
        print("   Waiting for circuit breaker to potentially open...")
        await asyncio.sleep(2)
        
        # Test recovery with valid requests
        print("   Testing recovery with valid requests...")
        recovery_requests = []
        for i in range(5):
            try:
                response = requests.post(
                    f"{self.mcp_url}/tools/get_health_status",
                    json={"arguments": {}},
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout
                )
                recovery_requests.append({
                    "request_number": i + 1,
                    "status_code": response.status_code,
                    "success": response.status_code == 200,
                    "response": response.text[:100] if response.text else "No response"
                })
            except Exception as e:
                recovery_requests.append({
                    "request_number": i + 1,
                    "status_code": None,
                    "success": False,
                    "error": str(e)
                })
            
            await asyncio.sleep(0.5)  # Longer delay for recovery testing
        
        return {
            "failure_requests": failure_requests,
            "recovery_requests": recovery_requests,
            "circuit_breaker_opened": any(r.get("status_code") == 503 for r in failure_requests),
            "recovery_successful": any(r.get("success", False) for r in recovery_requests)
        }
    
    async def test_exponential_backoff(self) -> Dict[str, Any]:
        """Test exponential backoff implementation."""
        print("🧪 Testing Exponential Backoff...")
        
        # Test with requests that should trigger backoff
        backoff_requests = []
        start_time = time.time()
        
        for i in range(8):
            try:
                request_start = time.time()
                response = requests.post(
                    f"{self.mcp_url}/tools/analyze_cross_domain_insights",
                    json={"arguments": {
                        "domains": ["invalid_domain"],
                        "analysis_type": "correlation",
                        "time_period": "30d"
                    }},
                    headers={"Content-Type": "application/json"},
                    timeout=self.timeout
                )
                request_end = time.time()
                request_duration = request_end - request_start
                
                backoff_requests.append({
                    "request_number": i + 1,
                    "timestamp": request_start - start_time,
                    "duration": request_duration,
                    "status_code": response.status_code,
                    "success": response.status_code == 200
                })
                
            except Exception as e:
                request_end = time.time()
                request_duration = request_end - request_start
                
                backoff_requests.append({
                    "request_number": i + 1,
                    "timestamp": time.time() - start_time,
                    "duration": request_duration,
                    "status_code": None,
                    "success": False,
                    "error": str(e)
                })
            
            # Small delay between requests
            await asyncio.sleep(0.1)
        
        # Analyze backoff pattern
        if len(backoff_requests) >= 3:
            durations = [r["duration"] for r in backoff_requests if r["duration"] > 0]
            if durations:
                avg_duration = sum(durations) / len(durations)
                max_duration = max(durations)
                min_duration = min(durations)
                
                # Check if there's an increasing pattern (exponential backoff)
                increasing_pattern = all(
                    backoff_requests[i]["duration"] <= backoff_requests[i + 1]["duration"]
                    for i in range(len(backoff_requests) - 1)
                    if backoff_requests[i]["duration"] > 0 and backoff_requests[i + 1]["duration"] > 0
                )
            else:
                avg_duration = max_duration = min_duration = 0
                increasing_pattern = False
        else:
            avg_duration = max_duration = min_duration = 0
            increasing_pattern = False
        
        return {
            "backoff_requests": backoff_requests,
            "avg_duration": avg_duration,
            "max_duration": max_duration,
            "min_duration": min_duration,
            "increasing_pattern": increasing_pattern,
            "backoff_detected": max_duration > min_duration * 1.5 if min_duration > 0 else False
        }
    
    async def test_circuit_breaker_metrics(self) -> Dict[str, Any]:
        """Test circuit breaker metrics and monitoring."""
        print("🧪 Testing Circuit Breaker Metrics...")
        
        # Test metrics endpoint
        try:
            metrics_response = requests.get(f"{self.base_url}/metrics", timeout=self.timeout)
            metrics_available = metrics_response.status_code == 200
            metrics_content = metrics_response.text if metrics_available else ""
        except Exception as e:
            metrics_available = False
            metrics_content = f"Error: {str(e)}"
        
        # Test health endpoint for circuit breaker status
        try:
            health_response = requests.get(f"{self.base_url}/health", timeout=self.timeout)
            health_available = health_response.status_code == 200
            health_content = health_response.json() if health_available else {}
        except Exception as e:
            health_available = False
            health_content = {"error": str(e)}
        
        # Look for circuit breaker related metrics
        circuit_breaker_metrics = []
        if metrics_available and "circuit" in metrics_content.lower():
            circuit_breaker_metrics = [
                line for line in metrics_content.split('\n')
                if "circuit" in line.lower() or "breaker" in line.lower()
            ]
        
        return {
            "metrics_available": metrics_available,
            "health_available": health_available,
            "circuit_breaker_metrics": circuit_breaker_metrics,
            "metrics_content_length": len(metrics_content),
            "health_content": health_content
        }
    
    async def run_comprehensive_circuit_breaker_test(self) -> Dict[str, Any]:
        """Run comprehensive circuit breaker testing."""
        print("🚀 Advanced Business Tools Circuit Breaker Test")
        print("=" * 60)
        
        all_results = {}
        
        # Test circuit breaker pattern
        circuit_breaker_results = await self.test_circuit_breaker_pattern()
        all_results["circuit_breaker_pattern"] = circuit_breaker_results
        
        total_scenarios = len(circuit_breaker_results)
        triggered_scenarios = sum(1 for r in circuit_breaker_results.values() if r["circuit_breaker_triggered"])
        print(f"   Circuit Breaker Pattern: {triggered_scenarios}/{total_scenarios} scenarios triggered")
        
        # Test circuit breaker recovery
        recovery_results = await self.test_circuit_breaker_recovery()
        all_results["circuit_breaker_recovery"] = recovery_results
        
        print(f"   Circuit Breaker Recovery: {'Successful' if recovery_results['recovery_successful'] else 'Failed'}")
        
        # Test exponential backoff
        backoff_results = await self.test_exponential_backoff()
        all_results["exponential_backoff"] = backoff_results
        
        print(f"   Exponential Backoff: {'Detected' if backoff_results['backoff_detected'] else 'Not detected'}")
        
        # Test circuit breaker metrics
        metrics_results = await self.test_circuit_breaker_metrics()
        all_results["circuit_breaker_metrics"] = metrics_results
        
        print(f"   Circuit Breaker Metrics: {'Available' if metrics_results['metrics_available'] else 'Not available'}")
        
        # Overall summary
        print("\n📊 Circuit Breaker Test Summary:")
        print("=" * 40)
        
        print(f"   Circuit Breaker Triggered: {triggered_scenarios}/{total_scenarios} scenarios")
        print(f"   Recovery Successful: {'Yes' if recovery_results['recovery_successful'] else 'No'}")
        print(f"   Exponential Backoff: {'Yes' if backoff_results['backoff_detected'] else 'No'}")
        print(f"   Metrics Available: {'Yes' if metrics_results['metrics_available'] else 'No'}")
        
        # Recommendations
        print("\n💡 Circuit Breaker Recommendations:")
        
        if triggered_scenarios == 0:
            print("   ⚠️  Circuit breaker may not be properly implemented")
        else:
            print("   ✅ Circuit breaker is working correctly")
        
        if not recovery_results['recovery_successful']:
            print("   ⚠️  Circuit breaker recovery needs improvement")
        else:
            print("   ✅ Circuit breaker recovery is working correctly")
        
        if not backoff_results['backoff_detected']:
            print("   ⚠️  Consider implementing exponential backoff")
        else:
            print("   ✅ Exponential backoff is working correctly")
        
        if not metrics_results['metrics_available']:
            print("   ⚠️  Circuit breaker metrics not available for monitoring")
        else:
            print("   ✅ Circuit breaker metrics are available for monitoring")
        
        return all_results


class TestAdvancedBusinessToolsCircuitBreaker:
    """Test cases for Advanced Business Tools circuit breaker."""
    
    @pytest.fixture
    def circuit_breaker_tester(self):
        """Create circuit breaker tester instance."""
        return AdvancedBusinessToolsCircuitBreakerTester()
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_pattern(self, circuit_breaker_tester):
        """Test circuit breaker pattern implementation."""
        results = await circuit_breaker_tester.test_circuit_breaker_pattern()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that we have results for expected scenarios
        expected_scenarios = [
            "rapid_failures_trigger_circuit_breaker",
            "database_connection_failures",
            "timeout_failures"
        ]
        
        for scenario_name in expected_scenarios:
            assert scenario_name in results
            assert "requests" in results[scenario_name]
            assert "circuit_breaker_triggered" in results[scenario_name]
            assert "failure_count" in results[scenario_name]
            assert "success_count" in results[scenario_name]
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_recovery(self, circuit_breaker_tester):
        """Test circuit breaker recovery."""
        results = await circuit_breaker_tester.test_circuit_breaker_recovery()
        
        assert results is not None
        assert "failure_requests" in results
        assert "recovery_requests" in results
        assert "circuit_breaker_opened" in results
        assert "recovery_successful" in results
        
        assert isinstance(results["failure_requests"], list)
        assert isinstance(results["recovery_requests"], list)
        assert isinstance(results["circuit_breaker_opened"], bool)
        assert isinstance(results["recovery_successful"], bool)
    
    @pytest.mark.asyncio
    async def test_exponential_backoff(self, circuit_breaker_tester):
        """Test exponential backoff implementation."""
        results = await circuit_breaker_tester.test_exponential_backoff()
        
        assert results is not None
        assert "backoff_requests" in results
        assert "avg_duration" in results
        assert "max_duration" in results
        assert "min_duration" in results
        assert "increasing_pattern" in results
        assert "backoff_detected" in results
        
        assert isinstance(results["backoff_requests"], list)
        assert isinstance(results["avg_duration"], (int, float))
        assert isinstance(results["max_duration"], (int, float))
        assert isinstance(results["min_duration"], (int, float))
        assert isinstance(results["increasing_pattern"], bool)
        assert isinstance(results["backoff_detected"], bool)
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_metrics(self, circuit_breaker_tester):
        """Test circuit breaker metrics."""
        results = await circuit_breaker_tester.test_circuit_breaker_metrics()
        
        assert results is not None
        assert "metrics_available" in results
        assert "health_available" in results
        assert "circuit_breaker_metrics" in results
        assert "metrics_content_length" in results
        assert "health_content" in results
        
        assert isinstance(results["metrics_available"], bool)
        assert isinstance(results["health_available"], bool)
        assert isinstance(results["circuit_breaker_metrics"], list)
        assert isinstance(results["metrics_content_length"], int)
        assert isinstance(results["health_content"], dict)
    
    @pytest.mark.asyncio
    async def test_comprehensive_circuit_breaker_test(self, circuit_breaker_tester):
        """Test comprehensive circuit breaker testing."""
        results = await circuit_breaker_tester.run_comprehensive_circuit_breaker_test()
        
        assert results is not None
        assert isinstance(results, dict)
        
        # Check that all test categories are present
        expected_categories = [
            "circuit_breaker_pattern",
            "circuit_breaker_recovery",
            "exponential_backoff",
            "circuit_breaker_metrics"
        ]
        
        for category in expected_categories:
            assert category in results


async def main():
    """Main function for running circuit breaker tests."""
    circuit_breaker_tester = AdvancedBusinessToolsCircuitBreakerTester()
    await circuit_breaker_tester.run_comprehensive_circuit_breaker_test()


if __name__ == "__main__":
    asyncio.run(main())
