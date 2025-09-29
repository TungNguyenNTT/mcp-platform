# 🧪 Workflow Orchestration LangGraph Testing Guide

## 📋 **Overview**

This comprehensive guide provides detailed instructions for testing the Workflow Orchestration MCP Server with LangGraph integration, including setup, testing methods, and troubleshooting.

## 🚀 **Quick Start**

### **Prerequisites**
- Python 3.11+
- OpenAI API key
- UV package manager
- Node.js (for MCP Inspector)

### **1. Start Workflow Orchestration MCP Server**
```bash
# Terminal 1: Start the MCP server
uv run python test/servers/workflow_orchestration/manual/start_server.py
```

### **2. Start LangGraph Dev Server**
```bash
# Terminal 2: Start LangGraph dev server
export OPENAI_API_KEY="your-api-key"
uv run langgraph dev --no-browser
```

### **3. Access LangSmith Studio**
Open your browser and go to:
```
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

## 🧪 **Testing Methods**

### **Method 1: LangSmith Studio (Recommended)**

#### **Setup**
1. Ensure both servers are running
2. Open LangSmith Studio
3. Look for the "workflow_orchestration_agent" graph
4. Start a new conversation

#### **Test Scenarios**

##### **1. Workflow Creation and Execution**
```
Create a new product management workflow for inventory updates and execute it with sample data for electronics category.
```

**Expected Response:**
- Workflow creation confirmation
- Execution details with performance metrics
- Success/failure status

##### **2. Complex Workflow Orchestration**
```
Set up a complete order processing workflow with dependencies on inventory check, payment processing, and fulfillment, then execute it for a high-priority order.
```

**Expected Response:**
- Workflow definition with dependencies
- Execution orchestration details
- Performance metrics and timing

##### **3. Workflow Monitoring and Debugging**
```
Monitor the execution of workflow 'ORDER-PROCESSING-001' and debug any issues, providing recommendations for optimization.
```

**Expected Response:**
- Real-time execution status
- Performance metrics and alerts
- Debugging insights and recommendations

##### **4. Dependency Management**
```
Create a workflow that depends on data synchronization and customer validation workflows, then resolve all dependencies and execute.
```

**Expected Response:**
- Dependency graph visualization
- Resolution status for each dependency
- Execution results

##### **5. Workflow Analytics and Performance**
```
Analyze the performance of all workflows over the last 7 days and provide insights on optimization opportunities and bottlenecks.
```

**Expected Response:**
- Performance analytics and trends
- Bottleneck identification
- Optimization recommendations

##### **6. System Health Check**
```
Check the current system health status of the Workflow Orchestration server and provide performance recommendations.
```

**Expected Response:**
- System health status
- Service availability
- Performance metrics and recommendations

### **Method 2: MCP Inspector**

#### **Setup**
1. Ensure Workflow Orchestration MCP Server is running
2. Install MCP Inspector: `npm install -g @modelcontextprotocol/inspector`
3. Start MCP Inspector: `npx @modelcontextprotocol/inspector`

#### **Configuration**
- **Transport**: Streamable HTTP
- **URL**: `http://localhost:8000/mcp`
- **Click**: Connect

#### **Available Tools (10 total)**
- `create_workflow` - Create and configure new workflows
- `execute_workflow` - Execute workflows with orchestration
- `manage_workflow_dependencies` - Manage workflow dependencies
- `monitor_workflow_execution` - Real-time monitoring
- `debug_workflow_issues` - Debugging and issue resolution
- `query_workflow_data` - Advanced querying
- `update_workflow_config` - Configuration management
- `sync_workflow_metrics` - Metrics synchronization
- `process_workflow_analytics` - Analytics processing
- `get_workflow_health` - System health status

#### **Test Each Tool**
1. Select a tool from the list
2. Fill in required parameters
3. Click "Call Tool"
4. Verify response format and content

### **Method 3: Direct API Testing**

#### **Test Health Endpoint**
```bash
curl -X POST http://localhost:8000/mcp/tools/get_workflow_health \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'
```

#### **Test Workflow Creation**
```bash
curl -X POST http://localhost:8000/mcp/tools/create_workflow \
  -H "Content-Type: application/json" \
  -d '{
    "arguments": {
      "workflow_name": "test_workflow",
      "workflow_type": "product_management",
      "workflow_description": "Test workflow for manual testing",
      "workflow_config": {"steps": ["validate", "process", "notify"]}
    }
  }'
```

