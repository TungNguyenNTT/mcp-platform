#!/usr/bin/env python3
"""
🧪 MCP Platform - Enhanced Master Test Runner
Centralized test execution for multiple independent MCP servers following Polylith architecture.
"""

import argparse
import asyncio
import subprocess
import sys
import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables from test.env if it exists
test_env_path = Path(__file__).parent / "test.env"
if test_env_path.exists():
    load_dotenv(test_env_path)
else:
    # Load from .env if test.env doesn't exist
    env_path = project_root / ".env"
    if env_path.exists():
        load_dotenv(env_path)

from test.shared.base_server import STANDARD_SERVER_CONFIGS

class TestRunner:
    """Master test runner for the MCP Platform."""
    
    def __init__(self):
        self.project_root = project_root
        self.test_root = self.project_root / "test"
    
    def run_pytest(self, paths: List[str], coverage: bool = False, verbose: bool = False) -> int:
        """Run pytest on specified paths."""
        # Use the virtual environment python directly
        import sys
        python_executable = sys.executable
        
        # Build the command as a shell command to ensure environment variables are passed
        cmd_parts = [python_executable, "-m", "pytest"]
        
        # Add the project root to Python path using -p flag
        cmd_parts.extend(["-p", "no:warnings", "--import-mode=importlib"])
        
        if coverage:
            cmd_parts.extend(["--cov=components", "--cov=bases", "--cov-report=html", "--cov-report=xml"])
        
        if verbose:
            cmd_parts.append("-v")
        
        cmd_parts.extend(paths)
        
        # Create shell command with PYTHONPATH
        shell_cmd = f"PYTHONPATH={self.project_root} {' '.join(cmd_parts)}"
        
        print(f"🧪 Running pytest: {shell_cmd}")
        print(f"🔧 PYTHONPATH set to: {self.project_root}")
        
        result = subprocess.run(shell_cmd, cwd=self.project_root, shell=True)
        return result.returncode
    
    def run_unit_tests(self, verbose: bool = False, coverage: bool = False) -> int:
        """Run all unit tests (bases and components)."""
        print("🔬 Running Unit Tests")
        print("=" * 50)
        
        paths = [
            str(self.test_root / "bases"),
            str(self.test_root / "components")
        ]
        
        return self.run_pytest(paths, coverage=coverage, verbose=verbose)
    
    async def run_integration_tests(self, test_type: Optional[str] = None) -> int:
        """Run integration tests."""
        print("🔗 Running Integration Tests")
        print("=" * 50)
        
        integration_dir = self.test_root / "integration"
        
        if test_type:
            test_path = integration_dir / test_type
            if not test_path.exists():
                print(f"❌ Integration test type '{test_type}' not found")
                return 1
            
            print(f"Running {test_type} integration tests...")
            return await self._run_integration_test(test_path)
        
        # Run all integration tests
        total_failures = 0
        for test_dir in integration_dir.iterdir():
            if test_dir.is_dir() and not test_dir.name.startswith('.'):
                print(f"\n🔧 Running {test_dir.name} integration tests...")
                result = await self._run_integration_test(test_dir)
                total_failures += result
        
        return total_failures
    
    async def _run_integration_test(self, test_path: Path) -> int:
        """Run a specific integration test."""
        try:
            if test_path.name == "mcp_inspector":
                # Run MCP Inspector tests
                test_file = test_path / "test_mcp_inspector.py"
                if test_file.exists():
                    result = subprocess.run(
                        ["uv", "run", "python", str(test_file)],
                        cwd=self.project_root
                    )
                    return result.returncode
            
            elif test_path.name == "langgraph_agent":
                # Run LangGraph agent tests
                agent_test = test_path / "product_intelligence_langgraph" / "core.py"
                if agent_test.exists():
                    result = subprocess.run(
                        ["uv", "run", "python", str(agent_test)],
                        cwd=self.project_root
                    )
                    return result.returncode
            
            elif test_path.name == "end_to_end":
                # Run E2E tests (placeholder for future)
                print(f"E2E tests not implemented yet in {test_path}")
                return 0
            
            print(f"⚠️  No test runner found for {test_path.name}")
            return 0
            
        except Exception as e:
            print(f"❌ Error running integration test {test_path.name}: {e}")
            return 1
    
    def run_manual_tests(self) -> int:
        """Show manual testing options."""
        print("🎯 Manual Testing Options")
        print("=" * 50)
        
        manual_dir = self.test_root / "manual"
        
        print("📚 Available Guides:")
        guides_dir = manual_dir / "guides"
        if guides_dir.exists():
            for guide in guides_dir.glob("*.md"):
                print(f"   📖 {guide.name}")
        
        print("\n🛠️  Available Scripts:")
        scripts_dir = manual_dir / "scripts"
        if scripts_dir.exists():
            for script in scripts_dir.glob("*.py"):
                print(f"   🔧 uv run python {script.relative_to(self.project_root)}")
        
        print("\n🔍 MCP Inspector Testing:")
        print("   1. Start MCP Server:")
        print("      uv run python test/servers/product_intelligence/manual/start_server.py")
        print("   2. Launch MCP Inspector:")
        print("      npx @modelcontextprotocol/inspector")
        print("   3. Connect to: http://localhost:8000/mcp")
        print("   4. Test all tools individually")
        
        print("\n🧠 LangGraph Agent Testing:")
        print("   1. Start MCP Server:")
        print("      uv run python test/servers/product_intelligence/manual/start_server.py")
        print("   2. Start LangGraph Dev Server:")
        print("      export OPENAI_API_KEY='your-key'")
        print("      uv run langgraph dev --no-browser")
        print("   3. Open LangSmith Studio:")
        print("      https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024")
        print("   4. Test conversational scenarios")
        
        print("\n🔌 Direct API Testing:")
        print("   1. Start MCP Server:")
        print("      uv run python test/servers/product_intelligence/manual/start_server.py")
        print("   2. Test HTTP endpoints:")
        print("      curl -H 'Accept: text/event-stream' http://localhost:8000/health")
        print("      curl -H 'Accept: text/event-stream' http://localhost:8000/mcp")
        print("   3. Test tool execution:")
        print("      curl -X POST http://localhost:8000/mcp -H 'Content-Type: application/json' -d '{...}'")
        
        print("\n🌐 Multi-Server Testing:")
        print("   1. Start all servers:")
        print("      uv run python test/manual/scripts/start_all_servers.py")
        print("   2. Test cross-server communication:")
        print("      uv run python test/servers/multi_server/test_all_servers.py")
        print("   3. Test service discovery and load balancing")
        
        print("\n📊 Performance Testing:")
        print("   1. Start MCP Server:")
        print("      uv run python test/servers/product_intelligence/manual/start_server.py")
        print("   2. Run performance tests:")
        print("      uv run python test/run_tests.py performance")
        print("   3. Monitor response times and memory usage")
        
        print("\n🔒 Security Testing:")
        print("   1. Start MCP Server:")
        print("      uv run python test/servers/product_intelligence/manual/start_server.py")
        print("   2. Run security tests:")
        print("      uv run python test/run_tests.py security")
        print("   3. Test input validation and authentication")
        
        return 0
    
    def run_all_tests(self, verbose: bool = False, coverage: bool = False) -> int:
        """Run all automated tests."""
        print("🚀 Running All Tests")
        print("=" * 50)
        
        # Run unit tests
        unit_result = self.run_unit_tests(verbose=verbose, coverage=coverage)
        
        # Run integration tests
        integration_result = asyncio.run(self.run_integration_tests())
        
        total_failures = unit_result + integration_result
        
        print(f"\n📊 Test Summary:")
        print(f"   Unit Tests: {'✅ PASS' if unit_result == 0 else '❌ FAIL'}")
        print(f"   Integration Tests: {'✅ PASS' if integration_result == 0 else '❌ FAIL'}")
        print(f"   Overall: {'✅ ALL TESTS PASSED' if total_failures == 0 else f'❌ {total_failures} TEST(S) FAILED'}")
        
        return total_failures
    
    def run_server_tests(self, server_name: Optional[str] = None) -> int:
        """Run tests for specific MCP server(s)."""
        if server_name:
            print(f"🖥️  Testing {server_name} MCP Server")
            print("=" * 50)
            
            if server_name not in STANDARD_SERVER_CONFIGS:
                print(f"❌ Unknown server: {server_name}")
                print(f"Available servers: {list(STANDARD_SERVER_CONFIGS.keys())}")
                return 1
            
            # Run specific server test
            server_test_path = self.test_root / "servers" / server_name / "server_test.py"
            if server_test_path.exists():
                result = subprocess.run(
                    ["uv", "run", "python", str(server_test_path)],
                    cwd=self.project_root
                )
                return result.returncode
            else:
                print(f"⚠️  No server test found at {server_test_path}")
                return 1
        else:
            print("🌐 Testing All MCP Servers")
            print("=" * 50)
            
            # Run multi-server test
            multi_server_test = self.test_root / "servers" / "multi_server" / "test_all_servers.py"
            if multi_server_test.exists():
                result = subprocess.run(
                    ["uv", "run", "python", str(multi_server_test)],
                    cwd=self.project_root
                )
                return result.returncode
            else:
                print(f"⚠️  Multi-server test not found at {multi_server_test}")
                return 1
    
    def list_servers(self) -> int:
        """List all available MCP servers."""
        print("🖥️  Available MCP Servers")
        print("=" * 50)
        
        for name, config in STANDARD_SERVER_CONFIGS.items():
            server_test_path = self.test_root / "servers" / name / "server_test.py"
            test_available = "✅" if server_test_path.exists() else "❌"
            
            print(f"   {test_available} {name:<20} (Port {config.port})")
            print(f"      🌐 URL: {config.base_url}")
            print(f"      🔧 Module: {config.base_module}")
            
            # Show available test types
            server_dir = self.test_root / "servers" / name
            if server_dir.exists():
                test_types = []
                for test_type in ["unit", "integration", "manual"]:
                    test_type_dir = server_dir / test_type
                    if test_type_dir.exists() and any(test_type_dir.iterdir()):
                        test_types.append(test_type)
                
                if test_types:
                    print(f"      📋 Tests: {', '.join(test_types)}")
            
            print()
        
        print(f"📊 Total: {len(STANDARD_SERVER_CONFIGS)} MCP servers")
        return 0

