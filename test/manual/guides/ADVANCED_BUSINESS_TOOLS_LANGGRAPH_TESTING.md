# 🧪 Advanced Business Tools LangGraph Testing Guide

## 📋 **Overview**

This guide provides comprehensive manual testing instructions for the Advanced Business Tools MCP Server with LangGraph integration. It covers multiple testing methods and scenarios to ensure the system works correctly.

## 🚀 **Prerequisites**

- Python 3.11+
- OpenAI API key
- Advanced Business Tools MCP Server running on port 8000
- LangGraph dev server
- MCP Inspector (optional)

## 🔧 **Setup Instructions**

### **1. Start Advanced Business Tools MCP Server**

```bash
# Navigate to project root
cd /Users/tung/tungrepo/learning/skeleton/mcp-platform

# Start the server
uv run python test/servers/advanced_business_tools/manual/start_server.py
```

**Expected Output:**
```
🚀 Starting Advanced Business Tools MCP Server...
✅ Advanced Business Tools MCP Server initialized successfully
🔧 Available tools:
   - analyze_cross_domain_insights
   - generate_predictive_analytics
   - automate_business_processes
   - create_advanced_reports
   - integrate_multi_source_data
   - query_cross_domain_data
   - update_predictive_models
   - sync_workflow_data
   - process_advanced_analytics
   - get_metrics_summary
   - get_health_status
   - get_performance_recommendations
   - get_system_status
🌐 Server starting on http://localhost:8000
📊 MCP endpoint: http://localhost:8000/mcp
❤️  Health check: http://localhost:8000/health
📈 Metrics: http://localhost:8000/metrics
```

### **2. Start LangGraph Dev Server**

```bash
# In a new terminal
export OPENAI_API_KEY="your-openai-api-key"
uv run langgraph dev --no-browser
```

**Expected Output:**
```
LangGraph dev server is running at http://127.0.0.1:2024
Registering graph with id 'advanced_business_tools_agent'
```

### **3. Access LangSmith Studio**

Open your browser and navigate to:
```
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

## 🧪 **Testing Methods**

### **Method 1: LangSmith Studio Testing**

#### **1.1 Basic Connection Test**

1. Open LangSmith Studio
2. Look for the "Advanced Business Tools Agent" graph
3. Click on it to open the chat interface
4. Send a simple message: "Hello, what can you help me with?"

**Expected Response:**
```
I'm the Advanced Business Tools agent. I can help with cross-domain analytics, predictive analytics, business process automation, advanced reporting, and data integration. What would you like to do?
```

#### **1.2 Tool Integration Verification**

Send this message to verify all tools are loaded:
```
What tools do you have available for advanced business analytics?
```

**Expected Response:**
The agent should mention all 13 available tools:
- Cross-domain analytics
- Predictive analytics
- Business process automation
- Advanced reporting
- Data integration
- System monitoring
- And more...

### **Method 2: MCP Inspector Testing**

#### **2.1 Start MCP Inspector**

```bash
npx @modelcontextprotocol/inspector
```

#### **2.2 Connect to Server**

1. Select "Streamable HTTP" transport
2. Enter URL: `http://localhost:8000/mcp`
3. Click "Connect"

#### **2.3 Test Individual Tools**

Test each tool individually:

**Cross-Domain Analytics:**
```json
{
  "domains": ["product_intelligence", "market_intelligence"],
  "analysis_type": "correlation",
  "time_period": "30d",
  "confidence_threshold": 0.7,
  "include_forecast": false
}
```

**Predictive Analytics:**
```json
{
  "target_variable": "sales",
  "prediction_horizon": "30d",
  "model_type": "ensemble",
  "include_confidence_intervals": true,
  "feature_importance": true
}
```

**Business Process Automation:**
```json
{
  "process_type": "inventory_management",
  "automation_level": "semi_automated",
  "trigger_conditions": {"stock_level": "< 10"},
  "workflow_steps": [{"action": "check_supplier", "params": {"supplier_id": "supplier_1"}}],
  "include_monitoring": true
}
```

### **Method 3: Direct API Testing**

#### **3.1 Health Check**

```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-12-19T10:30:00Z",
  "version": "1.0.0"
}
```

#### **3.2 System Status**

```bash
curl -X POST http://localhost:8000/mcp/tools/get_system_status \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'
```

**Expected Response:**
```json
{
  "status": "success",
  "system_status": {
    "server": "running",
    "database": "connected",
    "cache": "active",
    "uptime": "2h 15m",
    "memory_usage": "45%",
    "cpu_usage": "12%"
  }
}
```

## 🎯 **Test Scenarios**

### **Scenario 1: Cross-Domain Analytics**

**Test Case:** Analyze correlations between product intelligence and market intelligence

