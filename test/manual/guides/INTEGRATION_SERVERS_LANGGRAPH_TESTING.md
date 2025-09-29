# 🧪 Integration Servers LangGraph Testing Guide

## 📋 **Overview**

This comprehensive guide provides step-by-step instructions for testing the Integration Servers MCP server with LangGraph, including multiple testing methods and detailed test scenarios.

## 🚀 **Quick Start**

### **1. Start Integration Servers MCP Server**
```bash
# Terminal 1: Start the MCP server
uv run python test/servers/integration_servers/manual/start_server.py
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

## 🔧 **Testing Methods**

### **Method 1: LangSmith Studio (Recommended)**
- **URL**: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
- **Advantages**: Visual interface, trace analysis, easy conversation management
- **Best for**: Interactive testing, conversation flows, debugging

### **Method 2: MCP Inspector**
```bash
# Install MCP Inspector
npm install -g @modelcontextprotocol/inspector

# Start MCP Inspector
npx @modelcontextprotocol/inspector
# Select 'Streamable HTTP' transport
# Enter URL: http://localhost:8000/mcp
# Click Connect and test individual tools
```

### **Method 3: Direct API Testing**
```bash
# Test MCP server health
curl -H "Accept: text/event-stream" http://localhost:8000/mcp

# Test specific tool
curl -X POST http://localhost:8000/mcp/tools/get_system_status \
  -H "Content-Type: application/json" \
  -d '{"arguments": {}}'
