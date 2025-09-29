# 🧪 Manual Testing Examples - MCP Platform

## 📋 **Overview**

This document provides comprehensive examples of manual testing for MCP servers using various testing tools and methods. These examples demonstrate real-world testing scenarios and best practices.

## 🔍 **MCP Inspector Testing Examples**

### **Product Intelligence Server** 🧠

#### **1. Tool Discovery and Documentation**
```bash
# Start the server
uv run python test/servers/product_intelligence/manual/start_server.py

# Launch MCP Inspector
npx @modelcontextprotocol/inspector

# Configuration
- Transport: Streamable HTTP
- URL: http://localhost:8000/mcp
- Headers: Accept: text/event-stream
```

**Expected Results**:
- ✅ 13 tools discoverable
- ✅ Clear tool descriptions
- ✅ Proper parameter documentation
- ✅ Tool categories correctly assigned

#### **2. Tool Execution Examples**

**Basic Product Details**:
```json
{
  "tool": "get_product_details",
  "input": {
    "product_id": "LAPTOP-DELL-XPS13"
  },
  "expected": {
    "id": "LAPTOP-DELL-XPS13",
    "name": "Dell XPS 13 Laptop",
    "price": 1299.99,
    "category": "Electronics",
    "ai_insights": "High-performance laptop with excellent build quality",
    "recommendations": ["Great for professionals", "Good battery life"]
  }
}
```

**Performance Analysis**:
```json
{
  "tool": "analyze_product_performance",
  "input": {
    "product_id": "SMARTPHONE-IPHONE15",
    "time_period": "30d"
  },
  "expected": {
    "performance_metrics": {
      "views": 15420,
      "clicks": 3240,
      "conversions": 180,
      "revenue": 234000
    },
    "trends": "Increasing performance over time",
    "recommendations": ["Optimize pricing", "Improve marketing"]
  }
}
```

**Opportunity Discovery**:
```json
{
  "tool": "find_product_opportunities",
  "input": {
    "category": "Electronics",
    "limit": 5
  },
  "expected": [
    {
      "product_id": "SMART-WATCH-PRO",
      "opportunity_score": 0.92,
      "market_potential": "High",
      "investment_required": 50000,
      "expected_roi": 2.3
    }
  ]
}
```

#### **3. Error Handling Examples**

**Invalid Product ID**:
```json
{
  "tool": "get_product_details",
  "input": {
    "product_id": "INVALID-ID-12345"
  },
  "expected_error": {
    "code": "PRODUCT_NOT_FOUND",
    "message": "Product with ID 'INVALID-ID-12345' not found",
    "details": {
      "product_id": "INVALID-ID-12345",
      "timestamp": "2024-12-19T10:30:00Z"
    }
  }
}
```

**Missing Required Parameters**:
```json
{
  "tool": "analyze_product_performance",
  "input": {},
  "expected_error": {
    "code": "MISSING_PARAMETER",
    "message": "Required parameter 'product_id' is missing",
    "details": {
      "missing_parameters": ["product_id"],
      "required_parameters": ["product_id", "time_period"]
    }
  }
}
```

### **Greet API Server** 👋

#### **1. Basic Greeting Examples**

**English Greeting**:
```json
{
  "tool": "greet",
  "input": {
    "name": "John",
    "language": "en"
  },
  "expected": {
    "message": "Hello, John! Welcome to our service!",
    "language": "en",
    "timestamp": "2024-12-19T10:30:00Z"
  }
}
```

**Spanish Greeting**:
```json
{
  "tool": "greet",
  "input": {
    "name": "Maria",
    "language": "es"
  },
  "expected": {
    "message": "¡Hola, Maria! ¡Bienvenida a nuestro servicio!",
    "language": "es",
    "timestamp": "2024-12-19T10:30:00Z"
  }
}
```

**French Greeting**:
```json
{
  "tool": "greet",
  "input": {
    "name": "Pierre",
    "language": "fr"
  },
  "expected": {
    "message": "Bonjour, Pierre! Bienvenue dans notre service!",
    "language": "fr",
    "timestamp": "2024-12-19T10:30:00Z"
  }
}
```

#### **2. Error Handling Examples**

**Unsupported Language**:
```json
{
  "tool": "greet",
  "input": {
    "name": "Test",
    "language": "xyz"
  },
  "expected_error": {
    "code": "UNSUPPORTED_LANGUAGE",
    "message": "Language 'xyz' is not supported",
    "supported_languages": ["en", "es", "fr", "de", "it"]
  }
}
```

