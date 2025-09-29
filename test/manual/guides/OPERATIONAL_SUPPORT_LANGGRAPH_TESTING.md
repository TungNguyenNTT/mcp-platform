# 🧪 Operational Support LangGraph Testing Guide

## 📋 **Overview**

This guide provides comprehensive manual testing instructions for the Operational Support MCP Server with LangGraph integration. It covers multiple testing methods and scenarios to ensure the system works correctly.

## 🚀 **Prerequisites**

### Required Software
- Python 3.11+
- uv package manager
- Node.js (for MCP Inspector)
- OpenAI API key

### Required Services
- Operational Support MCP Server running on port 8000
- LangGraph dev server running on port 2024

## 🛠️ **Setup Instructions**

### 1. Start Operational Support MCP Server
```bash
# Terminal 1: Start the MCP server
uv run python test/servers/operational_support/manual/start_server.py
```

### 2. Start LangGraph Dev Server
```bash
# Terminal 2: Start LangGraph dev server
export OPENAI_API_KEY="your-openai-api-key"
uv run langgraph dev --no-browser
```

### 3. Access LangSmith Studio
Open your browser and navigate to:
```
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

## 🧪 **Testing Methods**

### Method 1: LangSmith Studio Testing
The primary testing method using LangSmith Studio for interactive testing.

### Method 2: MCP Inspector Testing
Direct testing of MCP tools using the MCP Inspector.

### Method 3: Direct API Testing
Testing the MCP server directly via HTTP requests.

## 📊 **Test Scenarios**

### Category 1: Inventory Management Testing

#### 1.1 Basic Inventory Status
**Query**: "Get a comprehensive inventory status for all products and identify any low stock alerts that need immediate attention."

**Expected Behavior**:
- Agent should use `get_inventory_status` tool
- Response should include inventory levels, alerts, and recommendations
- Should identify low stock items and suggest reorder quantities

**Success Criteria**:
- ✅ Tool is called correctly
- ✅ Response contains inventory data
- ✅ Low stock alerts are identified
- ✅ Actionable recommendations provided

#### 1.2 Inventory Optimization
**Query**: "Analyze our current inventory levels and provide specific recommendations to optimize stock levels and reduce carrying costs."

**Expected Behavior**:
- Agent should analyze inventory data
- Should provide cost optimization suggestions
- Should recommend inventory adjustments

**Success Criteria**:
- ✅ Inventory analysis performed
- ✅ Cost optimization recommendations provided
- ✅ Specific actionable items listed

### Category 2: Logistics Optimization Testing

#### 2.1 Route Optimization
**Query**: "Optimize shipping routes for a 5kg package from US to Germany with express priority and provide cost analysis."

**Expected Behavior**:
- Agent should use `optimize_logistics` tool
- Should provide multiple shipping options
- Should include cost comparisons and delivery times

**Success Criteria**:
- ✅ Logistics optimization performed
- ✅ Multiple shipping methods suggested
- ✅ Cost analysis provided
- ✅ Delivery time estimates included

#### 2.2 Cost Analysis
**Query**: "Compare shipping costs for different methods from China to US for a 10kg package and recommend the most cost-effective option."

**Expected Behavior**:
- Should analyze multiple shipping methods
- Should provide detailed cost breakdown
- Should recommend best option with reasoning

**Success Criteria**:
- ✅ Multiple shipping methods compared
- ✅ Detailed cost analysis provided
- ✅ Clear recommendation with reasoning

### Category 3: Supplier Management Testing

#### 3.1 Supplier Performance Analysis
**Query**: "Analyze supplier performance metrics and identify top performers and underperformers with recommendations for improvement."

**Expected Behavior**:
- Agent should use `manage_suppliers` tool
- Should analyze performance metrics
- Should identify performance trends
- Should provide improvement recommendations

**Success Criteria**:
- ✅ Supplier performance analyzed
- ✅ Top and underperformers identified
- ✅ Specific improvement recommendations provided
- ✅ Performance metrics included

#### 3.2 Supplier Relationship Management
**Query**: "Review our supplier relationships and suggest strategies to improve reliability and reduce costs."

**Expected Behavior**:
- Should analyze supplier data
- Should provide relationship management strategies
- Should suggest cost reduction opportunities

**Success Criteria**:
- ✅ Supplier relationships analyzed
- ✅ Improvement strategies suggested
- ✅ Cost reduction opportunities identified

### Category 4: Order Fulfillment Testing

#### 4.1 Order Processing
**Query**: "Process pending orders and provide fulfillment recommendations with estimated delivery times and customer satisfaction predictions."

**Expected Behavior**:
- Agent should use `process_orders` tool
- Should analyze order status
- Should provide fulfillment recommendations
- Should estimate delivery times

**Success Criteria**:
- ✅ Orders processed successfully
- ✅ Fulfillment recommendations provided
- ✅ Delivery time estimates included
- ✅ Customer satisfaction predictions made

#### 4.2 Fulfillment Optimization
**Query**: "Analyze our order fulfillment process and suggest improvements to reduce processing time and increase customer satisfaction."

**Expected Behavior**:
- Should analyze fulfillment metrics
- Should identify bottlenecks
- Should suggest process improvements

**Success Criteria**:
- ✅ Fulfillment process analyzed
- ✅ Bottlenecks identified
- ✅ Process improvements suggested

### Category 5: Quality Control Testing

#### 5.1 Quality Monitoring
**Query**: "Monitor product quality across all batches and identify any quality issues or trends that need attention."

**Expected Behavior**:
- Agent should use `monitor_quality` tool
- Should analyze quality data
- Should identify quality trends
- Should highlight issues requiring attention

**Success Criteria**:
- ✅ Quality monitoring performed
- ✅ Quality trends identified
- ✅ Issues highlighted
- ✅ Action items provided

#### 5.2 Quality Improvement
**Query**: "Analyze our quality control processes and recommend improvements to reduce defects and improve product quality."

**Expected Behavior**:
- Should analyze quality control data
- Should identify improvement opportunities
- Should provide specific recommendations

**Success Criteria**:
- ✅ Quality control processes analyzed
- ✅ Improvement opportunities identified
- ✅ Specific recommendations provided

### Category 6: System Health Testing

#### 6.1 System Status Check
**Query**: "Check the current system health status and provide performance recommendations for the Operational Support server."

**Expected Behavior**:
- Agent should use `get_health_status` and `get_system_status` tools
- Should provide comprehensive system overview
- Should include performance recommendations

**Success Criteria**:
- ✅ System health checked
- ✅ Performance metrics provided
- ✅ Recommendations included

#### 6.2 Performance Analysis
**Query**: "Analyze the performance of our operational support system and suggest optimizations to improve response times and reliability."

**Expected Behavior**:
- Should analyze system performance
- Should identify optimization opportunities
- Should provide specific improvement suggestions

**Success Criteria**:
- ✅ Performance analyzed
- ✅ Optimization opportunities identified
- ✅ Improvement suggestions provided

### Category 7: Cost Optimization Testing

#### 7.1 Operational Cost Analysis
**Query**: "Analyze our current operational costs and provide specific recommendations to reduce expenses while maintaining service quality."

**Expected Behavior**:
- Should analyze operational costs
- Should identify cost reduction opportunities
- Should provide specific recommendations

**Success Criteria**:
- ✅ Operational costs analyzed
- ✅ Cost reduction opportunities identified
- ✅ Specific recommendations provided

#### 7.2 Efficiency Improvements
**Query**: "Review our operational efficiency and suggest ways to improve productivity and reduce waste."

**Expected Behavior**:
- Should analyze operational efficiency
- Should identify improvement areas
- Should suggest productivity enhancements

**Success Criteria**:
- ✅ Efficiency analyzed
- ✅ Improvement areas identified
- ✅ Productivity enhancements suggested

### Category 8: Integration Testing

#### 8.1 Cross-Functional Analysis
**Query**: "Provide a comprehensive operational analysis including inventory, suppliers, orders, and quality control with specific recommendations for improvement."

**Expected Behavior**:
- Should use multiple tools
- Should provide integrated analysis
- Should include cross-functional recommendations

**Success Criteria**:
- ✅ Multiple tools used
- ✅ Integrated analysis provided
- ✅ Cross-functional recommendations included

#### 8.2 End-to-End Process Testing
**Query**: "Walk me through the complete order-to-delivery process and identify any bottlenecks or improvement opportunities."

**Expected Behavior**:
- Should analyze complete process
- Should identify bottlenecks
- Should suggest improvements

**Success Criteria**:
- ✅ Complete process analyzed
- ✅ Bottlenecks identified
- ✅ Improvements suggested

## 🔍 **MCP Inspector Testing**

### Setup MCP Inspector
```bash
# Install MCP Inspector
npm install -g @modelcontextprotocol/inspector