```

## 🎯 **Test Scenarios**

### **Category 1: E-commerce Integration**

#### **1.1 Shopify Integration**
```
"Integrate Shopify with our system. Set up webhooks for order updates, inventory changes, and customer data synchronization. Configure the integration with our store credentials and test the connection."
```

**Expected Results:**
- Integration configuration created
- Webhooks configured for key events
- Connection test successful
- Security credentials properly handled

#### **1.2 WooCommerce Integration**
```
"Set up WooCommerce integration for our WordPress store. Configure product synchronization, order management, and customer data sync. Include webhook setup for real-time updates."
```

**Expected Results:**
- WooCommerce API connection established
- Product sync configuration
- Order management setup
- Webhook endpoints configured

#### **1.3 Multi-Platform E-commerce**
```
"Integrate both Shopify and WooCommerce platforms simultaneously. Set up cross-platform inventory synchronization and unified order management. Configure webhooks for both platforms."
```

**Expected Results:**
- Multiple platform integration
- Cross-platform data sync
- Unified management interface
- Coordinated webhook handling

### **Category 2: Payment Processing**

#### **2.1 Stripe Integration**
```
"Integrate Stripe payment processing with our e-commerce system. Set up webhooks for payment events, refunds, and subscription management. Configure secure API keys and test transactions."
```

**Expected Results:**
- Stripe API integration
- Payment webhook configuration
- Refund processing setup
- Subscription management
- Security validation

#### **2.2 PayPal Integration**
```
"Configure PayPal payment processing including Express Checkout, webhook handling for payment events, and refund processing. Set up both sandbox and production environments."
```

**Expected Results:**
- PayPal API integration
- Express Checkout setup
- Webhook event handling
- Sandbox/production configuration
- Refund processing

#### **2.3 Multi-Payment Provider**
```
"Set up both Stripe and PayPal as payment options. Configure webhook handling for both providers and implement payment method selection logic."
```

**Expected Results:**
- Multiple payment providers
- Unified webhook handling
- Payment method selection
- Cross-provider compatibility

### **Category 3: Shipping Integration**

#### **3.1 FedEx Integration**
```
"Integrate FedEx shipping with real-time rate calculation, label generation, and tracking. Configure webhooks for shipment updates and delivery notifications."
```

**Expected Results:**
- FedEx API integration
- Rate calculation setup
- Label generation capability
- Tracking webhook configuration
- Delivery notifications

#### **3.2 UPS Integration**
```
"Set up UPS shipping integration with rate shopping, label printing, and tracking capabilities. Configure webhooks for shipment status updates."
```

**Expected Results:**
- UPS API integration
- Rate shopping functionality
- Label printing setup
- Status update webhooks
- Tracking integration

#### **3.3 Multi-Carrier Shipping**
```
"Configure shipping with FedEx, UPS, and USPS. Implement rate comparison, automatic carrier selection, and unified tracking across all carriers."
```

**Expected Results:**
- Multi-carrier integration
- Rate comparison functionality
- Automatic carrier selection
- Unified tracking interface
- Cross-carrier compatibility

### **Category 4: Data Synchronization**

#### **4.1 Product Data Sync**
```
"Synchronize product data from WooCommerce to our central database. Set up automated daily sync with conflict resolution and data validation."
```

**Expected Results:**
- Product data synchronization
- Automated scheduling
- Conflict resolution
- Data validation
- Error handling

#### **4.2 Inventory Management**
```
"Set up real-time inventory synchronization across Shopify, WooCommerce, and our warehouse management system. Include low-stock alerts and automated reordering."
```

**Expected Results:**
- Real-time inventory sync
- Multi-platform coordination
- Low-stock alerts
- Automated reordering
- Inventory accuracy

#### **4.3 Customer Data Sync**
```
"Synchronize customer data across all integrated platforms. Ensure data consistency, handle duplicates, and maintain privacy compliance."
```

**Expected Results:**
- Customer data synchronization
- Duplicate handling
- Data consistency
- Privacy compliance
- Cross-platform integration

### **Category 5: Webhook Management**

#### **5.1 Order Webhooks**
```
"Create webhooks for order status updates across all integrated platforms. Include order creation, payment confirmation, shipping updates, and delivery notifications."
```

**Expected Results:**
- Order webhook configuration
- Status update handling
- Multi-platform coordination
- Event processing
- Error handling

#### **5.2 Inventory Webhooks**
```
"Set up webhooks for inventory changes including stock updates, low-stock alerts, and product availability changes across all platforms."
```

**Expected Results:**
- Inventory webhook setup
- Stock update handling
- Alert configuration
- Availability tracking
- Real-time updates

#### **5.3 Customer Webhooks**
```
"Configure webhooks for customer events including registration, profile updates, and subscription changes. Ensure proper data handling and privacy compliance."
```

**Expected Results:**
- Customer webhook configuration
- Event handling
- Privacy compliance
- Data validation
- Cross-platform sync

### **Category 6: Integration Monitoring**

#### **6.1 Health Monitoring**
```
"Set up comprehensive monitoring for all integrations including API health checks, webhook delivery status, and performance metrics."
```

**Expected Results:**
- Health monitoring setup
- API status checks
- Webhook delivery tracking
- Performance metrics
- Alert configuration

#### **6.2 Performance Analysis**
```
"Analyze integration performance including response times, error rates, and throughput. Provide optimization recommendations."
```

**Expected Results:**
- Performance analysis
- Response time tracking
- Error rate monitoring
- Throughput analysis
- Optimization recommendations

#### **6.3 Error Handling**
```
"Test error handling scenarios including API failures, webhook timeouts, and data validation errors. Verify proper error recovery and alerting."
```

**Expected Results:**
- Error scenario testing
- Recovery mechanisms
- Alert configuration
- Error logging
- Graceful degradation

### **Category 7: Security and Compliance**

#### **7.1 API Security**
```
"Verify API security including authentication, authorization, data encryption, and secure credential storage across all integrations."
```

**Expected Results:**
- Authentication verification
- Authorization checks
- Data encryption
- Secure credential storage
- Security validation

#### **7.2 Data Privacy**
```
"Ensure data privacy compliance including GDPR, CCPA, and other regulations. Verify data handling, retention, and deletion policies."
```

**Expected Results:**
- Privacy compliance verification
- Data handling policies
- Retention management
- Deletion procedures
- Regulatory compliance

### **Category 8: System Integration**

#### **8.1 End-to-End Testing**
```
"Perform complete end-to-end testing of the integration flow from order creation through payment processing to shipping and delivery."
```

**Expected Results:**
- Complete flow testing
- Order processing
- Payment handling
- Shipping integration
- Delivery tracking

#### **8.2 Load Testing**
```
"Test system performance under load including high-volume order processing, concurrent webhook handling, and database performance."
```

**Expected Results:**
- Load testing completion
- Performance validation
- Concurrent handling
- Database performance
- Scalability verification

## 🔍 **Troubleshooting**

### **Common Issues and Solutions**

#### **1. "Graph not found" in LangGraph**
- **Problem**: LangGraph can't find the integration_servers_agent graph
- **Solution**: Ensure LangGraph dev server is running and graph is registered
- **Check**: Look for "Registering graph with id 'integration_servers_agent'" in logs

#### **2. "MCP tools failing"**
- **Problem**: MCP tools are not loading or responding
- **Solution**: Confirm Integration Servers MCP Server is running on port 8000
- **Check**: `curl -H "Accept: text/event-stream" http://localhost:8000/mcp`

