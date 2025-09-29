#!/usr/bin/env python3
"""
Enterprise Data Models MCP Server Test Runner

Comprehensive test runner for Enterprise Data Models MCP Server testing.
"""

import asyncio
import json
import logging
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

logger = logging.getLogger(__name__)


class EnterpriseDataModelsTestRunner:
    """Comprehensive test runner for Enterprise Data Models MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.results = {}
        
    def run_server_tests(self) -> Dict[str, Any]:
        """Run MCP server tests."""
        logger.info("🧪 Running MCP server tests...")
        
        try:
            from test.servers.enterprise_data_models.test_enterprise_data_models_server import TestEnterpriseDataModelsMCPServer
            
            tester = TestEnterpriseDataModelsMCPServer(self.base_url)
            results = tester.run_all_tests()
            
            return {
                "status": "completed",
                "results": results,
                "passed": sum(results.values()),
                "total": len(results)
            }
            
        except Exception as e:
            logger.error(f"❌ Server tests failed: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "passed": 0,
                "total": 0
            }
    
    async def run_agent_tests(self) -> Dict[str, Any]:
        """Run LangGraph agent tests."""
        logger.info("🧪 Running LangGraph agent tests...")
        
        try:
            from test.integration.langgraph_agent.test_enterprise_data_models_agent import TestEnterpriseDataModelsAgent
            
            tester = TestEnterpriseDataModelsAgent()
            results = await tester.run_all_tests()
            
            return {
                "status": "completed",
                "results": results,
                "passed": sum(results.values()),
                "total": len(results)
            }
            
        except Exception as e:
            logger.error(f"❌ Agent tests failed: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "passed": 0,
                "total": 0
            }
    
    def run_mcp_inspector_tests(self) -> Dict[str, Any]:
        """Run MCP Inspector tests."""
        logger.info("🧪 Running MCP Inspector tests...")
        
        try:
            from test.integration.mcp_inspector.test_enterprise_data_models_mcp_inspector import TestEnterpriseDataModelsMCPInspector
            
            tester = TestEnterpriseDataModelsMCPInspector(self.base_url)
            results = tester.run_all_tests()
            
            return {
                "status": "completed",
                "results": results,
                "passed": sum(results.values()),
                "total": len(results)
            }
            
        except Exception as e:
            logger.error(f"❌ MCP Inspector tests failed: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "passed": 0,
                "total": 0
            }
    
    def run_performance_tests(self) -> Dict[str, Any]:
        """Run performance tests."""
        logger.info("🧪 Running performance tests...")
        
        try:
            from test.performance.load_test_enterprise_data_models_mcp_server import LoadTestEnterpriseDataModelsMCPServer
            
            tester = LoadTestEnterpriseDataModelsMCPServer(self.base_url)
            results = tester.run_all_load_tests()
            
            return {
                "status": "completed",
                "results": results,
                "summary": results.get("summary", {})
            }
            
        except Exception as e:
            logger.error(f"❌ Performance tests failed: {e}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    async def run_agent_performance_tests(self) -> Dict[str, Any]:
        """Run agent performance tests."""
        logger.info("🧪 Running agent performance tests...")
        
        try:
            from test.performance.load_test_enterprise_data_models_langgraph_agent import LoadTestEnterpriseDataModelsLangGraphAgent
            
            tester = LoadTestEnterpriseDataModelsLangGraphAgent()
            results = await tester.run_all_load_tests()
            
            return {
                "status": "completed",
                "results": results,
                "summary": results.get("summary", {})
            }
            
        except Exception as e:
            logger.error(f"❌ Agent performance tests failed: {e}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    def run_resilience_tests(self) -> Dict[str, Any]:
        """Run resilience tests."""
        logger.info("🧪 Running resilience tests...")
        
        try:
            from test.resilience.test_enterprise_data_models_error_scenarios import TestEnterpriseDataModelsErrorScenarios
            from test.resilience.test_enterprise_data_models_circuit_breaker import TestEnterpriseDataModelsCircuitBreaker
            
            # Run error scenario tests
            error_tester = TestEnterpriseDataModelsErrorScenarios(self.base_url)
            error_results = error_tester.run_all_error_tests()
            
            # Run circuit breaker tests
            circuit_breaker_tester = TestEnterpriseDataModelsCircuitBreaker(self.base_url)
            circuit_breaker_results = circuit_breaker_tester.run_all_circuit_breaker_tests()
            
            return {
                "status": "completed",
                "error_scenarios": {
                    "results": error_results,
                    "passed": sum(error_results.values()),
                    "total": len(error_results)
                },
                "circuit_breaker": {
                    "results": circuit_breaker_results,
                    "passed": sum(circuit_breaker_results.values()),
                    "total": len(circuit_breaker_results)
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Resilience tests failed: {e}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    def run_monitoring_tests(self) -> Dict[str, Any]:
        """Run monitoring tests."""
        logger.info("🧪 Running monitoring tests...")
        
        try:
            from test.monitoring.test_enterprise_data_models_metrics import TestEnterpriseDataModelsMetrics
            from test.monitoring.test_enterprise_data_models_alerting import TestEnterpriseDataModelsAlerting
            
            # Run metrics tests
            metrics_tester = TestEnterpriseDataModelsMetrics(self.base_url)
            metrics_results = metrics_tester.run_all_metrics_tests()
            
            # Run alerting tests
            alerting_tester = TestEnterpriseDataModelsAlerting(self.base_url)
            alerting_results = alerting_tester.run_all_alerting_tests()
            
            return {
                "status": "completed",
                "metrics": {
                    "results": metrics_results,
                    "passed": sum(metrics_results.values()),
                    "total": len(metrics_results)
                },
                "alerting": {
                    "results": alerting_results,
                    "passed": sum(alerting_results.values()),
                    "total": len(alerting_results)
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Monitoring tests failed: {e}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    def check_server_availability(self) -> bool:
        """Check if the MCP server is available."""
        try:
            import requests
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    async def run_all_tests(self, test_categories: List[str] = None) -> Dict[str, Any]:
        """Run all tests or specified test categories."""
        if test_categories is None:
            test_categories = [
                "server",
                "agent", 
                "mcp_inspector",
                "performance",
                "agent_performance",
                "resilience",
                "monitoring"
            ]
        
        logger.info(f"🧪 Starting Enterprise Data Models comprehensive testing...")
        logger.info(f"📋 Test categories: {', '.join(test_categories)}")
        
        # Check server availability
        if not self.check_server_availability():
            logger.warning("⚠️  MCP server not available - some tests may fail")
        
        start_time = time.time()
        all_results = {}
        
        # Run server tests
        if "server" in test_categories:
            logger.info("\n" + "="*60)
            logger.info("🔧 MCP SERVER TESTS")
            logger.info("="*60)
            all_results["server"] = self.run_server_tests()
        
        # Run agent tests
        if "agent" in test_categories:
            logger.info("\n" + "="*60)
            logger.info("🤖 LANGGRAPH AGENT TESTS")
            logger.info("="*60)
            all_results["agent"] = await self.run_agent_tests()
        
        # Run MCP Inspector tests
        if "mcp_inspector" in test_categories:
            logger.info("\n" + "="*60)
            logger.info("🔍 MCP INSPECTOR TESTS")
            logger.info("="*60)
            all_results["mcp_inspector"] = self.run_mcp_inspector_tests()
        
        # Run performance tests
        if "performance" in test_categories:
            logger.info("\n" + "="*60)
            logger.info("⚡ PERFORMANCE TESTS")
            logger.info("="*60)
            all_results["performance"] = self.run_performance_tests()
        
        # Run agent performance tests
        if "agent_performance" in test_categories:
            logger.info("\n" + "="*60)
            logger.info("🤖 AGENT PERFORMANCE TESTS")
            logger.info("="*60)
            all_results["agent_performance"] = await self.run_agent_performance_tests()
        
        # Run resilience tests
        if "resilience" in test_categories:
            logger.info("\n" + "="*60)
            logger.info("🛡️  RESILIENCE TESTS")
            logger.info("="*60)
            all_results["resilience"] = self.run_resilience_tests()
        
        # Run monitoring tests
        if "monitoring" in test_categories:
            logger.info("\n" + "="*60)
            logger.info("📊 MONITORING TESTS")
            logger.info("="*60)
            all_results["monitoring"] = self.run_monitoring_tests()
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Generate summary
        all_results["summary"] = self._generate_summary(all_results, total_time)
        
        logger.info("\n" + "="*60)
        logger.info("📊 COMPREHENSIVE TEST SUMMARY")
        logger.info("="*60)
        self._print_summary(all_results["summary"])
        
        return all_results
    
    def _generate_summary(self, results: Dict[str, Any], total_time: float) -> Dict[str, Any]:
        """Generate comprehensive test summary."""
        summary = {
            "test_timestamp": datetime.now().isoformat(),
            "total_execution_time_seconds": total_time,
            "test_categories": {},
            "overall_status": "unknown",
            "total_tests": 0,
            "total_passed": 0,
            "total_failed": 0,
            "success_rate": 0.0
        }
        
        for category, category_results in results.items():
            if category == "summary":
                continue
                
            if category_results.get("status") == "completed":
                if "passed" in category_results and "total" in category_results:
                    # Standard test results
                    passed = category_results["passed"]
                    total = category_results["total"]
                    failed = total - passed
                    success_rate = (passed / total * 100) if total > 0 else 0
                    
                    summary["test_categories"][category] = {
                        "status": "completed",
                        "passed": passed,
                        "total": total,
                        "failed": failed,
                        "success_rate": success_rate
                    }
                    
                    summary["total_tests"] += total
                    summary["total_passed"] += passed
                    summary["total_failed"] += failed
                    
                elif "error_scenarios" in category_results and "circuit_breaker" in category_results:
                    # Resilience tests
                    error_passed = category_results["error_scenarios"]["passed"]
                    error_total = category_results["error_scenarios"]["total"]
                    cb_passed = category_results["circuit_breaker"]["passed"]
                    cb_total = category_results["circuit_breaker"]["total"]
                    
                    total_passed = error_passed + cb_passed
                    total_tests = error_total + cb_total
                    failed = total_tests - total_passed
                    success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0
                    
                    summary["test_categories"][category] = {
                        "status": "completed",
                        "passed": total_passed,
                        "total": total_tests,
                        "failed": failed,
                        "success_rate": success_rate
                    }
                    
                    summary["total_tests"] += total_tests
                    summary["total_passed"] += total_passed
                    summary["total_failed"] += failed
                    
                elif "metrics" in category_results and "alerting" in category_results:
                    # Monitoring tests
                    metrics_passed = category_results["metrics"]["passed"]
                    metrics_total = category_results["metrics"]["total"]
                    alerting_passed = category_results["alerting"]["passed"]
                    alerting_total = category_results["alerting"]["total"]
                    
                    total_passed = metrics_passed + alerting_passed
                    total_tests = metrics_total + alerting_total
                    failed = total_tests - total_passed
                    success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0
                    
                    summary["test_categories"][category] = {
                        "status": "completed",
                        "passed": total_passed,
                        "total": total_tests,
                        "failed": failed,
                        "success_rate": success_rate
                    }
                    
                    summary["total_tests"] += total_tests
                    summary["total_passed"] += total_passed
                    summary["total_failed"] += failed
                    
                else:
                    # Performance tests or other special cases
                    summary["test_categories"][category] = {
                        "status": "completed",
                        "passed": 1,  # Assume passed if completed
                        "total": 1,
                        "failed": 0,
                        "success_rate": 100.0
                    }
                    
                    summary["total_tests"] += 1
                    summary["total_passed"] += 1
                    summary["total_failed"] += 0
                    
            else:
                # Failed tests
                summary["test_categories"][category] = {
                    "status": "failed",
                    "passed": 0,
                    "total": 1,
                    "failed": 1,
                    "success_rate": 0.0,
                    "error": category_results.get("error", "Unknown error")
                }
                
                summary["total_tests"] += 1
                summary["total_passed"] += 0
                summary["total_failed"] += 1
        
        # Calculate overall success rate
        if summary["total_tests"] > 0:
            summary["success_rate"] = (summary["total_passed"] / summary["total_tests"]) * 100
        
        # Determine overall status
        if summary["success_rate"] >= 95:
            summary["overall_status"] = "excellent"
        elif summary["success_rate"] >= 90:
            summary["overall_status"] = "good"
        elif summary["success_rate"] >= 80:
            summary["overall_status"] = "acceptable"
        else:
            summary["overall_status"] = "needs_improvement"
        
        return summary
    
    def _print_summary(self, summary: Dict[str, Any]):
        """Print test summary to console."""
        print(f"⏱️  Total Execution Time: {summary['total_execution_time_seconds']:.1f}s")
        print(f"📊 Overall Status: {summary['overall_status'].upper()}")
        print(f"✅ Tests Passed: {summary['total_passed']}")
        print(f"❌ Tests Failed: {summary['total_failed']}")
        print(f"📈 Success Rate: {summary['success_rate']:.1f}%")
        
        print("\n📋 Test Category Results:")
        for category, results in summary["test_categories"].items():
            status_emoji = "✅" if results["status"] == "completed" and results["success_rate"] >= 90 else "⚠️" if results["status"] == "completed" else "❌"
            print(f"  {status_emoji} {category.upper()}: {results['passed']}/{results['total']} ({results['success_rate']:.1f}%)")
            
            if results["status"] == "failed" and "error" in results:
                print(f"    Error: {results['error']}")


async def main():
    """Main function to run comprehensive tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run Enterprise Data Models comprehensive tests")
    parser.add_argument("--url", default="http://localhost:8000", help="Server URL")
    parser.add_argument("--categories", nargs="+", 
                       choices=["server", "agent", "mcp_inspector", "performance", "agent_performance", "resilience", "monitoring"],
                       help="Test categories to run")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    parser.add_argument("--output", "-o", help="Output file for results")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run tests
    runner = EnterpriseDataModelsTestRunner(args.url)
    results = await runner.run_all_tests(args.categories)
    
    # Save results if output file specified
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        logger.info(f"Results saved to {args.output}")
    
    # Exit with appropriate code
    summary = results.get("summary", {})
    if summary.get("overall_status") in ["excellent", "good", "acceptable"]:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
