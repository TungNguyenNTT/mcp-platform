# 🧠 Product Intelligence LangGraph Agent Testing Guide

## 🎯 Overview

This guide provides comprehensive instructions for testing the Product Intelligence MCP Server with LangGraph React Agent integration. The setup enables advanced manual testing through LangGraph dev server, LangSmith, and direct local testing.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph React Agent                    │
│  ┌─────────────────────────────────────────────────────────┐│
│  │  Product Intelligence Tools (8 total)                  ││
│  │  • get_product_details                                 ││
│  │  • analyze_product_performance                         ││
│  │  • find_product_opportunities                          ││
│  │  • compare_products                                    ││
│  │  • predict_product_success                             ││
│  │  • query_product_database                              ││
│  │  • get_system_health                                   ││
│  │  • get_performance_recommendations                     ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTP API Calls
┌─────────────────────────▼───────────────────────────────────┐
│              Product Intelligence MCP Server                │
│  ┌─────────────────────────────────────────────────────────┐│
│  │  FastMCP 2.x Server (8 business + technical tools)    ││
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

# Product Intelligence MCP Server Configuration
MCP_SERVER_URL=http://localhost:8000
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8000

# Optional: Database Configuration
DATABASE_URL=postgresql://localhost/product_intelligence
CLICKHOUSE_URL=http://localhost:8123
REDIS_URL=redis://localhost:6379/0

# Environment
ENVIRONMENT=development
LOG_LEVEL=info
```

## 🧪 Testing Methods

### Method 1: LangGraph Dev Server + LangSmith Studio

#### Start the Product Intelligence MCP Server
```bash
# Terminal 1: Start the Product Intelligence MCP Server
uv run python test/servers/product_intelligence/manual/start_server.py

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

Registering graph with id 'product_intelligence_agent'
```

#### Test in LangSmith Studio

1. **Access LangSmith Studio**: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
2. **Select Graph**: Choose `product_intelligence_agent`
3. **Start Testing**: Use the test cases below

### Method 2: Direct Local Testing

```bash
# Make sure MCP server is running first
uv run python test/servers/product_intelligence/manual/start_server.py

# In another terminal, test locally
export OPENAI_API_KEY="your-api-key-here"
uv run python test/integration/langgraph_agent/product_intelligence_langgraph/core.py
```

### Method 3: MCP Inspector Testing

```bash
# Start MCP server
uv run python test/servers/product_intelligence/manual/start_server.py

# In another terminal, test with MCP Inspector
npx @modelcontextprotocol/inspector
# Select 'Streamable HTTP' transport
# Enter URL: http://localhost:8000/mcp
# Click Connect and test individual tools
```

## 🎯 Test Scenarios

### 1. Product Analysis Tests

#### Basic Product Details
```
Get detailed information about product ID 'LAPTOP-DELL-XPS13' including market context and competitive analysis.
```

#### Performance Analysis
```
Analyze the performance of product 'SMARTPHONE-IPHONE15' over the last 30 days. Include sales trends, conversion rates, and optimization recommendations.
```

### 2. Business Intelligence Tests

#### Opportunity Discovery
```
Find high-potential product opportunities in the 'Electronics' category with prices between $100 and $500. Focus on growing market trends.
```

#### Market Analysis
```
What are the top product opportunities in the 'Home & Garden' category with declining competition?
```

### 3. Comparative Analysis Tests

#### Product Comparison
```
Compare 'LAPTOP-DELL-XPS13' and 'LAPTOP-MACBOOK-AIR' across performance metrics, pricing, and market positioning. Which would you recommend for a dropshipping business?
```

#### Multi-Product Analysis
```
Compare the top 3 products in the 'Fitness Equipment' category and recommend the best investment opportunity.
```

### 4. Predictive Analytics Tests

#### Success Prediction
```
Predict the success potential of a new product: 
{
  "name": "Smart Wireless Earbuds Pro",
  "category": "Electronics",
  "price": 149.99,
  "features": ["noise_cancellation", "wireless_charging", "waterproof", "long_battery"],
  "target_market": "fitness_enthusiasts"
}
```

### 5. Technical Operations Tests

#### Database Queries
```
Query the product database to find all products in the 'Sports' category with profit margins above 40%. Show the top 10 by revenue.
```

#### System Health
```
Check the current system health and provide performance optimization recommendations for our Product Intelligence platform.
```

### 6. Advanced Business Scenarios

#### Investment Analysis
```
I have $10,000 to invest in new products. Analyze the market and recommend a portfolio of 5 products with the best ROI potential. Include risk assessment.
```

#### Seasonal Opportunities
```
What products should I focus on for the upcoming holiday season? Analyze historical performance and market trends.
```

#### Competitive Intelligence
```
Analyze the competitive landscape for 'Smart Home Devices' and identify gaps where we can introduce new products.
```

## 📊 Expected Results

When testing, you should see:

### ✅ Successful Tool Integration
- Agent automatically calls appropriate Product Intelligence tools
- Tools return structured data with business insights
- Agent provides comprehensive analysis based on tool results

### ✅ Business Intelligence Capabilities
- Market context and competitive analysis
- Performance metrics and trends
- Opportunity identification with investment recommendations
- Risk assessment and optimization suggestions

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
- **Product Categories**: Electronics, Fashion, Home, Sports, etc.
- **Business Goals**: Profit maximization, risk minimization, market expansion
- **Time Horizons**: Short-term opportunities vs. long-term investments
- **Budget Constraints**: Different investment levels and risk tolerances

## 🚨 Troubleshooting

### Common Issues:

1. **"Graph not found"**
   - Ensure LangGraph dev server is running
   - Check `langgraph.json` configuration
   - Verify graph registration in logs

2. **"MCP tools failing"**
   - Confirm Product Intelligence MCP Server is running on port 8000
   - Check MCP server health: `curl http://localhost:8000/health`
   - Verify MCP endpoint: `curl http://localhost:8000/mcp`

3. **"OpenAI API errors"**
   - Verify API key is set: `echo $OPENAI_API_KEY`
   - Check API key permissions and billing
   - Try with different model (gpt-3.5-turbo vs gpt-4)

4. **"Database connection errors"**
   - Product Intelligence works with mock data by default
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
uv run python -c "from components.mcp.product_intelligence_langgraph.core import tools; print(f'Loaded {len(tools)} tools')"
```

## 🎉 Success Indicators

✅ **Product Intelligence Agent responds intelligently to business questions**  
✅ **All 8 MCP tools are accessible and functional**  
✅ **Agent provides comprehensive analysis with market insights**  
✅ **LangSmith traces show proper tool usage and reasoning**  
✅ **Business scenarios generate actionable recommendations**  
✅ **Performance analysis includes metrics and optimization suggestions**  
✅ **Opportunity discovery identifies high-potential products**  
✅ **System monitoring and health checks work correctly**

## 🚀 Next Steps

1. **Production Deployment**: Deploy to LangGraph Platform
2. **Custom Tools**: Add domain-specific business intelligence tools
3. **Integration**: Connect with real databases and external APIs
4. **Optimization**: Fine-tune prompts and improve response quality
5. **Scaling**: Add more product categories and market analysis capabilities

Your Product Intelligence LangGraph Agent is now ready for comprehensive manual testing! 🎯