## 🧠 **LangGraph Agent Testing Examples**

### **Product Intelligence Agent** 🧠

#### **1. Conversational Testing Examples**

**Basic Product Query**:
```
User: "Get information about product LAPTOP-DELL-XPS13"

Expected Agent Response:
"I'll get detailed information about the Dell XPS 13 laptop for you."

[Agent calls get_product_details tool]

"Here's what I found about the Dell XPS 13:

📱 Product: Dell XPS 13 Laptop
💰 Price: $1,299.99
📂 Category: Electronics
⭐ AI Insights: High-performance laptop with excellent build quality
💡 Recommendations: Great for professionals, Good battery life

This laptop is perfect for professionals who need a portable, high-performance device."
```

**Performance Analysis Query**:
```
User: "Analyze the performance of product SMARTPHONE-IPHONE15 over the last 30 days"

Expected Agent Response:
"I'll analyze the performance of the iPhone 15 over the last 30 days for you."

[Agent calls analyze_product_performance tool]

"Here's the performance analysis for the iPhone 15:

📊 Performance Metrics (Last 30 Days):
• Views: 15,420
• Clicks: 3,240
• Conversions: 180
• Revenue: $234,000

📈 Trends: Increasing performance over time
💡 Recommendations: Optimize pricing, Improve marketing

The iPhone 15 is showing strong performance with a 21% conversion rate and growing revenue."
```

**Business Intelligence Query**:
```
User: "What are the top product opportunities in the Electronics category?"

Expected Agent Response:
"I'll find the best product opportunities in the Electronics category for you."

[Agent calls find_product_opportunities tool]

"Here are the top product opportunities in Electronics:

🥇 Smart Watch Pro
• Opportunity Score: 92%
• Market Potential: High
• Investment Required: $50,000
• Expected ROI: 2.3x

🥈 Wireless Earbuds Pro
• Opportunity Score: 87%
• Market Potential: High
• Investment Required: $30,000
• Expected ROI: 2.1x

🥉 Smart Home Hub
• Opportunity Score: 84%
• Market Potential: Medium
• Investment Required: $40,000
• Expected ROI: 1.9x

I recommend focusing on the Smart Watch Pro for the highest potential return."
```

#### **2. Business Workflow Examples**

**Complete Product Analysis Workflow**:
```
User: "I want to analyze product LAPTOP-DELL-XPS13 for investment potential"

Expected Agent Workflow:
1. Get product details
2. Analyze performance
3. Find similar opportunities
4. Compare with competitors
5. Provide investment recommendation

Agent Response:
"I'll conduct a comprehensive analysis of the Dell XPS 13 for investment potential."

[Step 1: Get product details]
[Step 2: Analyze performance]
[Step 3: Find opportunities]
[Step 4: Compare products]
[Step 5: Predict success]

"Based on my comprehensive analysis:

📱 Product: Dell XPS 13 Laptop
💰 Price: $1,299.99
📊 Performance: Strong (21% conversion rate)
🎯 Market Position: Competitive
💡 Investment Recommendation: MODERATE

The Dell XPS 13 shows solid performance but faces strong competition. Consider it for a balanced portfolio with moderate risk."
```

**Investment Portfolio Analysis**:
```
User: "I have $10,000 to invest in new products. What's the best portfolio?"

Expected Agent Workflow:
1. Find top opportunities
2. Analyze market trends
3. Calculate risk/return ratios
4. Recommend portfolio allocation

Agent Response:
"I'll help you create an optimal investment portfolio with your $10,000 budget."

[Agent analyzes multiple products and market trends]

"Here's your recommended $10,000 investment portfolio:

🎯 Portfolio Allocation:
• Smart Watch Pro: $4,000 (40%) - High growth potential
• Wireless Earbuds: $3,000 (30%) - Stable performer
• Smart Home Hub: $2,000 (20%) - Emerging market
• Fitness Tracker: $1,000 (10%) - Diversification

📊 Expected Returns:
• Total Investment: $10,000
• Expected ROI: 2.1x
• Risk Level: Moderate
• Time Horizon: 6-12 months

This portfolio balances growth potential with risk management."
```

#### **3. Error Handling Examples**

**Invalid Product Query**:
```
User: "Get information about product INVALID-ID-12345"

Expected Agent Response:
"I tried to get information about product INVALID-ID-12345, but it doesn't exist in our database.

[Agent shows error handling]

Let me help you find similar products instead. What type of product are you looking for? I can search our database for available options."
```