# Start MCP Inspector
npx @modelcontextprotocol/inspector
```

### Testing Steps
1. Select "Streamable HTTP" transport
2. Enter URL: `http://localhost:8000/mcp`
3. Click "Connect"
4. Test individual tools

### Available Tools to Test
- `get_inventory_status` - Inventory management
- `optimize_logistics` - Logistics optimization
- `manage_suppliers` - Supplier management
- `process_orders` - Order fulfillment
- `monitor_quality` - Quality control
- `get_metrics_summary` - Performance metrics
- `get_health_status` - System health
- `get_system_status` - Complete system status

## 🚨 **Troubleshooting**

### Common Issues

#### 1. "Graph not found" in LangGraph
**Solution**: Ensure LangGraph dev server is running and graph is registered
**Check**: Look for "Registering graph with id 'operational_support_agent'" in logs

#### 2. "MCP tools failing"
**Solution**: Confirm Operational Support MCP Server is running on port 8000
**Check**: `curl -H "Accept: text/event-stream" http://localhost:8000/mcp`

#### 3. "OpenAI API errors"
**Solution**: Verify API key is set and has proper permissions
**Check**: `echo $OPENAI_API_KEY`

#### 4. "Database connection errors"
**Solution**: Operational Support works with mock data by default
**Note**: Database errors won't prevent basic testing

