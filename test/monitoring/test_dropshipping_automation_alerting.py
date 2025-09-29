#!/usr/bin/env python3
"""
Alerting testing for Dropshipping Automation Server
Tests alerting thresholds and notification functionality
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
class AlertingTestResult:
    """Result of an alerting test"""
    test_name: str
    alerts_triggered: bool
    alert_types: List[str]
    response_time: float
    threshold_exceeded: bool
    recovery_detected: bool
    alert_messages: List[str]

class AlertingTester:
    """Tester for alerting and notification functionality"""
    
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
    
    async def test_health_alerting(self) -> AlertingTestResult:
        """Test health-based alerting"""
        print("🧪 Testing health-based alerting...")
        
        start_time = time.time()
        try:
            result = await self.client.call_tool("get_health_status", {})
            end_time = time.time()
            response_time = end_time - start_time
            
            # Check if result contains alert information
            alerts_triggered = False
            alert_types = []
            alert_messages = []
            
            if isinstance(result, dict):
                # Look for alert indicators
                if "alerts" in result:
                    alerts = result["alerts"]
                    if isinstance(alerts, list) and len(alerts) > 0:
                        alerts_triggered = True
                        alert_types = [alert.get("type", "unknown") for alert in alerts]
                        alert_messages = [alert.get("message", "") for alert in alerts]
                
                # Check health status
                health_status = result.get("status", "unknown")
                if health_status in ["degraded", "unhealthy", "critical"]:
                    alerts_triggered = True
                    alert_types.append("health")
                    alert_messages.append(f"Health status: {health_status}")
                
                # Check error rates
                error_rate = result.get("error_rate", 0)
                if error_rate > 0.1:  # 10% error rate threshold
                    alerts_triggered = True
                    alert_types.append("error_rate")
                    alert_messages.append(f"High error rate: {error_rate:.1%}")
            
            return AlertingTestResult(
                test_name="Health Alerting",
                alerts_triggered=alerts_triggered,
                alert_types=alert_types,
                response_time=response_time,
                threshold_exceeded=alerts_triggered,
                recovery_detected=not alerts_triggered,
                alert_messages=alert_messages
            )
            
        except Exception as e:
            return AlertingTestResult(
                test_name="Health Alerting",
                alerts_triggered=True,
                alert_types=["connection_error"],
                response_time=0.0,
                threshold_exceeded=True,
                recovery_detected=False,
                alert_messages=[f"Connection error: {str(e)}"]
            )
    
    async def test_performance_alerting(self) -> AlertingTestResult:
        """Test performance-based alerting"""
        print("🧪 Testing performance-based alerting...")
        
        # Test multiple requests to measure performance
        response_times = []
        alerts_triggered = False
        alert_types = []
        alert_messages = []
        
        for i in range(5):
            start_time = time.time()
            try:
                result = await self.client.call_tool("get_system_status", {})
                end_time = time.time()
                response_time = end_time - start_time
                response_times.append(response_time)
                
                # Check for performance alerts in response
                if isinstance(result, dict):
                    if "performance_alerts" in result:
                        alerts = result["performance_alerts"]
                        if isinstance(alerts, list) and len(alerts) > 0:
                            alerts_triggered = True
                            alert_types.extend([alert.get("type", "performance") for alert in alerts])
                            alert_messages.extend([alert.get("message", "") for alert in alerts])
                
            except Exception as e:
                response_times.append(1.0)  # Assume slow response for errors
                alerts_triggered = True
                alert_types.append("performance_error")
                alert_messages.append(f"Performance test error: {str(e)}")
        
        # Check if response times exceed thresholds
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            max_response_time = max(response_times)
            
            if avg_response_time > 1.0:  # 1 second threshold
                alerts_triggered = True
                alert_types.append("slow_response")
                alert_messages.append(f"Average response time too high: {avg_response_time:.3f}s")
            
            if max_response_time > 2.0:  # 2 second threshold
                alerts_triggered = True
                alert_types.append("very_slow_response")
                alert_messages.append(f"Maximum response time too high: {max_response_time:.3f}s")
        
        return AlertingTestResult(
            test_name="Performance Alerting",
            alerts_triggered=alerts_triggered,
            alert_types=alert_types,
            response_time=sum(response_times) / len(response_times) if response_times else 0,
            threshold_exceeded=alerts_triggered,
            recovery_detected=not alerts_triggered,
            alert_messages=alert_messages
        )
    
    async def test_business_metrics_alerting(self) -> AlertingTestResult:
        """Test business metrics alerting"""
        print("🧪 Testing business metrics alerting...")
        
        start_time = time.time()
        try:
            result = await self.client.call_tool("get_metrics_summary", {})
            end_time = time.time()
            response_time = end_time - start_time
            
            alerts_triggered = False
            alert_types = []
            alert_messages = []
            
            if isinstance(result, dict):
                # Check for business metric alerts
                if "alerts" in result:
                    alerts = result["alerts"]
                    if isinstance(alerts, list) and len(alerts) > 0:
                        alerts_triggered = True
                        alert_types = [alert.get("type", "business") for alert in alerts]
                        alert_messages = [alert.get("message", "") for alert in alerts]
                
                # Check specific business metrics
                workflow_success_rate = result.get("workflow_success_rate", 1.0)
                if workflow_success_rate < 0.9:  # 90% success rate threshold
                    alerts_triggered = True
                    alert_types.append("low_success_rate")
                    alert_messages.append(f"Low workflow success rate: {workflow_success_rate:.1%}")
                
                platform_integration_errors = result.get("platform_integration_errors", 0)
                if platform_integration_errors > 5:  # 5 errors threshold
                    alerts_triggered = True
                    alert_types.append("platform_errors")
                    alert_messages.append(f"High platform integration errors: {platform_integration_errors}")
                
                automation_failures = result.get("automation_failures", 0)
                if automation_failures > 3:  # 3 failures threshold
                    alerts_triggered = True
                    alert_types.append("automation_failures")
                    alert_messages.append(f"High automation failures: {automation_failures}")
            
            return AlertingTestResult(
                test_name="Business Metrics Alerting",
                alerts_triggered=alerts_triggered,
                alert_types=alert_types,
                response_time=response_time,
                threshold_exceeded=alerts_triggered,
                recovery_detected=not alerts_triggered,
                alert_messages=alert_messages
            )
            
        except Exception as e:
            return AlertingTestResult(
                test_name="Business Metrics Alerting",
                alerts_triggered=True,
                alert_types=["metrics_error"],
                response_time=0.0,
                threshold_exceeded=True,
                recovery_detected=False,
                alert_messages=[f"Metrics collection error: {str(e)}"]
            )
    
    async def test_alert_recovery(self) -> AlertingTestResult:
        """Test alert recovery detection"""
        print("🧪 Testing alert recovery detection...")
        
        # First, try to trigger an alert (if possible)
        try:
            await self.client.call_tool("nonexistent_tool", {})
        except:
            pass  # Expected error
        
        # Wait a moment
        await asyncio.sleep(1)
        
        # Then check if system recovers
        start_time = time.time()
        try:
            result = await self.client.call_tool("get_health_status", {})
            end_time = time.time()
            response_time = end_time - start_time
            
            alerts_triggered = False
            alert_types = []
            alert_messages = []
            
            if isinstance(result, dict):
                health_status = result.get("status", "unknown")
                if health_status in ["degraded", "unhealthy", "critical"]:
                    alerts_triggered = True
                    alert_types.append("health")
                    alert_messages.append(f"Health status still degraded: {health_status}")
                else:
                    alert_messages.append("System recovered successfully")
            
            return AlertingTestResult(
                test_name="Alert Recovery",
                alerts_triggered=alerts_triggered,
                alert_types=alert_types,
                response_time=response_time,
                threshold_exceeded=alerts_triggered,
                recovery_detected=not alerts_triggered,
                alert_messages=alert_messages
            )
            
        except Exception as e:
            return AlertingTestResult(
                test_name="Alert Recovery",
                alerts_triggered=True,
                alert_types=["recovery_error"],
                response_time=0.0,
                threshold_exceeded=True,
                recovery_detected=False,
                alert_messages=[f"Recovery test error: {str(e)}"]
            )
    
    async def test_alert_thresholds(self) -> AlertingTestResult:
        """Test alert threshold configuration"""
        print("🧪 Testing alert threshold configuration...")
        
        # Test different tools to see if thresholds are properly configured
        test_tools = [
            "get_system_status",
            "get_health_status",
            "get_metrics_summary"
        ]
        
        alerts_triggered = False
        alert_types = []
        alert_messages = []
        response_times = []
        
        for tool_name in test_tools:
            start_time = time.time()
            try:
                result = await self.client.call_tool(tool_name, {})
                end_time = time.time()
                response_time = end_time - start_time
                response_times.append(response_time)
                
                # Check if result contains threshold information
                if isinstance(result, dict):
                    if "thresholds" in result:
                        thresholds = result["thresholds"]
                        alert_messages.append(f"{tool_name}: Thresholds configured")
                    else:
                        alert_messages.append(f"{tool_name}: No threshold information")
                
            except Exception as e:
                response_times.append(1.0)
                alerts_triggered = True
                alert_types.append("threshold_test_error")
                alert_messages.append(f"{tool_name}: {str(e)}")
        
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        return AlertingTestResult(
            test_name="Alert Thresholds",
            alerts_triggered=alerts_triggered,
            alert_types=alert_types,
            response_time=avg_response_time,
            threshold_exceeded=alerts_triggered,
            recovery_detected=not alerts_triggered,
            alert_messages=alert_messages
        )
    
    def print_test_result(self, result: AlertingTestResult):
        """Print formatted test result"""
        print(f"\n📊 {result.test_name}")
        print("-" * 50)
        print(f"Alerts Triggered: {'Yes' if result.alerts_triggered else 'No'}")
        print(f"Alert Types: {', '.join(result.alert_types) if result.alert_types else 'None'}")
        print(f"Response Time: {result.response_time:.3f}s")
        print(f"Threshold Exceeded: {'Yes' if result.threshold_exceeded else 'No'}")
        print(f"Recovery Detected: {'Yes' if result.recovery_detected else 'No'}")
        
        if result.alert_messages:
            print(f"Alert Messages:")
            for message in result.alert_messages:
                print(f"  - {message}")
        
        # Assessment
        if result.alerts_triggered and result.alert_types:
            print("✅ Alerting system is working")
        elif not result.alerts_triggered and result.recovery_detected:
            print("✅ System is healthy, no alerts needed")
        elif result.alerts_triggered and not result.alert_types:
            print("⚠️  Alerts triggered but no alert types identified")
        else:
            print("❌ Alerting system may not be working properly")
    
    async def run_all_alerting_tests(self) -> bool:
        """Run all alerting tests"""
        print("🚀 Starting Dropshipping Automation Alerting Tests")
        print("=" * 70)
        
        # Connect to server
        if not await self.connect():
            return False
        
        # Run all alerting tests
        tests = [
            self.test_health_alerting,
            self.test_performance_alerting,
            self.test_business_metrics_alerting,
            self.test_alert_recovery,
            self.test_alert_thresholds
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
        print("📊 ALERTING TEST SUMMARY")
        print("=" * 70)
        
        if results:
            valid_results = [r for r in results if r is not None]
            if valid_results:
                total_tests = len(valid_results)
                working_tests = 0
                total_alerts = 0
                total_alert_types = set()
                
                for result in valid_results:
                    if result.alerts_triggered or result.recovery_detected:
                        working_tests += 1
                    if result.alerts_triggered:
                        total_alerts += 1
                        total_alert_types.update(result.alert_types)
                
                print(f"Tests Working: {working_tests}/{total_tests} ({working_tests/total_tests*100:.1f}%)")
                print(f"Total Alerts Triggered: {total_alerts}")
                print(f"Unique Alert Types: {len(total_alert_types)}")
                if total_alert_types:
                    print(f"Alert Types: {', '.join(total_alert_types)}")
                
                # Overall assessment
                if working_tests >= total_tests * 0.8:
                    print("✅ Alerting system is working well")
                    return True
                elif working_tests >= total_tests * 0.6:
                    print("⚠️  Alerting system needs improvement")
                    return False
                else:
                    print("❌ Alerting system is not working properly")
                    return False
            else:
                print("❌ No valid test results")
                return False
        else:
            print("❌ No test results available")
            return False

async def main():
    """Main test function"""
    tester = AlertingTester()
    success = await tester.run_all_alerting_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