**Ambiguous Query**:
```
User: "Tell me about stuff"

Expected Agent Response:
"I'd be happy to help, but could you be more specific? I can help you with:

• Product information and analysis
• Market opportunities and trends
• Performance metrics and insights
• Investment recommendations
• Competitive analysis

What specific information would you like to know about?"
```

### **Greet API Agent** 👋

#### **1. Conversational Testing Examples**

**Basic Greeting**:
```
User: "Hello, my name is Sarah"

Expected Agent Response:
"Hello, Sarah! Welcome to our service! How can I help you today?"

[Agent calls greet tool with name "Sarah" and language "en"]
```

**Multi-language Greeting**:
```
User: "Can you greet me in French? My name is Pierre"

Expected Agent Response:
"Bonjour, Pierre! Bienvenue dans notre service! Comment puis-je vous aider aujourd'hui?"

[Agent calls greet tool with name "Pierre" and language "fr"]
```

**Language Preference**:
```
User: "I prefer Spanish. My name is Maria"

Expected Agent Response:
"¡Hola, Maria! ¡Bienvenida a nuestro servicio! ¿Cómo puedo ayudarte hoy?"

[Agent calls greet tool with name "Maria" and language "es"]
```

## 🔌 **Direct API Testing Examples**

### **Product Intelligence Server** 🧠

#### **1. HTTP Endpoint Testing**

**Health Check**:
```bash
curl -H "Accept: text/event-stream" http://localhost:8000/health

Expected Response:
{
  "status": "healthy",
  "timestamp": "2024-12-19T10:30:00Z",
  "version": "1.0.0",
  "uptime": 3600
}
```

**MCP Protocol Test**:
```bash
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {}
  }'

Expected Response:
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": [
      {
        "name": "get_product_details",
        "description": "Get detailed product information",
        "inputSchema": {...}
      }
    ]
  }
}
```

**Tool Execution Test**:
```bash
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "get_product_details",
      "arguments": {
        "product_id": "LAPTOP-DELL-XPS13"
      }
    }
  }'

Expected Response:
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Product details for LAPTOP-DELL-XPS13..."
      }
    ]
  }
}
```

#### **2. Error Handling Examples**

**Invalid Tool Name**:
```bash
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "invalid_tool_name",
      "arguments": {}
    }
  }'

Expected Response:
{
  "jsonrpc": "2.0",
  "id": 3,
  "error": {
    "code": -32601,
    "message": "Tool not found: invalid_tool_name"
  }
}
```

**Missing Parameters**:
```bash
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "get_product_details",
      "arguments": {}
    }
  }'

Expected Response:
{
  "jsonrpc": "2.0",
  "id": 4,
  "error": {
    "code": -32602,
    "message": "Missing required parameter: product_id"
  }
}
```

### **Greet API Server** 👋

#### **1. HTTP Endpoint Testing**

**Health Check**:
```bash
curl -H "Accept: text/event-stream" http://localhost:8001/health

Expected Response:
{
  "status": "healthy",
  "timestamp": "2024-12-19T10:30:00Z",
  "version": "1.0.0",
  "uptime": 1800
}
```

**Greeting API Test**:
```bash
curl -X POST http://localhost:8001/greet \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John",
    "language": "en"
  }'

Expected Response:
{
  "message": "Hello, John! Welcome to our service!",
  "language": "en",
  "timestamp": "2024-12-19T10:30:00Z"
}
```

## 🌐 **Multi-Server Testing Examples**

### **Cross-Server Communication** 🔗

#### **1. Product Intelligence + Greet API Workflow**

**Scenario**: User wants product information with personalized greeting

```bash
# Start both servers
uv run python test/servers/product_intelligence/manual/start_server.py &
uv run python test/servers/greet_api/manual/start_server.py &

# Test cross-server workflow
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "get_product_details",
      "arguments": {
        "product_id": "LAPTOP-DELL-XPS13"
      }
    }
  }'

# Then get personalized greeting
curl -X POST http://localhost:8001/greet \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Product Analyst",
    "language": "en"
  }'
```

**Expected Workflow**:
1. Product Intelligence server provides product details
2. Greet API server provides personalized greeting
3. Combined response includes both product information and greeting

#### **2. Service Discovery Testing**

**Test Service Discovery**:
```bash
# Test if servers can discover each other
curl http://localhost:8000/services/discovery
curl http://localhost:8001/services/discovery

# Test load balancing
curl http://localhost:8000/health
curl http://localhost:8001/health
```