#### **Test Workflow Execution**
```bash
curl -X POST http://localhost:8000/mcp/tools/execute_workflow \
  -H "Content-Type: application/json" \
  -d '{
    "arguments": {
      "workflow_id": "test-workflow-123",
      "execution_data": {"test": "data"},
      "priority": 1
    }
  }'
```

## 📊 **Test Categories**

### **Category 1: Workflow Creation**
- Basic workflow creation
- Workflow with Temporal integration
- Workflow with Kestra integration
- Workflow with custom configuration
- Workflow validation and error handling

### **Category 2: Workflow Execution**
- Simple workflow execution
- Complex multi-step workflow execution
- Workflow execution with dependencies
- Workflow execution with error handling
- Workflow execution performance testing

### **Category 3: Dependency Management**
- Sequential dependency creation
- Parallel dependency management
- Conditional dependency handling
- Data dependency resolution
- Time-based dependency management
- Cycle detection and prevention

### **Category 4: Workflow Monitoring**
- Real-time execution monitoring
- Performance metrics collection
- Alert generation and management
- Resource usage monitoring
- Execution history tracking

### **Category 5: Workflow Debugging**
- Issue identification and analysis
- Root cause investigation
- Performance bottleneck detection
- Optimization recommendations
- Error pattern analysis

### **Category 6: Analytics and Reporting**
- Execution performance analytics
- Dependency resolution analytics
- Schedule performance analytics
- Error analysis and patterns
- Business intelligence insights

### **Category 7: System Health and Monitoring**
- Service health checks
- Performance metrics monitoring
- Resource utilization tracking
- Alert threshold testing
- System status reporting

### **Category 8: Integration Testing**
- Temporal workflow engine integration
- Kestra workflow engine integration
- Database connectivity testing
- Cache performance testing
- External service integration

## 🚨 **Troubleshooting Guide**

### **Common Issues and Solutions**

#### **1. "Graph not found" in LangGraph**
**Problem**: LangGraph can't find the workflow orchestration agent graph.

**Solutions**:
- Ensure LangGraph dev server is running: `uv run langgraph dev --no-browser`
- Check for "Registering graph with id 'workflow_orchestration_agent'" in logs
- Restart LangGraph dev server
- Verify the graph is properly registered

**Debug Commands**:
```bash
# Check LangGraph server status
curl http://127.0.0.1:2024/health

# Check server logs
uv run langgraph dev --no-browser  # Monitor console output
```

#### **2. "MCP tools failing"**
**Problem**: MCP tools are not responding or failing.

**Solutions**:
- Confirm Workflow Orchestration MCP Server is running on port 8000
- Check server logs for errors
- Verify MCP endpoint is accessible
- Restart the MCP server

**Debug Commands**:
```bash
# Test MCP server directly
curl -H "Accept: text/event-stream" http://localhost:8000/mcp

# Test specific tool
curl -X POST http://localhost:8000/mcp/tools/get_workflow_health \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'
```

#### **3. "OpenAI API errors"**
**Problem**: OpenAI API calls are failing.

**Solutions**:
- Verify API key is set: `echo $OPENAI_API_KEY`
- Check API key has proper permissions
- Ensure sufficient API credits
- Verify network connectivity

**Debug Commands**:
```bash
# Check API key
echo $OPENAI_API_KEY

# Test API connectivity
curl -H "Authorization: Bearer $OPENAI_API_KEY" \
  https://api.openai.com/v1/models
```

#### **4. "Temporal/Kestra connection errors"**
**Problem**: External workflow engines are not accessible.

**Solutions**:
- Workflow Orchestration works with mock data by default
- External workflow engine errors won't prevent basic testing
- Check if Temporal/Kestra services are running
- Verify connection configuration

**Debug Commands**:
```bash
# Test Temporal connection (if running)
curl http://localhost:7233/health

# Test Kestra connection (if running)
curl http://localhost:8080/health
```

#### **5. "Workflow execution timeouts"**
**Problem**: Workflow executions are timing out.

**Solutions**:
- Check workflow complexity
- Increase timeout settings in workflow configuration
- Verify system resources
- Check for dependency resolution issues

**Debug Commands**:
```bash
# Check system resources
top
htop

# Check workflow configuration
curl -X POST http://localhost:8000/mcp/tools/query_workflow_data \
  -H "Content-Type: application/json" \
  -d '{"arguments": {"query_type": "workflows", "filters": {"status": "running"}}}'
```

### **Debug Commands Reference**

