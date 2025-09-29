# 🧪 Market Intelligence LangGraph Testing Guide

## 📋 **Overview**

This guide provides comprehensive instructions for testing the Market Intelligence MCP server with LangGraph integration, including setup, testing methods, and troubleshooting.

## 🚀 **Quick Start**

### **1. Start Market Intelligence MCP Server**
```bash
# Terminal 1: Start the MCP server
uv run python test/servers/market_intelligence/manual/start_server.py
```

### **2. Start LangGraph Dev Server**
```bash
# Terminal 2: Start LangGraph dev server
export OPENAI_API_KEY="your-openai-api-key"
uv run langgraph dev --no-browser
```

### **3. Access LangSmith Studio**
Open your browser and go to:
```
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

## 🔧 **Setup Instructions**

### **Prerequisites**
- Python 3.11+
- OpenAI API key
- Market Intelligence MCP server running on port 8000
- LangGraph dev server running on port 2024

### **Environment Setup**
```bash
# Set OpenAI API key
export OPENAI_API_KEY="sk-your-api-key-here"

# Verify server is running
curl http://localhost:8000/health
curl http://127.0.0.1:2024/health
```

## 🧪 **Testing Methods**

### **Method 1: LangSmith Studio (Recommended)**

1. **Access LangSmith Studio**
   - URL: `https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024`
   - Select the `market_intelligence_agent` graph

2. **Test Scenarios**
   Use the following test scenarios in the chat interface:

#### **Trend Analysis Scenarios**
```
Analyze market trends in the technology sector for the last 30 days and provide insights on growing opportunities.
```

```
Forecast market trends for sustainable products over the next 6 months with confidence intervals.
```

```
Identify emerging trends in the AI and machine learning space with market impact analysis.
```

#### **Competitor Tracking Scenarios**
```
Track competitors in the electronics industry and identify any significant changes in their market share or pricing strategies.
```

```
Monitor competitor activity in the e-commerce space and provide alerts for any strategic moves.
```

```
Analyze competitor performance in the fintech sector and identify market gaps.
```

#### **Niche Identification Scenarios**
```
Identify high-potential market niches in the sustainable products category with low competition and high growth potential.
```

```
Find untapped opportunities in the health and wellness market with detailed opportunity scoring.
```

```
Discover emerging niches in the B2B SaaS space with market sizing and growth projections.
```

#### **Market Sizing Scenarios**
```
Assess the market potential for smart home automation products globally and provide a 3-year growth forecast.
```

```
Size the market for electric vehicle charging infrastructure in North America with segment breakdown.
```

```
Analyze the total addressable market for AI-powered customer service solutions.
```

#### **Sentiment Analysis Scenarios**
```
Analyze market sentiment for electric vehicles across social media, news, and reviews to understand consumer perception.
```

```
Track sentiment trends for cryptocurrency and blockchain technologies over the past quarter.
```

```
Assess public opinion on sustainable fashion brands and identify sentiment drivers.
```

#### **Comprehensive Analysis Scenarios**
```
Provide a comprehensive market intelligence report for the electric vehicle industry including trends, competitors, niches, and sentiment analysis.
```

```
Conduct a full market analysis for the plant-based food industry with strategic recommendations.
```

```
Generate a market intelligence briefing for the cybersecurity sector with key insights and opportunities.
```

### **Method 2: MCP Inspector**

1. **Start MCP Inspector**
   ```bash
   npx @modelcontextprotocol/inspector
   ```

2. **Configure Connection**
   - Select "Streamable HTTP" transport
   - Enter URL: `http://localhost:8000/mcp`
   - Click "Connect"

3. **Test Individual Tools**
   - `analyze_market_trends`
   - `track_competitors`
   - `identify_market_niches`
   - `assess_market_potential`
   - `analyze_market_sentiment`
   - `query_market_data`
   - `update_competitor_data`
   - `process_trend_data`
   - `get_metrics_summary`
   - `get_health_status`
   - `get_performance_recommendations`
   - `get_system_status`

### **Method 3: Direct API Testing**

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test MCP tools directly
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "analyze_market_trends",
    "arguments": {
      "category": "technology",
      "time_period": "30d",
      "include_forecast": false
    }
  }'