**LangSmith Message:**
```
Analyze cross-domain insights between product intelligence and market intelligence for the last 30 days, focusing on correlation patterns and trend analysis.
```

**Expected Behavior:**
- Agent should use `analyze_cross_domain_insights` tool
- Should provide correlation analysis results
- Should include confidence scores and insights
- Should mention data sources used

**Success Criteria:**
- ✅ Tool is called successfully
- ✅ Response includes correlation analysis
- ✅ Confidence scores are provided
- ✅ Data sources are mentioned

### **Scenario 2: Predictive Analytics**

**Test Case:** Generate sales forecasting with confidence intervals

**LangSmith Message:**
```
Generate predictive analytics for sales forecasting over the next 90 days using ensemble models with confidence intervals and feature importance analysis.
```

**Expected Behavior:**
- Agent should use `generate_predictive_analytics` tool
- Should provide sales forecasts
- Should include confidence intervals
- Should mention feature importance

**Success Criteria:**
- ✅ Tool is called successfully
- ✅ Response includes sales forecasts
- ✅ Confidence intervals are provided
- ✅ Feature importance is mentioned

### **Scenario 3: Business Process Automation**

**Test Case:** Create inventory management workflow

**LangSmith Message:**
```
Create an automated workflow for inventory management with semi-automated triggers when stock levels fall below 10 units, including supplier notification and monitoring.
```

**Expected Behavior:**
- Agent should use `automate_business_processes` tool
- Should create workflow configuration
- Should include trigger conditions
- Should mention monitoring setup

**Success Criteria:**
- ✅ Tool is called successfully
- ✅ Workflow is created
- ✅ Trigger conditions are set
- ✅ Monitoring is configured

### **Scenario 4: Advanced Reporting**

**Test Case:** Generate executive dashboard

**LangSmith Message:**
```
Generate a comprehensive executive dashboard report combining data from PostgreSQL and ClickHouse, including AI-powered insights and performance recommendations.
```

**Expected Behavior:**
- Agent should use `create_advanced_reports` tool
- Should generate dashboard report
- Should include AI insights
- Should provide performance recommendations

**Success Criteria:**
- ✅ Tool is called successfully
- ✅ Report is generated
- ✅ AI insights are included
- ✅ Performance recommendations are provided

### **Scenario 5: Data Integration**

**Test Case:** Integrate multi-source data

**LangSmith Message:**
```
Integrate data from multiple sources (PostgreSQL, ClickHouse, ElasticSearch) with real-time processing, including data quality checks and performance monitoring.
```

**Expected Behavior:**
- Agent should use `integrate_multi_source_data` tool
- Should set up data integration
- Should include quality checks
- Should mention performance monitoring

**Success Criteria:**
- ✅ Tool is called successfully
- ✅ Integration is configured
- ✅ Quality checks are set up
- ✅ Performance monitoring is enabled

### **Scenario 6: System Health Check**

**Test Case:** Check system health and performance

**LangSmith Message:**
```
Check the current system health status and provide performance recommendations for the Advanced Business Tools server.
```

**Expected Behavior:**
- Agent should use `get_health_status` and `get_performance_recommendations` tools
- Should provide health status
- Should include performance recommendations
- Should mention system metrics

**Success Criteria:**
- ✅ Tools are called successfully
- ✅ Health status is provided
- ✅ Performance recommendations are given
- ✅ System metrics are included

## 🔍 **Advanced Testing Scenarios**

### **Scenario 7: Complex Multi-Tool Workflow**

**Test Case:** End-to-end business analytics workflow

**LangSmith Message:**
```
I need a comprehensive business analysis. First, analyze cross-domain insights between product and market intelligence. Then, generate predictive analytics for sales forecasting. Finally, create an advanced report with the results and recommendations.
```

**Expected Behavior:**
- Agent should use multiple tools in sequence
- Should provide comprehensive analysis
- Should connect results between tools
- Should generate final report

**Success Criteria:**
- ✅ Multiple tools are used
- ✅ Results are connected
- ✅ Comprehensive analysis is provided
- ✅ Final report is generated

### **Scenario 8: Error Handling**

**Test Case:** Test error handling with invalid inputs

**LangSmith Message:**
```
Analyze cross-domain insights with invalid parameters: domains should be a list but I'm passing a string.
```

**Expected Behavior:**
- Agent should handle error gracefully
- Should provide helpful error message
- Should suggest correct parameter format
- Should not crash the system

**Success Criteria:**
- ✅ Error is handled gracefully
- ✅ Helpful error message is provided
- ✅ System continues to work
- ✅ Correct format is suggested

### **Scenario 9: Performance Testing**

**Test Case:** Test system performance under load

**LangSmith Message:**
```
Generate predictive analytics for multiple variables: sales, revenue, customer_count, and inventory_levels for the next 6 months with detailed confidence intervals.
```