**Expected Results**:
- ✅ Both servers are discoverable
- ✅ Load balancing works correctly
- ✅ Service health is monitored
- ✅ Cross-server communication is established

## 📊 **Performance Testing Examples**

### **Load Testing** ⚡

#### **1. Concurrent User Testing**

**Test Script**:
```bash
# Test concurrent requests to Product Intelligence server
for i in {1..10}; do
  curl -X POST http://localhost:8000/mcp \
    -H "Content-Type: application/json" \
    -H "Accept: text/event-stream" \
    -d '{
      "jsonrpc": "2.0",
      "id": '$i',
      "method": "tools/call",
      "params": {
        "name": "get_product_details",
        "arguments": {
          "product_id": "TEST-PRODUCT-'$i'"
        }
      }
    }' &
done
wait
```

**Expected Results**:
- ✅ All requests complete successfully
- ✅ Response times < 100ms per request
- ✅ No errors or timeouts
- ✅ Server remains stable

#### **2. Memory Usage Testing**

**Monitor Memory Usage**:
```bash
# Monitor server memory usage during load
ps aux | grep python | grep start_server
top -p $(pgrep -f start_server)
```

**Expected Results**:
- ✅ Memory usage < 512MB per server
- ✅ No memory leaks detected
- ✅ Memory usage stabilizes under load
- ✅ Garbage collection works properly

## 🔒 **Security Testing Examples**

### **Input Validation Testing** 🛡️

#### **1. SQL Injection Testing**

**Test SQL Injection Attempts**:
```bash
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "get_product_details",
      "arguments": {
        "product_id": "'; DROP TABLE products; --"
      }
    }
  }'
```

**Expected Results**:
- ✅ Input is properly sanitized
- ✅ No SQL injection occurs
- ✅ Error response is safe and informative
- ✅ Database remains intact

#### **2. XSS Testing**

**Test XSS Attempts**:
```bash
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "get_product_details",
      "arguments": {
        "product_id": "<script>alert('xss')</script>"
      }
    }
  }'
```

**Expected Results**:
- ✅ Input is properly escaped
- ✅ No XSS execution occurs
- ✅ Response is safe for display
- ✅ Security headers are present

## 🎯 **Testing Success Criteria**

### **MCP Inspector Testing** ✅
- **Tool Discovery**: 100% of tools discoverable and documented
- **Tool Execution**: 100% of tools executable with valid inputs
- **Error Handling**: All error scenarios handled gracefully
- **Protocol Compliance**: Full MCP protocol compliance

### **LangGraph Agent Testing** ✅
- **Conversational Flow**: Natural language interactions work correctly
- **Business Workflows**: Complete business processes execute successfully
- **Tool Integration**: Agent properly uses MCP tools
- **Error Recovery**: Agent handles errors gracefully

### **Direct API Testing** ✅
- **HTTP Endpoints**: All endpoints respond correctly
- **Authentication**: Security mechanisms work properly
- **Error Responses**: Error handling is consistent and helpful
- **Performance**: Response times meet requirements

### **Multi-Server Testing** ✅
- **Server Coordination**: Cross-server communication works
- **Data Flow**: Data flows correctly between servers
- **Service Discovery**: Services can discover each other
- **Load Balancing**: Load distribution works properly

---

## 🚀 **Getting Started with Manual Testing**

### **Quick Start Guide**
1. **Choose Your Testing Method**: MCP Inspector, LangGraph Agent, or Direct API
2. **Start the MCP Server**: Use the appropriate startup script
3. **Follow the Examples**: Use the examples above as templates
4. **Validate Results**: Ensure all tests pass successfully
5. **Document Findings**: Record any issues or improvements

### **Testing Tools**
- **MCP Inspector**: `npx @modelcontextprotocol/inspector`
- **LangGraph Dev Server**: `uv run langgraph dev --no-browser`
- **Direct API Testing**: `curl` commands and custom scripts
- **Multi-Server Testing**: `test/servers/multi_server/test_all_servers.py`

### **Best Practices**
1. **Start Simple**: Begin with basic connectivity and tool discovery
2. **Progressive Complexity**: Move from simple to complex scenarios
3. **Real-World Focus**: Test actual user workflows and business processes
4. **Error Scenarios**: Test error handling and edge cases
5. **Performance Validation**: Monitor performance during testing

---

**Remember**: Manual testing provides human insight and validation that complements automated testing! 🎯