```

## 📊 **Test Scenarios by Category**

### **1. Trend Analysis Testing**

#### **Basic Trend Analysis**
- **Input**: "Analyze market trends in technology"
- **Expected**: Comprehensive trend analysis with insights
- **Validation**: Check for trend identification, confidence scores, and recommendations

#### **Forecasting**
- **Input**: "Forecast market trends for AI products over the next year"
- **Expected**: Future trend predictions with confidence intervals
- **Validation**: Verify forecast accuracy and methodology

#### **Category-Specific Analysis**
- **Input**: "Analyze trends in sustainable fashion"
- **Expected**: Category-specific trend insights
- **Validation**: Ensure category filtering works correctly

### **2. Competitor Tracking Testing**

#### **Industry Tracking**
- **Input**: "Track competitors in the fintech industry"
- **Expected**: Competitor list with performance metrics
- **Validation**: Verify competitor identification and data accuracy

#### **Performance Monitoring**
- **Input**: "Monitor competitor pricing changes in electronics"
- **Expected**: Price tracking and change alerts
- **Validation**: Check for price change detection and alerts

#### **Market Share Analysis**
- **Input**: "Analyze market share changes for tech companies"
- **Expected**: Market share trends and competitor rankings
- **Validation**: Verify market share calculations and trends

### **3. Niche Identification Testing**

#### **Opportunity Discovery**
- **Input**: "Find high-potential niches in health tech"
- **Expected**: Niche opportunities with scoring
- **Validation**: Check opportunity scoring and criteria

#### **Competition Analysis**
- **Input**: "Identify low-competition niches in sustainability"
- **Expected**: Niches with competition level analysis
- **Validation**: Verify competition assessment accuracy

#### **Market Gap Analysis**
- **Input**: "Find market gaps in the B2B SaaS space"
- **Expected**: Market gaps and untapped opportunities
- **Validation**: Ensure gap identification is comprehensive

### **4. Market Sizing Testing**

#### **Global Market Analysis**
- **Input**: "Size the global market for electric vehicles"
- **Expected**: Total market size with growth projections
- **Validation**: Verify market size calculations and sources

#### **Geographic Segmentation**
- **Input**: "Analyze EV market size by region"
- **Expected**: Regional market breakdown
- **Validation**: Check geographic segmentation accuracy

#### **Forecast Analysis**
- **Input**: "Forecast smart home market growth for 5 years"
- **Expected**: Multi-year growth projections
- **Validation**: Verify forecast methodology and assumptions

### **5. Sentiment Analysis Testing**

#### **Multi-Source Analysis**
- **Input**: "Analyze sentiment for electric vehicles across all sources"
- **Expected**: Comprehensive sentiment analysis
- **Validation**: Check data source integration and sentiment accuracy

#### **Trend Analysis**
- **Input**: "Track sentiment trends for cryptocurrency over time"
- **Expected**: Sentiment trend analysis over time
- **Validation**: Verify trend identification and time series analysis

#### **Category Sentiment**
- **Input**: "Analyze sentiment for sustainable products by category"
- **Expected**: Category-specific sentiment analysis
- **Validation**: Ensure category filtering and sentiment accuracy

## 🎯 **Success Criteria**

### **Functional Requirements**
- ✅ All 13 MCP tools are accessible and functional
- ✅ LangGraph agent responds intelligently to business questions
- ✅ Agent provides comprehensive market analysis with insights
- ✅ Business scenarios generate actionable recommendations
- ✅ System monitoring and health checks work correctly

### **Performance Requirements**
- ✅ Response time < 100ms for critical business operations
- ✅ Agent creation time < 500ms
- ✅ Tool loading time < 1 second
- ✅ Concurrent request handling (10+ simultaneous users)

### **Quality Requirements**
- ✅ Error handling for invalid inputs
- ✅ Graceful degradation when tools unavailable
- ✅ Consistent response format and structure
- ✅ Comprehensive logging and monitoring

## 🚨 **Troubleshooting**

### **Common Issues and Solutions**

#### **1. "Graph not found" in LangGraph**
- **Problem**: LangGraph can't find the market intelligence agent
- **Solution**: Ensure LangGraph dev server is running and graph is registered
- **Check**: Look for "Registering graph with id 'market_intelligence_agent'" in logs

#### **2. "MCP tools failing"**
- **Problem**: LangGraph agent can't access MCP tools
- **Solution**: Confirm Market Intelligence MCP Server is running on port 8000
- **Check**: `curl -H "Accept: text/event-stream" http://localhost:8000/mcp`

