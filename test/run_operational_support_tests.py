#!/usr/bin/env python3
"""
Test runner for Operational Support MCP Server
Runs all tests related to the operational support functionality.
"""

import sys
import subprocess
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def run_tests():
    """Run all operational support tests."""
    print("🚀 Running Operational Support MCP Server Tests")
    print("=" * 50)
    
    # Test directories
    test_dirs = [
        "test/bases/mcp/operational_support/",
        "test/components/mcp/operational_support/"
    ]
    
    # Run tests for each directory
    for test_dir in test_dirs:
        if os.path.exists(test_dir):
            print(f"\n📁 Running tests in {test_dir}")
            print("-" * 30)
            
            try:
                # Run pytest with coverage
                result = subprocess.run([
                    "python", "-m", "pytest",
                    test_dir,
                    "-v",
                    "--tb=short",
                    "--cov=bases.mcp.operational_support",
                    "--cov=components.mcp.operational_support",
                    "--cov-report=term-missing",
                    "--cov-report=html:htmlcov/operational_support",
                    "--cov-fail-under=90"
                ], cwd=project_root, check=True)
                
                print(f"✅ Tests in {test_dir} passed successfully")
                
            except subprocess.CalledProcessError as e:
                print(f"❌ Tests in {test_dir} failed with exit code {e.returncode}")
                return False
        else:
            print(f"⚠️  Test directory {test_dir} not found, skipping...")
    
    print("\n🎉 All Operational Support tests completed successfully!")
    return True

def run_integration_tests():
    """Run integration tests for operational support."""
    print("\n🔗 Running Integration Tests")
    print("=" * 30)
    
    try:
        result = subprocess.run([
            "python", "-m", "pytest",
            "test/integration/",
            "-k", "operational_support",
            "-v",
            "--tb=short"
        ], cwd=project_root, check=True)
        
        print("✅ Integration tests passed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Integration tests failed with exit code {e.returncode}")
        return False

def run_performance_tests():
    """Run performance tests for operational support."""
    print("\n⚡ Running Performance Tests")
    print("=" * 30)
    
    try:
        result = subprocess.run([
            "python", "-m", "pytest",
            "test/performance/",
            "-k", "operational_support",
            "-v",
            "--tb=short"
        ], cwd=project_root, check=True)
        
        print("✅ Performance tests passed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Performance tests failed with exit code {e.returncode}")
        return False

def check_linting():
    """Check code quality with linting tools."""
    print("\n🔍 Running Code Quality Checks")
    print("=" * 35)
    
    # Check with ruff
    try:
        result = subprocess.run([
            "python", "-m", "ruff",
            "bases/mcp/operational_support/",
            "components/mcp/operational_support/",
            "test/bases/mcp/operational_support/",
            "test/components/mcp/operational_support/"
        ], cwd=project_root, check=True)
        
        print("✅ Ruff linting passed")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Ruff linting failed with exit code {e.returncode}")
        return False
    
    # Check with mypy
    try:
        result = subprocess.run([
            "python", "-m", "mypy",
            "bases/mcp/operational_support/",
            "components/mcp/operational_support/"
        ], cwd=project_root, check=True)
        
        print("✅ MyPy type checking passed")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ MyPy type checking failed with exit code {e.returncode}")
        return False
    
    return True

def main():
    """Main test runner function."""
    print("🧪 Operational Support MCP Server Test Suite")
    print("=" * 50)
    
    success = True
    
    # Run unit tests
    if not run_tests():
        success = False
    
    # Run integration tests
    if not run_integration_tests():
        success = False
    
    # Run performance tests
    if not run_performance_tests():
        success = False
    
    # Check code quality
    if not check_linting():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 All tests and checks passed successfully!")
        print("📊 Coverage report available at: htmlcov/operational_support/index.html")
        return 0
    else:
        print("❌ Some tests or checks failed. Please review the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