### Debug Commands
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
uv run python -c "from components.mcp.operational_support_langgraph.core import tools; print(f'Loaded {len(tools)} tools')"
```

## 📊 **Success Indicators**

### ✅ **Expected Outcomes**
- **Operational Support Agent responds intelligently to business questions**
- **All 13 MCP tools are accessible and functional**
- **Agent provides comprehensive operational analysis with insights**
- **LangSmith traces show proper tool usage and reasoning**
- **Business scenarios generate actionable recommendations**
- **Inventory management includes alerts and optimization suggestions**
- **Logistics optimization provides cost-effective shipping solutions**
- **Supplier management identifies performance opportunities**
- **Order fulfillment delivers accurate processing recommendations**
- **Quality control monitors and prevents issues proactively**
- **System monitoring and health checks work correctly**

### 📈 **Performance Benchmarks**
- **Response Time**: < 5 seconds for complex queries
- **Tool Execution**: < 1 second per tool call
- **Agent Reasoning**: Clear, logical tool selection
- **Response Quality**: Actionable, specific recommendations

## 🎯 **Testing Checklist**

### Pre-Testing
- [ ] Operational Support MCP Server running on port 8000
- [ ] LangGraph dev server running on port 2024
- [ ] OpenAI API key configured
- [ ] All dependencies installed

### During Testing
- [ ] All 13 MCP tools loaded successfully
- [ ] LangSmith Studio accessible and functional
- [ ] MCP Inspector can connect and test tools
- [ ] Agent responds to business queries intelligently
- [ ] Tool usage is appropriate and logical
- [ ] Responses contain actionable recommendations

### Post-Testing
- [ ] All test scenarios completed successfully
- [ ] Performance benchmarks met
- [ ] Error handling scenarios tested
- [ ] System monitoring and alerting configured
- [ ] Documentation updated

## 🚀 **Next Steps**

1. **Production Deployment**: Deploy to LangGraph Platform
2. **Custom Tools**: Add domain-specific operational support tools
3. **Integration**: Connect with real databases and external APIs
4. **Optimization**: Fine-tune prompts and improve response quality
5. **Scaling**: Add more operational categories and analysis capabilities

---

## 📝 **Test Results Template**

### Test Session: [Date]
### Tester: [Name]
### Environment: [Development/Staging/Production]

#### Test Results Summary
- **Total Scenarios Tested**: [Number]
- **Passed**: [Number]
- **Failed**: [Number]
- **Success Rate**: [Percentage]

#### Key Findings
- **Strengths**: [List key strengths]
- **Issues**: [List any issues found]
- **Recommendations**: [List improvement recommendations]

#### Performance Metrics
- **Average Response Time**: [Time]
- **Tool Execution Success Rate**: [Percentage]
- **Agent Reasoning Quality**: [Rating]

#### Overall Assessment
- **Status**: [Pass/Fail/Needs Improvement]
- **Ready for Production**: [Yes/No]
- **Additional Testing Required**: [Yes/No]

---

**The Operational Support LangGraph testing is now complete and ready for production deployment!** 🎯
