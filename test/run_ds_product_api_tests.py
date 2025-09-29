#!/usr/bin/env python3
"""
DS Product API MCP Server Test Runner
Comprehensive test runner for all DS Product API MCP server tests.
"""

import asyncio
import subprocess
import sys
import time
import logging
from pathlib import Path
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DSProductAPITestRunner:
    """Test runner for DS Product API MCP server."""
    
    def __init__(self):
        """Initialize test runner."""
        self.project_root = Path(__file__).parent.parent
        self.test_results = {}
        self.start_time = time.time()
    
    def run_command(self, command: List[str], description: str) -> Dict[str, Any]:
        """Run a command and return results."""
        logger.info(f"Running: {description}")
        logger.info(f"Command: {' '.join(command)}")
        
        start_time = time.time()
        
        try:
            result = subprocess.run(
                command,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            return {
                "success": result.returncode == 0,
                "duration": duration,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            end_time = time.time()
            duration = end_time - start_time
            
            return {
                "success": False,
                "duration": duration,
                "stdout": "",
                "stderr": "Command timed out after 5 minutes",
                "returncode": -1
            }
        except Exception as e:
            end_time = time.time()
            duration = end_time - start_time
            
            return {
                "success": False,
                "duration": duration,
                "stdout": "",
                "stderr": str(e),
                "returncode": -1
            }
    
    def run_unit_tests(self) -> Dict[str, Any]:
        """Run unit tests."""
        logger.info("Running unit tests...")
        
        command = [
            "uv", "run", "pytest",
            "test/bases/mcp/ds_product_api/",
            "test/components/mcp/ds_product_api/",
            "-v",
            "--tb=short"
        ]
        
        return self.run_command(command, "Unit Tests")
    
    def run_integration_tests(self) -> Dict[str, Any]:
        """Run integration tests."""
        logger.info("Running integration tests...")
        
        command = [
            "uv", "run", "pytest",
            "test/integration/langgraph_agent/test_ds_product_api_agent.py",
            "-v",
            "--tb=short"
        ]
        
        return self.run_command(command, "Integration Tests")
    
    def run_performance_tests(self) -> Dict[str, Any]:
        """Run performance tests."""
        logger.info("Running performance tests...")
        
        command = [
            "uv", "run", "python",
            "test/performance/load_test_ds_product_api_server.py"
        ]
        
        return self.run_command(command, "Performance Tests")
    
    def run_coverage_tests(self) -> Dict[str, Any]:
        """Run tests with coverage."""
        logger.info("Running coverage tests...")
        
        command = [
            "uv", "run", "pytest",
            "test/bases/mcp/ds_product_api/",
            "test/components/mcp/ds_product_api/",
            "--cov=bases.mcp.ds_product_api",
            "--cov=components.mcp.ds_product_api",
            "--cov-report=html",
            "--cov-report=term-missing",
            "--cov-fail-under=90",
            "-v"
        ]
        
        return self.run_command(command, "Coverage Tests")
    
    def run_linting_tests(self) -> Dict[str, Any]:
        """Run linting tests."""
        logger.info("Running linting tests...")
        
        commands = [
            (["uv", "run", "black", "--check", "bases/mcp/ds_product_api/", "components/mcp/ds_product_api/"], "Black Formatting"),
            (["uv", "run", "isort", "--check-only", "bases/mcp/ds_product_api/", "components/mcp/ds_product_api/"], "Import Sorting"),
            (["uv", "run", "flake8", "bases/mcp/ds_product_api/", "components/mcp/ds_product_api/"], "Flake8 Linting"),
            (["uv", "run", "mypy", "bases/mcp/ds_product_api/", "components/mcp/ds_product_api/"], "Type Checking")
        ]
        
        results = {}
        for command, description in commands:
            results[description] = self.run_command(command, description)
        
        return results
    
    def run_security_tests(self) -> Dict[str, Any]:
        """Run security tests."""
        logger.info("Running security tests...")
        
        commands = [
            (["uv", "run", "bandit", "-r", "bases/mcp/ds_product_api/", "components/mcp/ds_product_api/"], "Bandit Security"),
            (["uv", "run", "safety", "check"], "Safety Check")
        ]
        
        results = {}
        for command, description in commands:
            results[description] = self.run_command(command, description)
        
        return results
    
    def check_server_health(self) -> Dict[str, Any]:
        """Check if MCP server is running."""
        logger.info("Checking server health...")
        
        try:
            import aiohttp
            import asyncio
            
            async def health_check():
                async with aiohttp.ClientSession() as session:
                    try:
                        async with session.get("http://localhost:8000/health", timeout=5) as response:
                            if response.status == 200:
                                data = await response.json()
                                return {"success": True, "data": data}
                            else:
                                return {"success": False, "status": response.status}
                    except Exception as e:
                        return {"success": False, "error": str(e)}
            
            result = asyncio.run(health_check())
            return result
            
        except ImportError:
            return {"success": False, "error": "aiohttp not available"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all tests."""
        logger.info("Starting comprehensive test suite for DS Product API MCP Server")
        
        # Check server health first
        health_result = self.check_server_health()
        self.test_results["server_health"] = health_result
        
        if not health_result["success"]:
            logger.warning("Server health check failed, some tests may not work properly")
        
        # Run all test categories
        test_categories = [
            ("unit_tests", self.run_unit_tests),
            ("integration_tests", self.run_integration_tests),
            ("coverage_tests", self.run_coverage_tests),
            ("linting_tests", self.run_linting_tests),
            ("security_tests", self.run_security_tests),
            ("performance_tests", self.run_performance_tests)
        ]
        
        for category_name, test_function in test_categories:
            logger.info(f"Running {category_name}...")
            try:
                result = test_function()
                self.test_results[category_name] = result
            except Exception as e:
                logger.error(f"Failed to run {category_name}: {e}")
                self.test_results[category_name] = {
                    "success": False,
                    "error": str(e)
                }
        
        return self.test_results
    
    def generate_report(self) -> str:
        """Generate test report."""
        total_duration = time.time() - self.start_time
        
        report = []
        report.append("=" * 80)
        report.append("DS Product API MCP Server Test Report")
        report.append("=" * 80)
        report.append(f"Total Duration: {total_duration:.2f} seconds")
        report.append("")
        
        # Server health
        if "server_health" in self.test_results:
            health = self.test_results["server_health"]
            report.append("Server Health:")
            report.append(f"  Status: {'✅ Healthy' if health['success'] else '❌ Unhealthy'}")
            if not health["success"]:
                report.append(f"  Error: {health.get('error', 'Unknown error')}")
            report.append("")
        
        # Test results
        for category, result in self.test_results.items():
            if category == "server_health":
                continue
            
            report.append(f"{category.replace('_', ' ').title()}:")
            
            if isinstance(result, dict) and "success" in result:
                # Single test result
                status = "✅ PASS" if result["success"] else "❌ FAIL"
                report.append(f"  Status: {status}")
                report.append(f"  Duration: {result.get('duration', 0):.2f}s")
                
                if not result["success"] and result.get("stderr"):
                    report.append(f"  Error: {result['stderr'][:200]}...")
            elif isinstance(result, dict):
                # Multiple test results (like linting)
                all_passed = all(r.get("success", False) for r in result.values())
                status = "✅ PASS" if all_passed else "❌ FAIL"
                report.append(f"  Overall Status: {status}")
                
                for test_name, test_result in result.items():
                    test_status = "✅" if test_result.get("success", False) else "❌"
                    report.append(f"    {test_name}: {test_status}")
            else:
                report.append(f"  Status: Unknown")
            
            report.append("")
        
        # Summary
        report.append("Summary:")
        report.append("-" * 40)
        
        total_tests = len([k for k in self.test_results.keys() if k != "server_health"])
        passed_tests = 0
        
        for category, result in self.test_results.items():
            if category == "server_health":
                continue
            
            if isinstance(result, dict) and "success" in result:
                if result["success"]:
                    passed_tests += 1
            elif isinstance(result, dict):
                if all(r.get("success", False) for r in result.values()):
                    passed_tests += 1
        
        report.append(f"Tests Passed: {passed_tests}/{total_tests}")
        report.append(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if passed_tests == total_tests:
            report.append("🎉 All tests passed!")
        else:
            report.append("⚠️  Some tests failed. Check the details above.")
        
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)

def main():
    """Main function."""
    runner = DSProductAPITestRunner()
    
    try:
        # Run all tests
        results = runner.run_all_tests()
        
        # Generate and print report
        report = runner.generate_report()
        print(report)
        
        # Save results to file
        import json
        with open("ds_product_api_test_results.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info("Test results saved to ds_product_api_test_results.json")
        
        # Exit with appropriate code
        total_tests = len([k for k in results.keys() if k != "server_health"])
        passed_tests = 0
        
        for category, result in results.items():
            if category == "server_health":
                continue
            
            if isinstance(result, dict) and "success" in result:
                if result["success"]:
                    passed_tests += 1
            elif isinstance(result, dict):
                if all(r.get("success", False) for r in result.values()):
                    passed_tests += 1
        
        if passed_tests == total_tests:
            sys.exit(0)  # Success
        else:
            sys.exit(1)  # Failure
            
    except KeyboardInterrupt:
        logger.info("Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Test runner failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