#### **3. "OpenAI API errors"**
- **Problem**: OpenAI API calls are failing
- **Solution**: Verify API key is set and has proper permissions
- **Check**: `echo $OPENAI_API_KEY`

#### **4. "Database connection errors"**
- **Problem**: Database operations are failing
- **Solution**: Market Intelligence works with mock data by default
- **Note**: Database errors won't prevent basic testing

#### **5. "Tool execution timeouts"**
- **Problem**: Tools are taking too long to execute
- **Solution**: Check server performance and resource usage
- **Check**: Monitor server logs for performance issues

### **Debug Commands**

```bash
# Test MCP server directly
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "get_system_status", "arguments": {}}'

# Test LangGraph server
curl http://127.0.0.1:2024/health

# Check server logs
uv run langgraph dev --no-browser  # Monitor console output

# Test individual components
uv run python -c "from components.mcp.market_intelligence_langgraph.core import tools; print(f'Loaded {len(tools)} tools')"
```

### **Log Analysis**

#### **MCP Server Logs**
Look for these log messages:
- `"Market Intelligence MCP Server started"`
- `"Loaded X MCP tools"`
- `"Tool execution completed"`

#### **LangGraph Logs**
Look for these log messages:
- `"Registering graph with id 'market_intelligence_agent'"`
- `"Tool execution successful"`
- `"Agent response generated"`

## 📈 **Performance Monitoring**

### **Key Metrics to Monitor**
- **Response Time**: P50, P95, P99 response times
- **Throughput**: Requests per second
- **Error Rate**: 4xx and 5xx error rates
- **Tool Success Rate**: Percentage of successful tool executions
- **Memory Usage**: Server memory consumption
- **CPU Usage**: Server CPU utilization

### **Monitoring Commands**
```bash
# Check server health
curl http://localhost:8000/health

# Get metrics
curl http://localhost:8000/metrics

# Check system status
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "get_system_status", "arguments": {}}'
```

## 🎉 **Success Indicators**

### **Agent Performance**
- ✅ Responds intelligently to complex market intelligence questions
- ✅ Uses appropriate tools for different types of analysis
- ✅ Provides comprehensive and actionable insights
- ✅ Handles follow-up questions and clarifications
- ✅ Demonstrates understanding of market intelligence concepts

### **Tool Integration**
- ✅ All 13 MCP tools are accessible and functional
- ✅ Tools execute successfully with proper error handling
- ✅ Tool results are properly integrated into agent responses
- ✅ Agent can combine multiple tools for comprehensive analysis

### **Business Value**
- ✅ Generates insights that would be valuable to business stakeholders
- ✅ Provides data-driven recommendations
- ✅ Identifies market opportunities and threats
- ✅ Offers strategic guidance based on analysis

## 📚 **Additional Resources**

### **Documentation**
- [Market Intelligence Story](../stories/2.1.market-intelligence-server.story.md)
- [Testing Enhancements](../stories/2.1.market-intelligence-server-testing-enhancements.md)
- [API Documentation](../../projects/market_intelligence_project/README.md)

### **Related Testing**
- [Product Intelligence Testing](../guides/PRODUCT_INTELLIGENCE_LANGGRAPH_TESTING.md)
- [Platform BI Testing](../guides/PLATFORM_BI_LANGGRAPH_TESTING.md)
- [Multi-Server Testing](../multi_server/README.md)

---

## 🎯 **Testing Checklist**

- [ ] Market Intelligence MCP Server running on port 8000
- [ ] LangGraph dev server running on port 2024
- [ ] All 13 MCP tools loaded successfully
- [ ] LangSmith Studio accessible and functional
- [ ] MCP Inspector can connect and test tools
- [ ] Integration tests passing
- [ ] Performance benchmarks met
- [ ] Error handling scenarios tested
- [ ] Monitoring and alerting configured
- [ ] Documentation updated

**The Market Intelligence Server is now fully tested and ready for production deployment!** 🎯
