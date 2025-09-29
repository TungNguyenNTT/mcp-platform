# 🔧 Testing Troubleshooting Guide - MCP Platform

## 📋 **Overview**

This document provides comprehensive troubleshooting guidance for common testing issues in the MCP Platform testing framework.

## 🚨 **Common Testing Issues**

### **1. Test Execution Issues**

#### **Issue: Tests Not Running**
```bash
# Problem: uv run python test/run_tests.py returns error
# Error: ModuleNotFoundError: No module named 'pytest'
```

**Solution**:
```bash
# 1. Ensure dependencies are installed
uv sync

# 2. Verify pytest is available
uv run python -c "import pytest; print('pytest ready')"

# 3. Check Python path
uv run python -c "import sys; print(sys.path)"

# 4. Run with explicit path
PYTHONPATH=/path/to/project uv run python test/run_tests.py
```

#### **Issue: Import Errors**
```bash
# Problem: ImportError: cannot import name 'STANDARD_SERVER_CONFIGS'
# Error: ModuleNotFoundError: No module named 'test.shared.base_server'
```

**Solution**:
```bash
# 1. Check if base_server.py exists
ls -la test/shared/base_server.py

# 2. Verify PYTHONPATH includes project root
export PYTHONPATH=/path/to/mcp-platform:$PYTHONPATH

# 3. Run from project root
cd /path/to/mcp-platform
uv run python test/run_tests.py
```

#### **Issue: Coverage Not Working**
```bash
# Problem: --coverage flag not generating reports
# Error: No coverage data collected
```

**Solution**:
```bash
# 1. Install coverage dependencies
uv add pytest-cov

# 2. Run with explicit coverage paths
uv run pytest test/bases/ test/components/ --cov=components --cov=bases --cov-report=html

# 3. Check coverage configuration
cat pytest.ini
```

### **2. MCP Inspector Issues**

#### **Issue: MCP Inspector Cannot Connect**
```bash
# Problem: Connection refused to http://localhost:8000/mcp
# Error: Failed to connect to MCP server
```

**Solution**:
```bash
# 1. Start MCP server first
uv run python test/servers/product_intelligence/manual/start_server.py

# 2. Verify server is running
curl -H "Accept: text/event-stream" http://localhost:8000/health

# 3. Check port availability
netstat -an | grep 8000

# 4. Try different port if 8000 is busy
uv run python test/servers/product_intelligence/manual/start_server.py --port 8001
```

#### **Issue: Tools Not Discoverable**
```bash
# Problem: MCP Inspector shows no tools
# Error: Empty tools list
```

**Solution**:
```bash
# 1. Check server logs for errors
uv run python test/servers/product_intelligence/manual/start_server.py --verbose

# 2. Verify tool registration
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}'

# 3. Check tool implementation
grep -r "def " bases/mcp/product_intelligence/
```

#### **Issue: Tool Execution Fails**
```bash
# Problem: Tool calls return errors
# Error: Tool execution failed
```

**Solution**:
```bash
# 1. Check tool parameters
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "get_product_details", "arguments": {"product_id": "TEST-123"}}}'

# 2. Verify tool implementation
cat bases/mcp/product_intelligence/core.py

# 3. Check error logs
uv run python test/servers/product_intelligence/manual/start_server.py --debug
```

### **3. LangGraph Agent Issues**

#### **Issue: LangGraph Dev Server Won't Start**
```bash
# Problem: langgraph dev command fails
# Error: Command not found: langgraph
```

**Solution**:
```bash
# 1. Install LangGraph
uv add langgraph

# 2. Verify installation
uv run langgraph --version

# 3. Set OpenAI API key
export OPENAI_API_KEY="your-api-key"

# 4. Start dev server
uv run langgraph dev --no-browser
```

#### **Issue: Agent Cannot Access MCP Tools**
```bash
# Problem: Agent shows no available tools
# Error: No tools found
```

**Solution**:
```bash
# 1. Verify MCP server is running
curl http://localhost:8000/health

# 2. Check agent configuration
cat test/integration/langgraph_agent/product_intelligence_langgraph/core.py

# 3. Verify tool loading
uv run python test/integration/langgraph_agent/product_intelligence_langgraph/core.py
```

#### **Issue: Agent Responses Are Empty**
```bash
# Problem: Agent returns empty or generic responses
# Error: No meaningful output
```

**Solution**:
```bash
# 1. Check OpenAI API key
echo $OPENAI_API_KEY

# 2. Verify agent prompt
grep -r "prompt" test/integration/langgraph_agent/

# 3. Test with simple query
uv run python test/integration/langgraph_agent/test_agent.py
```

### **4. Integration Testing Issues**

#### **Issue: Integration Tests Timeout**
```bash
# Problem: Integration tests hang or timeout
# Error: Test timeout exceeded
```

**Solution**:
```bash
# 1. Check server startup time
time uv run python test/servers/product_intelligence/manual/start_server.py

# 2. Increase timeout in test configuration
export TEST_TIMEOUT=60

# 3. Run tests with verbose output
uv run python test/integration/mcp_inspector/test_mcp_inspector.py --verbose
```

#### **Issue: Database Connection Fails**
```bash
# Problem: Database connection errors in tests
# Error: Connection refused to database
```

**Solution**:
```bash
# 1. Check database service
docker ps | grep postgres

# 2. Start database if needed
docker-compose -f development/kafka/docker-compose.yml up -d postgres

# 3. Verify connection string
cat test/test.env
```

#### **Issue: External Service Unavailable**
```bash
# Problem: External API calls fail
# Error: Connection timeout to external service
```

