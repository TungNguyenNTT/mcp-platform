# 🧪 MCP Platform Testing Hub

This directory contains all testing infrastructure for the MCP Platform following Polylith architecture principles.

## 📖 **Unified Testing Documentation**

For comprehensive testing documentation, see:

- **📚 Master Guide**: [`docs/testing/UNIFIED_TESTING_DOCUMENTATION.md`](../docs/testing/UNIFIED_TESTING_DOCUMENTATION.md)
- **🎯 Testing Standards**: [`docs/testing/COMPREHENSIVE_TESTING_STANDARDS.md`](../docs/testing/COMPREHENSIVE_TESTING_STANDARDS.md)
- **✅ Development Checklist**: [`docs/testing/MCP_DEVELOPMENT_TESTING_CHECKLIST.md`](../docs/testing/MCP_DEVELOPMENT_TESTING_CHECKLIST.md)
- **🧪 Manual Testing**: [`docs/testing/COMPREHENSIVE_MANUAL_TESTING_STANDARDS.md`](../docs/testing/COMPREHENSIVE_MANUAL_TESTING_STANDARDS.md)
- **📚 Examples**: [`docs/testing/MANUAL_TESTING_EXAMPLES.md`](../docs/testing/MANUAL_TESTING_EXAMPLES.md)

## 📁 Structure

### `/test/` - Centralized Testing Hub
```
test/
├── integration/               # 🔗 Integration & System Tests
│   ├── mcp_inspector/        # 🔍 MCP Inspector Testing
│   ├── langgraph_agent/      # 🧠 LangGraph Agent Testing
│   └── end_to_end/           # 🏁 Full System Tests
├── manual/                   # 🎯 Manual Testing
│   ├── scripts/              # 🛠️ Testing Scripts
│   └── guides/               # 📚 Testing Documentation
├── bases/                    # 🧪 Base Component Tests (pytest)
├── components/               # 🔧 Component Tests (pytest)
├── fixtures/                 # 📦 Shared Test Data & Utilities
└── README.md                 # 📖 This file
```

## 🎯 Testing Types

### 1. **Unit Tests** (pytest)
- **Location**: `test/bases/` and `test/components/`
- **Purpose**: Test individual components and bases in isolation
- **Run**: `uv run pytest test/bases/ test/components/`

### 2. **Integration Tests**
- **Location**: `test/integration/`
- **Purpose**: Test component interactions and system integration
- **Run**: `uv run python test/integration/[test_type]/`

### 3. **Manual Testing**
- **Location**: `test/manual/`
- **Purpose**: Interactive testing with real tools and environments
- **Run**: Execute scripts in `test/manual/scripts/`

## 🚀 Quick Start

### Run All Unit Tests
```bash
uv run pytest test/bases/ test/components/ -v --cov
```

### MCP Inspector Testing
```bash
# Start the MCP server
uv run python test/manual/scripts/start_mcp_server.py

# Run MCP Inspector tests
uv run python test/integration/mcp_inspector/test_mcp_inspector.py
```

### LangGraph Agent Testing
```bash
# Local testing
uv run python test/integration/langgraph_agent/product_intelligence_langgraph/core.py

# LangGraph dev server
uv run langgraph dev --no-browser
```

## 📋 Testing Guidelines

### Following Polylith Principles
1. **Centralized Testing**: All tests in `/test/` directory
2. **Component Isolation**: Unit tests for each component/base
3. **Integration Focus**: System-level tests for interactions
4. **Deployment Separation**: `/projects/` contains only deployment artifacts

### Test Organization
- **Unit Tests**: Fast, isolated, no external dependencies
- **Integration Tests**: Test component interactions, may require servers
- **Manual Tests**: Interactive testing for complex scenarios
- **E2E Tests**: Full system testing with real data and services

## 🔧 Test Utilities

### Shared Fixtures (`test/fixtures/`)
- Mock data and test utilities
- Database and service mocks
- Common test configuration

### Test Scripts (`test/manual/scripts/`)
- Server startup scripts
- Environment setup utilities
- Interactive test runners

## 📊 Coverage & Quality

- **Target Coverage**: 90%+ for components and bases
- **Test Categories**: Unit (fast), Integration (medium), E2E (slow)
- **CI/CD Integration**: All tests must pass before deployment

## 🎯 Best Practices

1. **Test Naming**: Clear, descriptive test names
2. **Test Independence**: Each test should run independently
3. **Mock External**: Mock external services and databases
4. **Performance**: Keep unit tests under 1 second each
5. **Documentation**: Document complex test scenarios

This centralized testing structure ensures maintainable, scalable testing while following Polylith architecture principles.