def main():
    """Main entry point for the test runner."""
    parser = argparse.ArgumentParser(description="MCP Platform Test Runner")
    parser.add_argument("test_type", nargs="?", default="all", 
                       choices=["all", "unit", "integration", "manual", "servers", "list-servers"],
                       help="Type of tests to run")
    parser.add_argument("--integration-type", 
                       choices=["mcp_inspector", "langgraph_agent", "end_to_end"],
                       help="Specific integration test type")
    parser.add_argument("--verbose", "-v", action="store_true", 
                       help="Verbose output")
    parser.add_argument("--coverage", "-c", action="store_true", 
                       help="Generate coverage report")
    parser.add_argument("--server", "-s", 
                       help="Specific MCP server to test (use with 'servers' test type)")
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    try:
        if args.test_type == "unit":
            result = runner.run_unit_tests(verbose=args.verbose, coverage=args.coverage)
        elif args.test_type == "integration":
            result = asyncio.run(runner.run_integration_tests(args.integration_type))
        elif args.test_type == "manual":
            result = runner.run_manual_tests()
        elif args.test_type == "servers":
            result = runner.run_server_tests(args.server)
        elif args.test_type == "list-servers":
            result = runner.list_servers()
        else:  # all
            result = runner.run_all_tests(verbose=args.verbose, coverage=args.coverage)
        
        sys.exit(result)
        
    except KeyboardInterrupt:
        print("\n⚠️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()