#### **3. "OpenAI API errors"**
- **Problem**: OpenAI API calls are failing
- **Solution**: Verify API key is set and has proper permissions
- **Check**: `echo $OPENAI_API_KEY`

#### **4. "Database connection errors"**
- **Problem**: Database operations are failing
- **Solution**: Integration Servers works with mock data by default
- **Note**: Database errors won't prevent basic testing

#### **5. "Webhook delivery failures"**
- **Problem**: Webhooks are not being delivered
- **Solution**: Check webhook URLs and network connectivity
- **Check**: Verify webhook endpoints are accessible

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
uv run python -c "from components.mcp.integration_servers.core import IntegrationService; print('Service loaded successfully')"

# Test LangGraph agent
uv run python -c "from components.mcp.integration_servers_langgraph.core import IntegrationServersAgent; print('Agent loaded successfully')"
```

## 📊 **Success Indicators**

### **✅ Integration Servers Agent Success Criteria**

- **Intelligent Responses**: Agent responds intelligently to business questions
- **Tool Usage**: All 13 MCP tools are accessible and functional
- **Comprehensive Analysis**: Agent provides detailed integration analysis with insights
- **LangSmith Traces**: Proper tool usage and reasoning visible in traces
- **Actionable Recommendations**: Business scenarios generate practical recommendations
- **E-commerce Integration**: Platform setup and webhook configuration working
- **Payment Processing**: Secure processing and event handling functional
- **Shipping Integration**: Real-time tracking and rate calculation working
- **Data Synchronization**: Consistent data across platforms
- **System Monitoring**: Health checks and performance monitoring working

### **📈 Performance Benchmarks**

- **MCP Server Startup**: < 2 seconds
- **Tool Loading**: < 1 second for 13 tools
- **LangGraph Agent Creation**: < 500ms
- **Tool Execution**: < 100ms for business operations
- **Webhook Processing**: < 200ms for webhook delivery
- **Data Sync**: < 5 seconds for batch synchronization

## 🚀 **Next Steps**

1. **Complete All Test Scenarios**: Run through all 8 categories of test scenarios
2. **Performance Validation**: Verify all performance benchmarks are met
3. **Error Handling**: Test error scenarios and recovery mechanisms
4. **Security Validation**: Verify security and compliance requirements
5. **Documentation**: Update documentation with test results and findings

## 📝 **Testing Checklist**

- [ ] MCP Server running on port 8000
- [ ] LangGraph dev server running on port 2024
- [ ] All 13 MCP tools loaded successfully
- [ ] LangSmith Studio accessible and functional
- [ ] MCP Inspector can connect and test tools
- [ ] E-commerce integration scenarios tested
- [ ] Payment processing scenarios tested
- [ ] Shipping integration scenarios tested
- [ ] Data synchronization scenarios tested
- [ ] Webhook management scenarios tested
- [ ] Integration monitoring scenarios tested
- [ ] Security and compliance scenarios tested
- [ ] System integration scenarios tested
- [ ] Performance benchmarks met
- [ ] Error handling scenarios tested
- [ ] Documentation updated

---

**The Integration Servers MCP Server is now ready for comprehensive testing!** 🎯