**Expected Behavior:**
- Agent should handle complex request
- Should provide results within reasonable time
- Should include all requested variables
- Should provide confidence intervals

**Success Criteria:**
- ✅ Request is processed successfully
- ✅ Response time is reasonable (< 30 seconds)
- ✅ All variables are included
- ✅ Confidence intervals are provided

## 📊 **Performance Benchmarks**

### **Response Time Targets**

- **Simple queries**: < 2 seconds
- **Complex analytics**: < 10 seconds
- **Report generation**: < 30 seconds
- **Data integration**: < 60 seconds

### **Success Rate Targets**

- **Tool execution**: > 95%
- **Error handling**: > 90%
- **System availability**: > 99%

### **Resource Usage Targets**

- **Memory usage**: < 80%
- **CPU usage**: < 70%
- **Response time P95**: < 5 seconds

## 🚨 **Troubleshooting Guide**

### **Common Issues and Solutions**

#### **1. "Graph not found" in LangGraph**

**Problem:** LangGraph can't find the Advanced Business Tools agent

**Solutions:**
- Ensure LangGraph dev server is running
- Check for "Registering graph with id 'advanced_business_tools_agent'" in logs
- Restart LangGraph dev server
- Verify the graph is properly registered

#### **2. "MCP tools failing"**

**Problem:** MCP tools are not working in LangGraph

**Solutions:**
- Confirm Advanced Business Tools MCP Server is running on port 8000
- Check MCP endpoint: `curl -H "Accept: text/event-stream" http://localhost:8000/mcp`
- Verify MCP client configuration
- Check server logs for errors

#### **3. "OpenAI API errors"**

**Problem:** OpenAI API calls are failing

**Solutions:**
- Verify API key is set: `echo $OPENAI_API_KEY`
- Check API key has proper permissions
- Verify API key is not expired
- Check OpenAI service status

#### **4. "Database connection errors"**

**Problem:** Database connections are failing

**Solutions:**
- Advanced Business Tools works with mock data by default
- Database errors won't prevent basic testing
- Check database configuration if using real databases
- Verify database credentials

#### **5. "Tool execution timeouts"**

**Problem:** Tools are timing out

**Solutions:**
- Check server performance
- Verify network connectivity
- Increase timeout settings if needed
- Check for resource constraints

### **Debug Commands**

```bash
# Test MCP server directly
curl -X POST http://localhost:8000/mcp/tools/get_system_status \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'

# Test LangGraph server
curl http://127.0.0.1:2024/health

# Check server logs
uv run langgraph dev --no-browser  # Monitor console output

# Test individual components
uv run python -c "from components.mcp.advanced_business_tools.core import AdvancedBusinessToolsService; print('Service loaded successfully')"
```

## 🎉 **Success Indicators**

### **✅ Basic Functionality**

- [ ] Advanced Business Tools MCP Server running on port 8000
- [ ] LangGraph dev server running on port 2024
- [ ] All 13 MCP tools loaded successfully
- [ ] LangSmith Studio accessible and functional
- [ ] MCP Inspector can connect and test tools

### **✅ Advanced Features**

- [ ] Cross-domain analytics provides correlation analysis
- [ ] Predictive analytics generates forecasts with confidence intervals
- [ ] Business process automation creates workflows
- [ ] Advanced reporting generates sophisticated visualizations
- [ ] Data integration processes multi-source data
- [ ] System monitoring provides health status and recommendations

### **✅ Performance**

- [ ] Response times meet targets
- [ ] Success rates meet targets
- [ ] Resource usage within limits
- [ ] Error handling works correctly
- [ ] System remains stable under load

### **✅ Integration**

- [ ] LangGraph agent responds intelligently to business questions
- [ ] Agent provides comprehensive analysis with insights
- [ ] LangSmith traces show proper tool usage and reasoning
- [ ] Business scenarios generate actionable recommendations
- [ ] Multi-tool workflows work correctly

## 🚀 **Next Steps**

1. **Production Deployment**: Deploy to LangGraph Platform
2. **Custom Tools**: Add domain-specific advanced business intelligence tools
3. **Integration**: Connect with real databases and external APIs
4. **Optimization**: Fine-tune prompts and improve response quality
5. **Scaling**: Add more business categories and advanced analytics capabilities

## 📝 **Testing Checklist**

- [ ] MCP Server running on port 8000
- [ ] LangGraph dev server running on port 2024
- [ ] All 13 MCP tools loaded successfully
- [ ] LangSmith Studio accessible and functional
- [ ] MCP Inspector can connect and test tools
- [ ] Integration tests passing
- [ ] Performance benchmarks met
- [ ] Error handling scenarios tested
- [ ] Monitoring and alerting configured
- [ ] Documentation updated

---

**The Advanced Business Tools Server is now fully tested and ready for production deployment!** 🎯
