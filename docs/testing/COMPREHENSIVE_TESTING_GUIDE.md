# 🧪 Comprehensive Testing Guide - MCP Platform

## 📋 **Complete Testing Documentation**

This is the **single, comprehensive testing guide** for the MCP Platform that consolidates all testing standards, practices, examples, and procedures into one unified document.

## 🎯 **Quick Navigation**

### **For New Users** 🆕
- [Getting Started](#-getting-started) - Quick start guide
- [Testing Overview](#-testing-overview) - Understanding testing in MCP Platform
- [Quick Commands](#-quick-commands) - Essential testing commands

### **For Developers** 👨‍💻
- [Unit Testing](#-unit-testing) - Component and base testing
- [Integration Testing](#-integration-testing) - Server and cross-component testing
- [Development Workflow](#-development-workflow) - Testing during development

### **For QA Engineers** 🔍
- [Manual Testing](#-manual-testing) - Human-driven testing methods
- [End-to-End Testing](#-end-to-end-testing) - Complete workflow testing
- [Quality Assurance](#-quality-assurance) - Quality gates and standards

### **For Technical Leads** 👨‍💼
- [Testing Standards](#-testing-standards) - Comprehensive testing requirements
- [Performance Testing](#-performance-testing) - Load and scalability testing
- [Security Testing](#-security-testing) - Security validation and testing

## 🚀 **Getting Started**

### **Prerequisites**
```bash
# Install dependencies
uv sync

# Verify installation
uv run python -c "import pytest; print('pytest ready')"
uv run python -c "import langgraph; print('LangGraph ready')"
```

### **Quick Test Run**
```bash
# Run all tests
uv run python test/run_tests.py

# Run specific test types
uv run python test/run_tests.py unit --coverage
uv run python test/run_tests.py integration
uv run python test/run_tests.py servers
uv run python test/run_tests.py manual
```

## 🏗️ **Testing Overview**

### **Testing Architecture**
The MCP Platform follows a comprehensive testing pyramid with multiple testing levels:

```
🔺 Manual Testing (Human Validation)
├── MCP Inspector Testing (100% tool coverage)
├── LangGraph Agent Testing (80% workflow coverage)
├── Direct API Testing (100% endpoint coverage)
└── Multi-Server Testing (70% integration coverage)

🔺 End-to-End Testing (Complete Workflows)
├── User Journey Testing
├── Multi-Server Workflow Testing
├── Real Data Flow Testing
└── Performance Under Load Testing

🔺 Integration Testing (Component Interactions)
├── MCP Server Integration
├── LangGraph Agent Integration
├── Cross-Server Communication
└── External Service Integration

🔻 Unit Testing (Individual Components)
├── Business Logic Testing (95%+ coverage)
├── MCP Server Testing (95%+ coverage)
├── Component Testing (95%+ coverage)
└── Base Testing (95%+ coverage)
```

### **Testing Principles**
1. **Test Early, Test Often**: Tests written alongside code development
2. **Test Everything**: All code paths, edge cases, and error conditions
3. **Test Automatically**: All tests automatable and run in CI/CD
4. **Test Reliably**: Tests stable, repeatable, and maintainable
5. **Test Comprehensively**: Cover all testing levels from unit to E2E

## 🔬 **Unit Testing**

### **Coverage Requirements** ✅ **95%+ Coverage Required**
- **Purpose**: Test individual components and functions in isolation
- **Scope**: All business logic, data models, and utility functions
- **Execution Time**: < 1 second per test, < 5 minutes total
- **Framework**: pytest with async support
- **Location**: `test/bases/mcp/{server_name}/` and `test/components/mcp/{server_name}/`

### **Unit Test Structure**
```python
# Example unit test structure
class TestProductIntelligenceCore:
    async def test_get_product_details_success(self):
        """Test successful product details retrieval."""
        # Arrange
        product_id = "TEST-123"
        expected_result = {"id": product_id, "name": "Test Product"}
        
        # Act
        result = await get_product_details(product_id)
        
        # Assert
        assert result == expected_result
    
    async def test_get_product_details_not_found(self):
        """Test product not found error handling."""
        # Arrange
        product_id = "NONEXISTENT-123"
        
        # Act & Assert
        with pytest.raises(ProductNotFoundError):
            await get_product_details(product_id)
```

### **Unit Test Commands**
```bash
# Run unit tests
uv run pytest test/bases/ test/components/ -v --cov

# Run specific component tests
uv run pytest test/components/mcp/product_intelligence/ -v

# Run with coverage report
uv run pytest test/bases/ test/components/ --cov --cov-report=html
```

## 🔗 **Integration Testing**

### **Coverage Requirements** ✅ **80%+ Coverage Required**
- **Purpose**: Test component interactions and external integrations
- **Scope**: Database connections, API integrations, service communications
- **Execution Time**: < 10 seconds per test, < 15 minutes total
- **Framework**: Custom async test framework
- **Location**: `test/servers/{server_name}/`

### **Integration Test Types**

#### **MCP Server Integration**
```python
# Example MCP server integration test
async def test_mcp_server_integration():
    """Test MCP server with real HTTP requests."""
    async with mcp_server_context(port=8000) as server:
        # Test server startup
        assert server.is_running()
        
        # Test tool discovery
        tools = await server.list_tools()
        assert len(tools) > 0
        
        # Test tool execution
        result = await server.call_tool("get_product_details", {"product_id": "TEST-123"})
        assert result is not None
```

#### **LangGraph Agent Integration**
```python
# Example LangGraph agent integration test
async def test_langgraph_agent_integration():
    """Test LangGraph agent with MCP server."""
    async with mcp_server_context(port=8000) as server:
        # Create agent
        agent = create_product_intelligence_agent()
        
        # Test agent initialization
        assert agent is not None
        
        # Test tool loading
        tools = await agent.get_tools()
        assert len(tools) > 0
        
        # Test agent response
        response = await agent.chat("Get product details for TEST-123")
        assert "product" in response.lower()
```

### **Integration Test Commands**
```bash
# Run integration tests
uv run python test/run_tests.py integration

# Run specific server tests
uv run python test/servers/product_intelligence/server_test.py

# Run multi-server tests
uv run python test/servers/multi_server/test_all_servers.py
```

## 🧪 **Manual Testing**

### **MCP Inspector Testing** 🔍 **100% Tool Coverage Required**

#### **Setup and Usage**
```bash
# Start MCP server
uv run python test/servers/product_intelligence/manual/start_server.py

# Launch MCP Inspector
npx @modelcontextprotocol/inspector

# Configuration
- Transport: Streamable HTTP
- URL: http://localhost:8000/mcp
- Headers: Accept: text/event-stream
```

#### **Testing Scenarios**
- **Tool Discovery**: Verify all tools are discoverable and documented
- **Tool Execution**: Test each tool with various input parameters
- **Error Handling**: Test error scenarios and edge cases
- **Protocol Compliance**: Verify MCP protocol adherence

### **LangGraph Agent Testing** 🧠 **80% Workflow Coverage Required**

#### **Setup and Usage**
```bash
# Start MCP server
uv run python test/servers/product_intelligence/manual/start_server.py

# Start LangGraph Dev Server
export OPENAI_API_KEY="your-api-key"
uv run langgraph dev --no-browser

# Access LangSmith Studio
# https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

#### **Testing Scenarios**
- **Conversational Testing**: Natural language interactions with the agent
- **Workflow Testing**: Multi-step business processes
- **Tool Integration**: Verify agent properly uses MCP tools
- **Business Intelligence**: Test business analysis and recommendations

### **Direct API Testing** 🔌 **100% Endpoint Coverage Required**

#### **HTTP Endpoint Testing**
```bash
# Health check
curl -H "Accept: text/event-stream" http://localhost:8000/health

# MCP protocol test
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}'

# Tool execution test
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "get_product_details", "arguments": {"product_id": "TEST-123"}}}'
```

### **Multi-Server Testing** 🌐 **70% Integration Coverage Required**

#### **Cross-Server Communication**
```bash
# Start all servers
uv run python test/manual/scripts/start_all_servers.py

# Test cross-server workflows
uv run python test/servers/multi_server/test_all_servers.py
```

## 🏁 **End-to-End Testing**

### **Coverage Requirements** ✅ **70%+ Coverage Required**
- **Purpose**: Test complete user workflows and business processes
- **Scope**: Full system testing with real data and services
- **Execution Time**: < 60 seconds per test, < 30 minutes total
- **Framework**: Custom E2E test framework
- **Location**: `test/integration/end_to_end/scenarios/`

### **E2E Test Scenarios**

#### **Complete Product Analysis Workflow**
```python
async def test_complete_product_analysis_workflow():
    """Test complete product analysis from start to finish."""
    # 1. Start all required servers
    async with multi_server_context() as servers:
        # 2. Execute product analysis workflow
        result = await execute_product_analysis_workflow(
            product_id="LAPTOP-DELL-XPS13",
            analysis_type="comprehensive"
        )
        
        # 3. Verify results across all systems
        assert result["product_details"] is not None
        assert result["performance_analysis"] is not None
        assert result["market_opportunities"] is not None
        assert result["investment_recommendation"] is not None
        
        # 4. Test error scenarios and recovery
        error_result = await execute_product_analysis_workflow(
            product_id="INVALID-ID",
            analysis_type="comprehensive"
        )
        assert "error" in error_result
```

#### **Multi-Server Data Flow**
```python
async def test_multi_server_data_flow():
    """Test data flow between multiple MCP servers."""
    # 1. Start multiple servers
    async with multi_server_context() as servers:
        # 2. Execute cross-server operations
        result = await execute_cross_server_workflow(
            source_server="product_intelligence",
            target_server="greet_api",
            data={"product_id": "TEST-123"}
        )
        
        # 3. Verify data consistency
        assert result["source_data"] == result["target_data"]
        
        # 4. Test failure scenarios
        error_result = await execute_cross_server_workflow(
            source_server="product_intelligence",
            target_server="nonexistent_server",
            data={"product_id": "TEST-123"}
        )
        assert "error" in error_result
```

## ⚡ **Performance Testing**

### **Coverage Requirements** ✅ **100% of Critical Paths Required**
- **Purpose**: Test system performance under various loads
- **Scope**: Response times, memory usage, concurrent users, scalability
- **Execution Time**: Variable based on test type
- **Framework**: Custom performance testing framework
- **Location**: `test/performance/`

### **Performance Test Types**

#### **Load Testing**
```python
async def test_concurrent_users():
    """Test system under concurrent user load."""
    # Test with 100 concurrent users
    concurrent_users = 100
    test_duration = 60  # seconds
    
    results = await run_load_test(
        concurrent_users=concurrent_users,
        duration=test_duration,
        endpoint="http://localhost:8000/mcp"
    )
    
    # Verify performance metrics
    assert results["avg_response_time"] < 100  # ms
    assert results["error_rate"] < 0.01  # 1%
    assert results["throughput"] > 1000  # requests/second
```

#### **Memory Testing**
```python
async def test_memory_usage():
    """Test memory usage under various loads."""
    # Test memory usage over time
    memory_usage = await monitor_memory_usage(
        duration=300,  # 5 minutes
        operations_per_second=10
    )
    
    # Verify memory usage
    assert memory_usage["peak_memory"] < 512  # MB
    assert memory_usage["memory_growth"] < 0.1  # 10% growth
    assert memory_usage["memory_leaks"] == 0
```

### **Performance Test Commands**
```bash
# Run performance tests
uv run python test/run_tests.py performance

# Run specific performance tests
uv run python test/performance/load_testing.py
uv run python test/performance/memory_testing.py
```

## 🔒 **Security Testing**

### **Coverage Requirements** ✅ **100% of Security-Critical Functions Required**
- **Purpose**: Test security vulnerabilities and validation
- **Scope**: Authentication, authorization, input validation, vulnerability testing
- **Execution Time**: Variable based on test type
- **Framework**: Custom security testing framework
- **Location**: `test/security/`

### **Security Test Types**

#### **Input Validation Testing**
```python
async def test_sql_injection_prevention():
    """Test SQL injection prevention."""
    malicious_input = "'; DROP TABLE products; --"
    
    result = await test_input_validation(
        endpoint="http://localhost:8000/mcp",
        tool="get_product_details",
        input_data={"product_id": malicious_input}
    )
    
    # Verify input is properly sanitized
    assert "error" in result
    assert "sql" not in result["error"].lower()
    assert "injection" not in result["error"].lower()
```

#### **Authentication Testing**
```python
async def test_authentication_required():
    """Test that authentication is required for protected endpoints."""
    # Test without authentication
    result = await make_request(
        endpoint="http://localhost:8000/protected",
        headers={}
    )
    
    # Verify authentication is required
    assert result["status_code"] == 401
    assert "unauthorized" in result["error"].lower()
```

### **Security Test Commands**
```bash
# Run security tests
uv run python test/run_tests.py security

# Run specific security tests
uv run python test/security/input_validation.py
uv run python test/security/authentication.py
```

## 🎯 **Testing Standards**

### **Coverage Targets**
- **Unit Tests**: 95%+ coverage for all business logic and components
- **Integration Tests**: 80%+ coverage for all MCP server integrations
- **E2E Tests**: 70%+ coverage for all user journeys and workflows
- **Performance Tests**: 100% coverage for all critical performance paths
- **Security Tests**: 100% coverage for all security-critical functions

### **Quality Gates**
- **Test Execution Time**: Unit tests < 5 minutes, Integration tests < 15 minutes, E2E tests < 30 minutes
- **Test Reliability**: 99%+ pass rate for all test suites
- **Test Coverage**: 90%+ overall coverage across all testing levels
- **Performance**: < 100ms response time for critical operations under normal load

### **Testing Tools and Frameworks**
- **Unit Testing**: pytest with async support
- **Integration Testing**: Custom async test framework
- **Manual Testing**: MCP Inspector, LangGraph Dev Server, Direct API testing
- **Performance Testing**: Custom load testing framework
- **Security Testing**: Custom security testing framework

## 🔧 **Development Workflow**

### **Pre-Development Setup**
1. **Testing Framework Setup**: Ensure proper testing directory structure
2. **Testing Templates**: Copy and customize testing templates
3. **Testing Configuration**: Set up testing configuration files
4. **Coverage Targets**: Define testing coverage requirements

### **During Development**
1. **Write Tests First**: Follow TDD approach when possible
2. **Run Tests Frequently**: Run tests after each significant change
3. **Maintain Coverage**: Ensure coverage targets are met
4. **Fix Failing Tests**: Address test failures immediately

### **Before Commit**
1. **Run All Tests**: Ensure all tests pass
2. **Check Coverage**: Verify coverage targets are met
3. **Run Performance Tests**: Ensure performance requirements are met
4. **Run Security Tests**: Verify security requirements are met

### **CI/CD Integration**
1. **Automated Testing**: All tests run automatically in CI/CD
2. **Coverage Reporting**: Coverage reports generated and tracked
3. **Performance Monitoring**: Performance metrics monitored and tracked
4. **Security Scanning**: Security tests run automatically

## 📊 **Testing Commands Reference**

### **Master Test Runner**
```bash
# Run all tests
uv run python test/run_tests.py

# Run specific test types
uv run python test/run_tests.py unit --coverage
uv run python test/run_tests.py integration
uv run python test/run_tests.py servers
uv run python test/run_tests.py e2e
uv run python test/run_tests.py performance
uv run python test/run_tests.py security
uv run python test/run_tests.py manual

# Run with options
uv run python test/run_tests.py unit --coverage --verbose
uv run python test/run_tests.py integration --server product_intelligence
```

### **Individual Test Commands**
```bash
# Unit tests
uv run pytest test/bases/ test/components/ -v --cov

# Integration tests
uv run python test/integration/mcp_inspector/test_mcp_inspector.py
uv run python test/integration/langgraph_agent/test_agent.py

# Server-specific tests
uv run python test/servers/product_intelligence/server_test.py
uv run python test/servers/multi_server/test_all_servers.py

# Manual testing
uv run python test/servers/product_intelligence/manual/start_server.py
npx @modelcontextprotocol/inspector
uv run langgraph dev --no-browser
```

## 🎉 **Success Criteria**

### **Testing Success Indicators**
- **All Tests Pass**: 100% of tests pass consistently
- **Coverage Targets Met**: All coverage targets achieved
- **Performance Requirements Met**: All performance requirements satisfied
- **Security Requirements Met**: All security requirements satisfied
- **Quality Gates Passed**: All quality gates successfully passed

### **Continuous Improvement**
- **Regular Test Updates**: Tests updated with code changes
- **Coverage Monitoring**: Coverage trends monitored and improved
- **Performance Optimization**: Performance continuously optimized
- **Security Hardening**: Security continuously improved

---

## 📞 **Support and Resources**

### **Documentation**
- **This Guide**: Complete testing documentation
- **Test Templates**: `test/templates/` directory
- **Examples**: `test/examples/` directory
- **Configuration**: `test/config/` directory

### **Tools and Commands**
- **Test Runner**: `uv run python test/run_tests.py`
- **MCP Inspector**: `npx @modelcontextprotocol/inspector`
- **LangGraph Dev**: `uv run langgraph dev --no-browser`
- **pytest**: `uv run pytest test/bases/ test/components/`

### **Quick Links**
- **Main Testing Guide**: [`TESTING.md`](../../TESTING.md)
- **Test Hub**: [`test/README.md`](../../test/README.md)
- **Server Guides**: [`test/manual/guides/`](../../test/manual/guides/)

---

## 🎯 **Complete Testing Coverage**

This comprehensive testing guide covers all aspects of testing in the MCP Platform:

✅ **Unit Testing** - Component and base testing  
✅ **Integration Testing** - Server and cross-component testing  
✅ **Manual Testing** - Human-driven testing methods  
✅ **End-to-End Testing** - Complete workflow testing  
✅ **Performance Testing** - Load and scalability testing  
✅ **Security Testing** - Security validation and testing  
✅ **Quality Assurance** - Quality gates and standards  
✅ **Development Workflow** - Testing during development  
✅ **CI/CD Integration** - Automated testing pipeline  

**The MCP Platform now has comprehensive, unified testing documentation that provides everything needed for successful testing!** 🎯
