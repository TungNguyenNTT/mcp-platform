#!/usr/bin/env python3
"""
Test runner for Integration Servers MCP Server
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print(f"{'='*60}")
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ {description} failed")
        print(f"Error: {result.stderr}")
        return False
    else:
        print(f"✅ {description} passed")
        if result.stdout:
            print(f"Output: {result.stdout}")
        return True

def main():
    """Run all tests for the Integration Servers MCP Server."""
    print("🚀 Starting Integration Servers MCP Server Tests")
    
    # Get the project root directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Test commands
    tests = [
        ("python -m pytest test/ -v --tb=short", "Unit Tests"),
        ("python -m pytest test/ --cov=bases --cov=components --cov-report=term-missing", "Coverage Tests"),
        ("python -m black --check bases/ components/ test/", "Code Formatting Check"),
        ("python -m isort --check-only bases/ components/ test/", "Import Sorting Check"),
        ("python -m ruff check bases/ components/ test/", "Linting Check"),
        ("python -m mypy bases/ components/", "Type Checking"),
    ]
    
    # Run tests
    passed = 0
    total = len(tests)
    
    for command, description in tests:
        if run_command(command, description):
            passed += 1
        else:
            print(f"\n❌ Test failed: {description}")
            print("Stopping test execution due to failure.")
            break
    
    # Summary
    print(f"\n{'='*60}")
    print(f"Test Summary: {passed}/{total} test suites passed")
    print(f"{'='*60}")
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("💥 Some tests failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
