# 🧪 Dropshipping Automation Server - Manual Testing Guide

## 📋 **Overview**

This guide provides comprehensive manual testing instructions for the Dropshipping Automation Server, including LangGraph integration, MCP Inspector testing, and end-to-end workflow validation.

## 🚀 **Quick Start**

### **Prerequisites**
- Python 3.11+ with `uv` package manager
- OpenAI API key (for LangGraph testing)
- Node.js (for MCP Inspector)
- Docker (optional, for containerized testing)

### **1. Start the Dropshipping Automation MCP Server**
```bash
# Navigate to project root
cd /path/to/mcp-platform

# Start the MCP server
uv run python test/servers/dropshipping_automation/manual/start_server.py
```

**Expected Output:**
```
Starting Dropshipping Automation MCP Server...
Dropshipping Automation MCP Server started successfully!
Server running on: http://localhost:8000
MCP endpoint: http://localhost:8000/mcp
Health check: http://localhost:8000/health
```

### **2. Start LangGraph Dev Server**
```bash
# In a new terminal
export OPENAI_API_KEY="your-openai-api-key"
uv run langgraph dev --no-browser
```

**Expected Output:**
```
LangGraph dev server running at http://127.0.0.1:2024
Registering graph with id 'dropshipping_automation_agent'
```

### **3. Access LangSmith Studio**
Open your browser and navigate to:
```
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

## 🔧 **Testing Methods**

### **Method 1: LangSmith Studio Testing**

#### **Step 1: Access LangSmith Studio**
1. Open https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
2. You should see the "Dropshipping Automation Agent" graph
3. Click on the graph to open the chat interface

#### **Step 2: Test Business Scenarios**
Use the following test scenarios in the chat interface:

**Scenario 1: Workflow Automation**
```
Automate a complete dropshipping workflow for a new product launch including inventory management, order processing, and customer communication.
```

**Scenario 2: Platform Integration**
```
Integrate with Shopify and WooCommerce platforms to sync product data, manage inventory levels, and process orders automatically.
```

**Scenario 3: Process Optimization**
```
Analyze our current dropshipping processes and provide recommendations for improving efficiency, reducing costs, and increasing profit margins.
```

**Scenario 4: Exception Handling**
```
Handle a scenario where a supplier is out of stock for a popular product and automatically find alternative suppliers or notify customers.
```

**Scenario 5: Performance Monitoring**
```
Monitor the performance of our dropshipping automation system and identify bottlenecks or areas for improvement.
```

**Scenario 6: Business Process Analysis**
```
Analyze our dropshipping business processes and suggest optimizations for better customer experience and operational efficiency.
```

**Scenario 7: System Health Check**
```
Check the current system health status and provide performance recommendations for the Dropshipping Automation server.
```

#### **Step 3: Validate Responses**
For each scenario, verify:
- ✅ Agent responds intelligently to business questions
- ✅ Agent uses appropriate MCP tools
- ✅ Response includes actionable recommendations
- ✅ Response time is reasonable (< 10 seconds)
- ✅ No error messages in the response

### **Method 2: MCP Inspector Testing**

#### **Step 1: Install MCP Inspector**
```bash
npm install -g @modelcontextprotocol/inspector
```

#### **Step 2: Start MCP Inspector**
```bash
npx @modelcontextprotocol/inspector
```

#### **Step 3: Connect to Server**
1. Select "Streamable HTTP" transport
2. Enter URL: `http://localhost:8000/mcp`
3. Click "Connect"

#### **Step 4: Test Individual Tools**
Test each of the 12 available tools:

**Business-Functional Tools:**
- `automate_dropshipping_workflow`
- `integrate_ecommerce_platforms`
- `optimize_business_processes`
- `handle_exceptions`
- `monitor_automation_performance`

**Technical Tools:**
- `execute_workflow`
- `sync_platform_data`
- `update_automation_rules`
- `process_automation_analytics`
- `get_health_status`
- `get_metrics_summary`
- `get_system_status`

#### **Step 5: Validate Tool Responses**
For each tool, verify:
- ✅ Tool executes without errors
- ✅ Response contains expected data structure
- ✅ Response time is reasonable (< 1 second)
- ✅ Error handling works for invalid parameters

### **Method 3: Direct API Testing**

#### **Test System Status**
```bash
curl -X POST http://localhost:8000/mcp/tools/get_system_status \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'
```

#### **Test Health Status**
```bash
curl -X POST http://localhost:8000/mcp/tools/get_health_status \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'
```