**Solution**:
```bash
# 1. Check network connectivity
ping api.external-service.com

# 2. Use mock services for testing
export USE_MOCK_SERVICES=true

# 3. Check service configuration
grep -r "api.external-service.com" test/
```

### **5. Performance Testing Issues**

#### **Issue: Performance Tests Fail**
```bash
# Problem: Performance tests don't meet requirements
# Error: Response time exceeds 100ms
```

**Solution**:
```bash
# 1. Check system resources
top -p $(pgrep -f start_server)

# 2. Optimize server configuration
cat bases/mcp/product_intelligence/core.py

# 3. Run performance tests with monitoring
uv run python test/run_tests.py performance --monitor
```

#### **Issue: Memory Usage Too High**
```bash
# Problem: Memory usage exceeds 512MB
# Error: Out of memory
```

**Solution**:
```bash
# 1. Monitor memory usage
ps aux | grep python | grep start_server

# 2. Check for memory leaks
uv run python test/run_tests.py performance --memory-check

# 3. Optimize memory usage
grep -r "memory" bases/mcp/product_intelligence/
```

### **6. Security Testing Issues**

#### **Issue: Security Tests Fail**
```bash
# Problem: Security tests detect vulnerabilities
# Error: SQL injection vulnerability detected
```

**Solution**:
```bash
# 1. Review input validation
grep -r "input" bases/mcp/product_intelligence/

# 2. Check parameter sanitization
grep -r "sanitize" components/mcp/product_intelligence/

# 3. Update security tests
uv run python test/run_tests.py security --update
```

#### **Issue: Authentication Tests Fail**
```bash
# Problem: Authentication mechanism not working
# Error: Authentication failed
```

**Solution**:
```bash
# 1. Check authentication configuration
grep -r "auth" bases/mcp/product_intelligence/

# 2. Verify token validation
grep -r "token" components/mcp/product_intelligence/

# 3. Test authentication manually
curl -H "Authorization: Bearer test-token" http://localhost:8000/mcp
```

## 🔍 **Debugging Techniques**

### **1. Enable Verbose Logging**
```bash
# Run tests with verbose output
uv run python test/run_tests.py --verbose

# Enable debug logging
export LOG_LEVEL=DEBUG
uv run python test/servers/product_intelligence/manual/start_server.py
```

### **2. Check System Resources**
```bash
# Monitor CPU usage
top -p $(pgrep -f start_server)

# Monitor memory usage
ps aux | grep python | grep start_server

# Check disk space
df -h

# Check network connections
netstat -an | grep 8000
```

### **3. Validate Dependencies**
```bash
# Check Python dependencies
uv run python -c "import pytest, langgraph, fastapi; print('All dependencies available')"

# Check system dependencies
which curl
which npx
which docker
```

### **4. Test Individual Components**
```bash
# Test individual tools
uv run python -c "from bases.mcp.product_intelligence.core import get_product_details; print(get_product_details('TEST-123'))"

# Test server startup
uv run python test/servers/product_intelligence/manual/start_server.py --test-only

# Test agent initialization
uv run python test/integration/langgraph_agent/product_intelligence_langgraph/core.py --test-only
```

## 📚 **Common Error Messages and Solutions**

### **Import Errors**
```bash
# Error: ModuleNotFoundError: No module named 'X'
# Solution: Check PYTHONPATH and install missing dependencies
export PYTHONPATH=/path/to/mcp-platform:$PYTHONPATH
uv add missing-package
```

### **Connection Errors**
```bash
# Error: Connection refused
# Solution: Start required services and check ports
uv run python test/servers/product_intelligence/manual/start_server.py
netstat -an | grep 8000
```

### **Timeout Errors**
```bash
# Error: Test timeout exceeded
# Solution: Increase timeout or optimize test performance
export TEST_TIMEOUT=120
uv run python test/run_tests.py --timeout=120
```

### **Permission Errors**
```bash
# Error: Permission denied
# Solution: Check file permissions and user access
chmod +x test/run_tests.py
ls -la test/run_tests.py
```

## 🆘 **Getting Help**

### **1. Check Documentation**
- **Testing Guide**: `docs/testing/COMPREHENSIVE_TESTING_GUIDE.md`
- **Manual Testing**: `docs/testing/COMPREHENSIVE_MANUAL_TESTING_STANDARDS.md`
- **Examples**: `docs/testing/MANUAL_TESTING_EXAMPLES.md`

### **2. Review Logs**
```bash
# Check test logs
tail -f test.log

# Check server logs
uv run python test/servers/product_intelligence/manual/start_server.py --log-file=server.log

# Check system logs
journalctl -u mcp-platform
```

### **3. Run Diagnostic Commands**
```bash
# System diagnostics
uv run python test/run_tests.py --diagnose

# Server diagnostics
uv run python test/servers/product_intelligence/manual/start_server.py --diagnose

# Agent diagnostics
uv run python test/integration/langgraph_agent/test_agent.py --diagnose
```

### **4. Contact Support**
- **Testing Team**: [team-email]
- **Documentation Issues**: [docs-email]
- **Tool Support**: [tools-email]
- **Emergency Support**: [emergency-email]

## 🎯 **Prevention Strategies**

### **1. Regular Maintenance**
- Update dependencies monthly
- Review test coverage quarterly
- Optimize test performance regularly
- Update documentation with changes

### **2. Monitoring and Alerting**
- Set up test execution monitoring
- Configure performance alerts
- Monitor test coverage trends
- Track test failure patterns

### **3. Best Practices**
- Write tests before code (TDD)
- Keep tests simple and focused
- Use meaningful test names
- Document complex test scenarios
- Regular test maintenance

---

**Remember**: Troubleshooting is a skill that improves with practice. Keep detailed logs, document solutions, and share knowledge with the team! 🔧
