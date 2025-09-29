# 🧠 Platform BI LangGraph Agent Testing Guide

## 🎯 Overview

This guide provides comprehensive instructions for testing the Platform BI MCP Server with LangGraph React Agent integration. The setup enables advanced manual testing through LangGraph dev server, LangSmith, and direct local testing.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph React Agent                    │
│  ┌─────────────────────────────────────────────────────────┐│
│  │  Platform BI Tools (13 total)                         ││
│  │  • get_sales_dashboard                                 ││
│  │  • analyze_revenue_trends                              ││
│  │  • get_customer_analytics                              ││
│  │  • calculate_roi                                       ││
│  │  • generate_business_report                            ││
│  │  • query_sales_data                                    ││
│  │  • update_analytics_metrics                            ││
│  │  • sync_business_data                                  ││
│  │  • get_metrics_summary                                 ││
│  │  • get_performance_recommendations                     ││
│  │  • get_health_status                                   ││
│  │  • get_alerts                                          ││
│  │  • get_system_status                                   ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTP API Calls
┌─────────────────────────▼───────────────────────────────────┐
│              Platform BI MCP Server                        │
│  ┌─────────────────────────────────────────────────────────┐│
│  │  FastMCP 2.x Server (13 business + technical tools)   ││
│  │  • Business Logic Components                           ││
│  │  • Database Integration (PostgreSQL + ClickHouse)     ││
│  │  • Caching Layer (Redis)                               ││
│  │  • Analytics Engine                                    ││
│  │  • Monitoring & Observability                          ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

## 🛠️ Setup Instructions

### Step 1: Install Dependencies

```bash
# Install LangGraph and related dependencies
uv sync

# Verify installation
uv run python -c "import langgraph; print('LangGraph installed successfully')"
```

### Step 2: Environment Configuration

Create/update `.env` file with your API keys:

```bash
# OpenAI API Key (required)
OPENAI_API_KEY=your-openai-api-key-here

# Platform BI MCP Server Configuration
MCP_SERVER_URL=http://localhost:8000
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8000

# Optional: Database Configuration
DATABASE_URL=postgresql://localhost/platform_bi
CLICKHOUSE_URL=http://localhost:8123
REDIS_URL=redis://localhost:6379/0

# Environment
ENVIRONMENT=development
LOG_LEVEL=info
```

## 🧪 Testing Methods

### Method 1: LangGraph Dev Server + LangSmith Studio

#### Start the Platform BI MCP Server
```bash
# Terminal 1: Start the Platform BI MCP Server
uv run python test/servers/platform_bi/manual/start_server.py

# Alternative: Start all MCP servers for comprehensive testing
uv run python test/manual/scripts/start_all_servers.py
```

#### Start LangGraph Dev Server
```bash
# Terminal 2: Start LangGraph dev server
export OPENAI_API_KEY="your-api-key-here"
uv run langgraph dev --no-browser
```

Expected output:
```
Welcome to
╦  ┌─┐┌┐┌┌─┐╔═╗┬─┐┌─┐┌─┐┬ ┬
║  ├─┤││││ ┬║ ╦├┬┘├─┤├─┘├─┤
╩═╝┴ ┴┘└┘└─┘╚═╝┴└─┴ ┴┴  ┴ ┴

- 🚀 API: http://127.0.0.1:2024
- 🎨 Studio UI: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
- 📚 API Docs: http://127.0.0.1:2024/docs

Registering graph with id 'platform_bi_agent'
```

#### Test in LangSmith Studio

1. **Access LangSmith Studio**: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
2. **Select Graph**: Choose `platform_bi_agent`
3. **Start Testing**: Use the test cases below

### Method 2: Direct Local Testing

```bash
# Make sure MCP server is running first
uv run python test/servers/platform_bi/manual/start_server.py

# In another terminal, test locally
export OPENAI_API_KEY="your-api-key-here"
uv run python test/integration/langgraph_agent/test_platform_bi_agent.py
```

### Method 3: MCP Inspector Testing

```bash
# Start MCP server
uv run python test/servers/platform_bi/manual/start_server.py

# In another terminal, test with MCP Inspector
npx @modelcontextprotocol/inspector
# Select 'Streamable HTTP' transport
# Enter URL: http://localhost:8000/mcp
# Click Connect and test individual tools
```

## 🎯 Test Scenarios

### 1. Sales Analytics Tests

#### Sales Dashboard Analysis
```
Get a comprehensive sales dashboard for December 2024. Include revenue trends, top products, customer segments, and performance metrics.
```

#### Revenue Analysis with Forecasting
```
Analyze revenue trends for Q4 2024 and provide a 30-day forecast with growth recommendations and market insights.
```

#### Sales Performance Deep Dive
```
Analyze sales performance for the last 3 months. Focus on conversion rates, average order values, and identify optimization opportunities.
```

### 2. Customer Analytics Tests

#### Customer Segmentation Analysis
```
Analyze customer behavior and provide segmentation insights. Include lifetime value analysis, churn prediction, and retention strategies.
```

#### Customer Journey Analysis
```
Map the customer journey for high-value customers. Identify key touchpoints, conversion factors, and optimization opportunities.
```

#### Churn Prediction and Prevention
```
Identify customers at risk of churning and provide specific retention strategies. Include ML predictions and actionable recommendations.
```

### 3. Revenue Optimization Tests

#### Revenue Growth Opportunities
```
Identify revenue growth opportunities for the next quarter. Include market analysis, investment recommendations, and risk assessment.
```

#### Pricing Strategy Analysis
```
Analyze current pricing strategies and recommend optimizations. Include competitive analysis and revenue impact projections.
```