#### **Test Workflow Automation**
```bash
curl -X POST http://localhost:8000/mcp/tools/automate_dropshipping_workflow \
  -H "Content-Type: application/json" \
  -d '{
    "arguments": {
      "workflow_name": "test_workflow",
      "workflow_type": "product_launch",
      "workflow_config": {
        "platforms": ["shopify", "woocommerce"],
        "automation_level": "full"
      }
    }
  }'
```

## 📊 **Test Scenarios by Category**

### **1. Workflow Automation Testing**

#### **Test 1.1: Basic Workflow Creation**
- **Input**: Create a new product launch workflow
- **Expected**: Workflow created successfully with proper configuration
- **Validation**: Check workflow ID and status

#### **Test 1.2: Workflow Execution**
- **Input**: Execute an existing workflow
- **Expected**: Workflow runs and completes successfully
- **Validation**: Check execution status and results

#### **Test 1.3: Workflow Monitoring**
- **Input**: Monitor workflow performance
- **Expected**: Real-time performance metrics
- **Validation**: Check metrics accuracy and timeliness

### **2. Platform Integration Testing**

#### **Test 2.1: Multi-Platform Setup**
- **Input**: Configure Shopify and WooCommerce integration
- **Expected**: Both platforms connected successfully
- **Validation**: Check connection status and credentials

#### **Test 2.2: Data Synchronization**
- **Input**: Sync product data across platforms
- **Expected**: Data synchronized without conflicts
- **Validation**: Check data consistency and timestamps

#### **Test 2.3: Order Processing**
- **Input**: Process orders from multiple platforms
- **Expected**: Orders processed correctly
- **Validation**: Check order status and fulfillment

### **3. Process Optimization Testing**

#### **Test 3.1: Efficiency Analysis**
- **Input**: Analyze current process efficiency
- **Expected**: Detailed efficiency metrics and recommendations
- **Validation**: Check metric accuracy and actionability

#### **Test 3.2: Cost Optimization**
- **Input**: Optimize for cost reduction
- **Expected**: Cost-saving recommendations
- **Validation**: Check recommendation feasibility and impact

#### **Test 3.3: Performance Improvement**
- **Input**: Improve system performance
- **Expected**: Performance optimization suggestions
- **Validation**: Check suggestion relevance and implementation

### **4. Exception Handling Testing**

#### **Test 4.1: Supplier Out of Stock**
- **Input**: Handle supplier stockout scenario
- **Expected**: Alternative supplier found or customer notified
- **Validation**: Check resolution time and customer communication

#### **Test 4.2: Platform API Failures**
- **Input**: Handle platform API failures
- **Expected**: Graceful degradation and retry logic
- **Validation**: Check error handling and recovery

#### **Test 4.3: Data Validation Errors**
- **Input**: Handle invalid data scenarios
- **Expected**: Data validation and error reporting
- **Validation**: Check error messages and data integrity

### **5. Performance Monitoring Testing**

#### **Test 5.1: Real-time Metrics**
- **Input**: Monitor real-time performance
- **Expected**: Live performance dashboard
- **Validation**: Check metric accuracy and update frequency

#### **Test 5.2: Alert Thresholds**
- **Input**: Test alert thresholds
- **Expected**: Alerts triggered at appropriate levels
- **Validation**: Check alert accuracy and timing

#### **Test 5.3: Performance Trends**
- **Input**: Analyze performance trends
- **Expected**: Historical performance analysis
- **Validation**: Check trend accuracy and insights

## 🚨 **Troubleshooting Guide**

### **Common Issues and Solutions**

#### **Issue 1: "Graph not found" in LangGraph**
- **Cause**: LangGraph dev server not running or graph not registered
- **Solution**: 
  1. Ensure LangGraph dev server is running
  2. Check for "Registering graph with id 'dropshipping_automation_agent'" in logs
  3. Restart LangGraph dev server if needed

#### **Issue 2: "MCP tools failing"**
- **Cause**: Dropshipping Automation MCP Server not running
- **Solution**:
  1. Check if server is running on port 8000
  2. Test with: `curl -H "Accept: text/event-stream" http://localhost:8000/mcp`
  3. Restart the MCP server if needed

#### **Issue 3: "OpenAI API errors"**
- **Cause**: Invalid or missing OpenAI API key
- **Solution**:
  1. Verify API key is set: `echo $OPENAI_API_KEY`
  2. Check API key has proper permissions
  3. Ensure sufficient API credits