#### **MCP Server Testing**
```bash
# Test server health
curl -X POST http://localhost:8000/mcp/tools/get_workflow_health \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'

# Test workflow creation
curl -X POST http://localhost:8000/mcp/tools/create_workflow \
  -H "Content-Type: application/json" \
  -d '{"arguments": {"workflow_name": "test", "workflow_type": "custom"}}'

# Test workflow execution
curl -X POST http://localhost:8000/mcp/tools/execute_workflow \
  -H "Content-Type: application/json" \
  -d '{"arguments": {"workflow_id": "test-123", "execution_data": {}}}'
```

#### **LangGraph Server Testing**
```bash
# Check LangGraph server health
curl http://127.0.0.1:2024/health

# Check available graphs
curl http://127.0.0.1:2024/graphs

# Check specific graph
curl http://127.0.0.1:2024/graphs/workflow_orchestration_agent
```

#### **Component Testing**
```bash
# Test service loading
uv run python -c "from components.mcp.workflow_orchestration.core import WorkflowOrchestrationService; print('Service loaded successfully')"

# Test Temporal integration
uv run python -c "from components.mcp.workflow_orchestration.temporal_integration import TemporalWorkflowManager; print('Temporal manager loaded')"

# Test Kestra integration
uv run python -c "from components.mcp.workflow_orchestration.kestra_integration import KestraWorkflowManager; print('Kestra manager loaded')"
```

## 🎯 **Success Indicators**

### **LangSmith Studio Success**
✅ **Agent responds intelligently to workflow questions**  
✅ **All 10 MCP tools are accessible and functional**  
✅ **Agent provides comprehensive workflow analysis**  
✅ **LangSmith traces show proper tool usage and reasoning**  
✅ **Business scenarios generate actionable recommendations**  
✅ **Workflow execution includes performance metrics**  
✅ **Dependency management works correctly**  
✅ **System monitoring and health checks work**

### **MCP Inspector Success**
✅ **All 10 tools load successfully**  
✅ **Tools respond with proper data structures**  
✅ **Error handling works correctly**  
✅ **Tool descriptions are clear and helpful**  
✅ **Parameter validation works properly**

### **Direct API Success**
✅ **Health endpoint returns system status**  
✅ **Workflow creation returns workflow ID**  
✅ **Workflow execution returns execution details**  
✅ **Monitoring returns real-time data**  
✅ **Error responses are properly formatted**

## 📈 **Performance Benchmarks**

### **Response Time Targets**
- **MCP Server Startup**: < 2 seconds
- **Tool Loading**: < 1 second for 10 tools
- **LangGraph Agent Creation**: < 500ms
- **Tool Execution**: < 100ms for business operations
- **Workflow Execution**: < 5 seconds for complex workflows
- **Dependency Resolution**: < 200ms for complex dependency graphs

### **Load Testing**
- **Concurrent Users**: 50+ simultaneous users
- **Request Rate**: 100+ requests per second
- **Memory Usage**: < 1GB under normal load
- **CPU Usage**: < 80% under normal load

## 🚀 **Next Steps**

1. **Production Deployment**: Deploy to LangGraph Platform
2. **Custom Workflows**: Add domain-specific workflow templates
3. **Integration**: Connect with real Temporal and Kestra instances
4. **Optimization**: Fine-tune workflow execution and improve performance
5. **Scaling**: Add more workflow types and orchestration capabilities

## 📝 **Testing Checklist**

### **Pre-Testing Setup**
- [ ] Workflow Orchestration MCP Server running on port 8000
- [ ] LangGraph dev server running on port 2024
- [ ] OpenAI API key configured
- [ ] All dependencies installed

### **Basic Functionality**
- [ ] All 10 MCP tools loaded successfully
- [ ] LangSmith Studio accessible and functional
- [ ] MCP Inspector can connect and test tools
- [ ] Direct API calls work correctly

### **Advanced Testing**
- [ ] Workflow creation and execution scenarios
- [ ] Dependency management testing
- [ ] Real-time monitoring functionality
- [ ] Debugging and issue resolution
- [ ] Analytics and performance insights

### **Performance Testing**
- [ ] Response time benchmarks met
- [ ] Load testing completed
- [ ] Error handling scenarios tested
- [ ] System health monitoring configured

### **Integration Testing**
- [ ] LangGraph agent integration working
- [ ] MCP tool integration functional
- [ ] External service integration tested
- [ ] End-to-end workflow testing completed

---

**The Workflow Orchestration MCP Server is now ready for comprehensive testing!** 🎯
