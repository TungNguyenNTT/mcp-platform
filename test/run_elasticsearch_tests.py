#!/usr/bin/env python3
"""
Elasticsearch MCP Server Test Runner

Comprehensive test runner for all Elasticsearch MCP Server tests.
"""

import asyncio
import sys
import argparse
import logging
from pathlib import Path
from typing import List, Dict, Any

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from test.performance.load_test_elasticsearch_server import ElasticsearchLoadTester
from test.resilience.test_elasticsearch_error_scenarios import ElasticsearchResilienceTester
from test.monitoring.test_elasticsearch_metrics import ElasticsearchMonitoringTester

logger = logging.getLogger(__name__)


class ElasticsearchTestRunner:
    """Comprehensive test runner for Elasticsearch MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize test runner."""
        self.base_url = base_url
        self.results = {}
    
    async def run_unit_tests(self) -> Dict[str, Any]:
        """Run unit tests."""
        logger.info("Running unit tests...")
        
        try:
            import subprocess
            result = subprocess.run([
                sys.executable, "-m", "pytest",
                "test/bases/mcp/elasticsearch/",
                "test/components/mcp/elasticsearch/",
                "-v", "--tb=short"
            ], capture_output=True, text=True, cwd=project_root)
            
            return {
                "status": "PASS" if result.returncode == 0 else "FAIL",
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except Exception as e:
            return {
                "status": "FAIL",
                "error": str(e)
            }
    
    async def run_integration_tests(self) -> Dict[str, Any]:
        """Run integration tests."""
        logger.info("Running integration tests...")
        
        try:
            import subprocess
            result = subprocess.run([
                sys.executable, "-m", "pytest",
                "test/integration/langgraph_agent/test_elasticsearch_agent.py",
                "test/integration/mcp_inspector/test_elasticsearch_inspector.py",
                "-v", "--tb=short"
            ], capture_output=True, text=True, cwd=project_root)
            
            return {
                "status": "PASS" if result.returncode == 0 else "FAIL",
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except Exception as e:
            return {
                "status": "FAIL",
                "error": str(e)
            }
    
    async def run_performance_tests(self) -> Dict[str, Any]:
        """Run performance tests."""
        logger.info("Running performance tests...")
        
        try:
            tester = ElasticsearchLoadTester(self.base_url)
            results = await tester.run_comprehensive_load_test()
            
            # Determine overall status based on success rate
            overall_success_rate = results["summary"]["overall_success_rate"]
            status = "PASS" if overall_success_rate >= 90 else "FAIL"
            
            return {
                "status": status,
                "results": results,
                "success_rate": overall_success_rate
            }
        except Exception as e:
            return {
                "status": "FAIL",
                "error": str(e)
            }
    
    async def run_resilience_tests(self) -> Dict[str, Any]:
        """Run resilience tests."""
        logger.info("Running resilience tests...")
        
        try:
            tester = ElasticsearchResilienceTester(self.base_url)
            results = await tester.run_comprehensive_resilience_test()
            
            # Determine overall status based on success rate
            success_rate = results["success_rate"]
            status = "PASS" if success_rate >= 80 else "FAIL"
            
            return {
                "status": status,
                "results": results,
                "success_rate": success_rate
            }
        except Exception as e:
            return {
                "status": "FAIL",
                "error": str(e)
            }
    
    async def run_monitoring_tests(self) -> Dict[str, Any]:
        """Run monitoring tests."""
        logger.info("Running monitoring tests...")
        
        try:
            tester = ElasticsearchMonitoringTester(self.base_url)
            results = await tester.run_comprehensive_monitoring_test()
            
            # Determine overall status based on success rate
            success_rate = results["success_rate"]
            status = "PASS" if success_rate >= 80 else "FAIL"
            
            return {
                "status": status,
                "results": results,
                "success_rate": success_rate
            }
        except Exception as e:
            return {
                "status": "FAIL",
                "error": str(e)
            }
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """Run all test suites."""
        logger.info("Starting comprehensive test suite for Elasticsearch MCP Server")
        
        test_results = {}
        
        # Run unit tests
        test_results["unit_tests"] = await self.run_unit_tests()
        
        # Run integration tests
        test_results["integration_tests"] = await self.run_integration_tests()
        
        # Run performance tests
        test_results["performance_tests"] = await self.run_performance_tests()
        
        # Run resilience tests
        test_results["resilience_tests"] = await self.run_resilience_tests()
        
        # Run monitoring tests
        test_results["monitoring_tests"] = await self.run_monitoring_tests()
        
        # Generate overall summary
        overall_status = self._generate_overall_status(test_results)
        test_results["overall"] = overall_status
        
        return test_results
    
    def _generate_overall_status(self, test_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate overall test status."""
        passed_tests = 0
        total_tests = 0
        
        for test_name, result in test_results.items():
            if test_name == "overall":
                continue
            
            total_tests += 1
            if result["status"] == "PASS":
                passed_tests += 1
        
        overall_success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        overall_status = "PASS" if overall_success_rate >= 80 else "FAIL"
        
        return {
            "status": overall_status,
            "passed_tests": passed_tests,
            "total_tests": total_tests,
            "success_rate": overall_success_rate,
            "grade": self._calculate_grade(overall_success_rate)
        }
    
    def _calculate_grade(self, success_rate: float) -> str:
        """Calculate overall grade based on success rate."""
        if success_rate >= 95:
            return "A+"
        elif success_rate >= 90:
            return "A"
        elif success_rate >= 80:
            return "B"
        elif success_rate >= 70:
            return "C"
        else:
            return "D"
    
    def print_results(self, results: Dict[str, Any]):
        """Print test results in a formatted way."""
        print("\n" + "="*80)
        print("ELASTICSEARCH MCP SERVER COMPREHENSIVE TEST RESULTS")
        print("="*80)
        
        # Print individual test results
        for test_name, result in results.items():
            if test_name == "overall":
                continue
            
            status_icon = "✅" if result["status"] == "PASS" else "❌"
            print(f"\n{status_icon} {test_name.upper().replace('_', ' ')}: {result['status']}")
            
            if "success_rate" in result:
                print(f"   Success Rate: {result['success_rate']:.1f}%")
            
            if "error" in result:
                print(f"   Error: {result['error']}")
        
        # Print overall summary
        overall = results["overall"]
        print(f"\n" + "="*80)
        print(f"OVERALL SUMMARY")
        print(f"="*80)
        print(f"Status: {overall['status']}")
        print(f"Tests Passed: {overall['passed_tests']}/{overall['total_tests']}")
        print(f"Success Rate: {overall['success_rate']:.1f}%")
        print(f"Grade: {overall['grade']}")
        
        if overall['status'] == "PASS":
            print(f"\n🎉 All tests passed! Elasticsearch MCP Server is ready for production.")
        else:
            print(f"\n⚠️  Some tests failed. Please review the results above.")
        
        print("="*80)


async def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Run Elasticsearch MCP Server tests")
    parser.add_argument("--url", default="http://localhost:8000", help="Base URL for MCP server")
    parser.add_argument("--tests", nargs="+", choices=[
        "unit", "integration", "performance", "resilience", "monitoring", "all"
    ], default=["all"], help="Test suites to run")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Configure logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    runner = ElasticsearchTestRunner(args.url)
    
    try:
        if "all" in args.tests:
            results = await runner.run_all_tests()
        else:
            results = {}
            
            if "unit" in args.tests:
                results["unit_tests"] = await runner.run_unit_tests()
            
            if "integration" in args.tests:
                results["integration_tests"] = await runner.run_integration_tests()
            
            if "performance" in args.tests:
                results["performance_tests"] = await runner.run_performance_tests()
            
            if "resilience" in args.tests:
                results["resilience_tests"] = await runner.run_resilience_tests()
            
            if "monitoring" in args.tests:
                results["monitoring_tests"] = await runner.run_monitoring_tests()
            
            # Generate overall status
            overall_status = runner._generate_overall_status(results)
            results["overall"] = overall_status
        
        runner.print_results(results)
        
        # Return appropriate exit code
        return 0 if results["overall"]["status"] == "PASS" else 1
        
    except Exception as e:
        logger.error(f"Test runner failed: {e}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