#### **Issue 4: "Database connection errors"**
- **Cause**: Database not accessible
- **Solution**:
  1. Dropshipping Automation works with mock data by default
  2. Database errors won't prevent basic testing
  3. Check database configuration if needed

#### **Issue 5: "Platform integration errors"**
- **Cause**: External platform credentials not configured
- **Solution**:
  1. Verify platform API keys and endpoints
  2. Check platform connectivity
  3. Use mock data for testing if needed

### **Debug Commands**

#### **Test MCP Server Directly**
```bash
curl -X POST http://localhost:8000/mcp/tools/get_system_status \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'
```

#### **Test LangGraph Server**
```bash
curl http://127.0.0.1:2024/health
```

#### **Check Server Logs**
```bash
# MCP Server logs
tail -f dropshipping_automation_server.log

# LangGraph logs
uv run langgraph dev --no-browser  # Monitor console output
```

#### **Test Individual Components**
```bash
# Test service loading
uv run python -c "from components.mcp.dropshipping_automation.core import DropshippingAutomationService; print('Service loaded successfully')"

# Test workflow automation
uv run python test/automation/test_workflow_execution.py
```

## 📈 **Performance Benchmarks**

### **Expected Performance Metrics**
- **MCP Server Startup**: < 2 seconds
- **Tool Loading**: < 1 second for 12 tools
- **LangGraph Agent Creation**: < 500ms
- **Tool Execution**: < 100ms for business operations
- **Workflow Automation**: < 200ms for complete workflow execution
- **Platform Integration**: < 150ms for data synchronization

### **Load Testing**
```bash
# Test MCP server under load
uv run python test/performance/load_test_dropshipping_automation_server.py

# Test LangGraph agent performance
uv run python test/performance/load_test_dropshipping_automation_agent.py
```

## ✅ **Success Indicators**

### **LangGraph Integration**
- ✅ Dropshipping Automation Agent responds intelligently to business questions
- ✅ All 12 MCP tools are accessible and functional
- ✅ Agent provides comprehensive automation analysis with insights
- ✅ LangSmith traces show proper tool usage and reasoning
- ✅ Business scenarios generate actionable recommendations

### **MCP Inspector Testing**
- ✅ All 12 MCP tools load successfully
- ✅ Tools execute without errors
- ✅ Response times meet performance benchmarks
- ✅ Error handling works for invalid parameters
- ✅ Tool schemas are properly defined

### **End-to-End Workflow**
- ✅ Workflow automation includes end-to-end process optimization
- ✅ Platform integration enables seamless multi-channel management
- ✅ Process optimization identifies efficiency improvements and cost savings
- ✅ Exception handling provides automated resolution and fallback strategies
- ✅ Performance monitoring tracks system health and optimization opportunities

## 🎯 **Testing Checklist**

### **Pre-Testing Setup**
- [ ] MCP Server running on port 8000
- [ ] LangGraph dev server running on port 2024
- [ ] OpenAI API key configured
- [ ] MCP Inspector installed (optional)
- [ ] Test environment ready

### **LangGraph Testing**
- [ ] LangSmith Studio accessible
- [ ] All 12 MCP tools loaded successfully
- [ ] Business scenarios tested
- [ ] Response quality validated
- [ ] Performance benchmarks met

### **MCP Inspector Testing**
- [ ] MCP Inspector connected successfully
- [ ] All tools tested individually
- [ ] Error handling validated
- [ ] Response times measured
- [ ] Tool schemas verified

### **Integration Testing**
- [ ] End-to-end workflows tested
- [ ] Platform integration validated
- [ ] Process optimization tested
- [ ] Exception handling verified
- [ ] Performance monitoring confirmed

### **Performance Testing**
- [ ] Load testing completed
- [ ] Response time benchmarks met
- [ ] Error rate within acceptable limits
- [ ] System stability confirmed
- [ ] Resource utilization monitored

## 🚀 **Next Steps**

After completing manual testing:

1. **Run Automated Tests**: Execute the comprehensive test suite
2. **Performance Optimization**: Fine-tune based on test results
3. **Production Deployment**: Deploy to production environment
4. **Monitoring Setup**: Configure production monitoring and alerting
5. **Documentation Update**: Update documentation based on test findings

---

**Happy Testing!** 🎉

For questions or issues, refer to the troubleshooting guide above or check the server logs for detailed error information.