#### Revenue Forecasting
```
Provide detailed revenue forecasting for the next 6 months. Include different scenarios and confidence intervals.
```

### 4. ROI and Investment Analysis Tests

#### Campaign ROI Analysis
```
Calculate ROI for all marketing campaigns in December 2024. Compare performance and recommend budget allocation for next month.
```

#### Investment Portfolio Analysis
```
I have $50,000 to invest in business growth. Analyze opportunities and recommend a portfolio with the best ROI potential.
```

#### Cost-Benefit Analysis
```
Analyze the cost-benefit of implementing a new customer retention program. Include ROI calculations and implementation timeline.
```

### 5. Business Intelligence Tests

#### Executive Dashboard
```
Create an executive dashboard summary for the board meeting. Include key metrics, trends, and strategic recommendations.
```

#### Competitive Analysis
```
Analyze our competitive position in the market. Include market share, growth rates, and competitive advantages.
```

#### Market Opportunity Assessment
```
Identify new market opportunities for business expansion. Include market size, competition, and entry strategies.
```

### 6. Advanced Analytics Tests

#### Predictive Analytics
```
Use predictive analytics to forecast business performance for the next quarter. Include revenue, customer growth, and market trends.
```

#### Anomaly Detection
```
Identify any anomalies in our business data that might indicate opportunities or risks. Provide detailed analysis and recommendations.
```

#### Performance Benchmarking
```
Benchmark our performance against industry standards. Identify areas for improvement and best practices to implement.
```

### 7. Technical Operations Tests

#### Database Queries
```
Query the sales database to find the top 10 products by revenue in the last 30 days. Include profit margins and growth rates.
```

#### System Health Monitoring
```
Check the current system health and provide performance optimization recommendations for our Platform BI infrastructure.
```

#### Data Quality Assessment
```
Assess the quality of our business data and identify any issues that might affect analytics accuracy.
```

### 8. Business Report Generation Tests

#### Monthly Business Report
```
Generate a comprehensive monthly business report for December 2024. Include executive summary, detailed analysis, and recommendations.
```

#### Quarterly Performance Review
```
Create a quarterly performance review with year-over-year comparisons, trend analysis, and strategic recommendations.
```

#### Annual Business Summary
```
Generate an annual business summary with key achievements, challenges, and strategic recommendations for the next year.
```

## 📊 Expected Results

When testing, you should see:

### ✅ Successful Tool Integration
- Agent automatically calls appropriate Platform BI tools
- Tools return structured data with business insights
- Agent provides comprehensive analysis based on tool results

### ✅ Business Intelligence Capabilities
- Sales analytics with revenue trends and performance metrics
- Customer segmentation with behavioral insights
- ROI analysis with investment recommendations
- Revenue forecasting with growth opportunities
- Business reports with actionable insights

### ✅ Technical Functionality
- Database queries execute successfully
- System health monitoring works
- Performance recommendations are actionable
- Error handling is graceful

## 🔍 Advanced Testing Features

### LangSmith Trace Analysis

In LangSmith Studio, you can:
1. **View Complete Traces**: See every tool call and reasoning step
2. **Performance Metrics**: Monitor response times and token usage
3. **Error Analysis**: Debug failures and improve prompts
4. **Agent Behavior**: Understand decision-making patterns

### Custom Test Scenarios

Create your own test scenarios based on:
- **Business Goals**: Revenue growth, cost optimization, market expansion
- **Time Horizons**: Short-term opportunities vs. long-term strategies
- **Budget Constraints**: Different investment levels and risk tolerances
- **Market Segments**: Different customer segments and product categories

## 🚨 Troubleshooting

### Common Issues:

1. **"Graph not found"**
   - Ensure LangGraph dev server is running
   - Check `langgraph.json` configuration
   - Verify graph registration in logs

2. **"MCP tools failing"**
   - Confirm Platform BI MCP Server is running on port 8000
   - Check MCP server health: `curl http://localhost:8000/health`
   - Verify MCP endpoint: `curl http://localhost:8000/mcp`

3. **"OpenAI API errors"**
   - Verify API key is set: `echo $OPENAI_API_KEY`
   - Check API key permissions and billing
   - Try with different model (gpt-3.5-turbo vs gpt-4)

4. **"Database connection errors"**
   - Platform BI works with mock data by default
   - Database errors won't prevent basic testing
   - Check database configuration if using real databases

### Debug Commands:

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
uv run python -c "from components.mcp.platform_bi_langgraph.core import tools; print(f'Loaded {len(tools)} tools')"
```

## 🎉 Success Indicators

✅ **Platform BI Agent responds intelligently to business questions**  
✅ **All 13 MCP tools are accessible and functional**  
✅ **Agent provides comprehensive business analysis with insights**  
✅ **LangSmith traces show proper tool usage and reasoning**  
✅ **Business scenarios generate actionable recommendations**  
✅ **Sales analytics include trends and optimization suggestions**  
✅ **Customer analytics identify segments and behavioral patterns**  
✅ **ROI analysis provides investment recommendations**  
✅ **Revenue forecasting includes growth opportunities**  
✅ **System monitoring and health checks work correctly**

## 🚀 Next Steps

1. **Production Deployment**: Deploy to LangGraph Platform
2. **Custom Tools**: Add domain-specific business intelligence tools
3. **Integration**: Connect with real databases and external APIs
4. **Optimization**: Fine-tune prompts and improve response quality
5. **Scaling**: Add more business categories and market analysis capabilities

Your Platform BI LangGraph Agent is now ready for comprehensive manual testing! 🎯
