-- Dropshipping Automation Database Schema
-- PostgreSQL initialization script

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create database if not exists (handled by Docker)
-- CREATE DATABASE dropshipping_automation;

-- Automation workflows table
CREATE TABLE automation_workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_name VARCHAR(255) NOT NULL,
    workflow_type VARCHAR(100) NOT NULL,
    workflow_description TEXT,
    workflow_config JSONB NOT NULL,
    workflow_status VARCHAR(20) NOT NULL DEFAULT 'draft',
    is_active BOOLEAN DEFAULT TRUE,
    created_by UUID NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    workflow_data JSONB
);

-- Platform integrations table
CREATE TABLE platform_integrations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_name VARCHAR(255) NOT NULL,
    platform_type VARCHAR(100) NOT NULL,
    integration_config JSONB NOT NULL,
    credentials JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_sync TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    integration_data JSONB
);

-- Workflow executions table
CREATE TABLE workflow_executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID REFERENCES automation_workflows(id),
    execution_status VARCHAR(20) NOT NULL,
    execution_started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    execution_completed_at TIMESTAMP WITH TIME ZONE,
    execution_results JSONB,
    error_details JSONB,
    created_by UUID NOT NULL,
    execution_data JSONB
);

-- Process optimization rules table
CREATE TABLE process_optimization_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rule_name VARCHAR(255) NOT NULL,
    rule_type VARCHAR(100) NOT NULL,
    rule_conditions JSONB NOT NULL,
    rule_actions JSONB NOT NULL,
    rule_priority INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    rule_data JSONB
);

-- Exception handling rules table
CREATE TABLE exception_handling_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rule_name VARCHAR(255) NOT NULL,
    exception_type VARCHAR(100) NOT NULL,
    exception_conditions JSONB NOT NULL,
    handling_actions JSONB NOT NULL,
    escalation_level INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    rule_data JSONB
);

-- Automation tasks table
CREATE TABLE automation_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_name VARCHAR(255) NOT NULL,
    task_type VARCHAR(100) NOT NULL,
    task_config JSONB NOT NULL,
    task_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    scheduled_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    task_results JSONB,
    error_details JSONB,
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Platform data sync table
CREATE TABLE platform_data_sync (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_id UUID REFERENCES platform_integrations(id),
    sync_type VARCHAR(50) NOT NULL,
    sync_status VARCHAR(20) NOT NULL,
    records_processed INTEGER DEFAULT 0,
    records_successful INTEGER DEFAULT 0,
    records_failed INTEGER DEFAULT 0,
    sync_started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    sync_completed_at TIMESTAMP WITH TIME ZONE,
    sync_results JSONB,
    error_details JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX idx_automation_workflows_status ON automation_workflows(workflow_status);
CREATE INDEX idx_automation_workflows_type ON automation_workflows(workflow_type);
CREATE INDEX idx_automation_workflows_active ON automation_workflows(is_active);
CREATE INDEX idx_automation_workflows_created_at ON automation_workflows(created_at);

CREATE INDEX idx_platform_integrations_active ON platform_integrations(is_active);
CREATE INDEX idx_platform_integrations_type ON platform_integrations(platform_type);
CREATE INDEX idx_platform_integrations_last_sync ON platform_integrations(last_sync);

CREATE INDEX idx_workflow_executions_workflow_id ON workflow_executions(workflow_id);
CREATE INDEX idx_workflow_executions_status ON workflow_executions(execution_status);
CREATE INDEX idx_workflow_executions_started_at ON workflow_executions(execution_started_at);

CREATE INDEX idx_process_optimization_rules_active ON process_optimization_rules(is_active);
CREATE INDEX idx_process_optimization_rules_type ON process_optimization_rules(rule_type);
CREATE INDEX idx_process_optimization_rules_priority ON process_optimization_rules(rule_priority);

CREATE INDEX idx_exception_handling_rules_active ON exception_handling_rules(is_active);
CREATE INDEX idx_exception_handling_rules_type ON exception_handling_rules(exception_type);
CREATE INDEX idx_exception_handling_rules_escalation ON exception_handling_rules(escalation_level);

CREATE INDEX idx_automation_tasks_status ON automation_tasks(task_status);
CREATE INDEX idx_automation_tasks_type ON automation_tasks(task_type);
CREATE INDEX idx_automation_tasks_scheduled_at ON automation_tasks(scheduled_at);

CREATE INDEX idx_platform_data_sync_platform_id ON platform_data_sync(platform_id);
CREATE INDEX idx_platform_data_sync_status ON platform_data_sync(sync_status);
CREATE INDEX idx_platform_data_sync_started_at ON platform_data_sync(sync_started_at);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_automation_workflows_updated_at 
    BEFORE UPDATE ON automation_workflows 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_platform_integrations_updated_at 
    BEFORE UPDATE ON platform_integrations 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_process_optimization_rules_updated_at 
    BEFORE UPDATE ON process_optimization_rules 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_exception_handling_rules_updated_at 
    BEFORE UPDATE ON exception_handling_rules 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_automation_tasks_updated_at 
    BEFORE UPDATE ON automation_tasks 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data
INSERT INTO automation_workflows (workflow_name, workflow_type, workflow_description, workflow_config, created_by) VALUES
('Product Listing Automation', 'product_management', 'Automated product listing across multiple platforms', 
 '{"steps": ["validate_product", "check_competitors", "set_pricing", "create_listing", "monitor_performance"], "triggers": ["new_product", "price_change"]}', 
 gen_random_uuid()),
('Order Processing Workflow', 'order_management', 'End-to-end order processing automation',
 '{"steps": ["receive_order", "validate_inventory", "place_supplier_order", "track_shipment", "update_customer"], "triggers": ["new_order"]}',
 gen_random_uuid()),
('Inventory Sync Workflow', 'inventory_management', 'Synchronize inventory across all platforms',
 '{"steps": ["fetch_inventory", "compare_levels", "update_platforms", "notify_changes"], "triggers": ["scheduled", "inventory_change"]}',
 gen_random_uuid());

INSERT INTO platform_integrations (platform_name, platform_type, integration_config, credentials) VALUES
('Shopify', 'ecommerce', '{"api_version": "2023-10", "webhook_events": ["orders/create", "products/update"]}', 
 '{"api_key": "encrypted_key", "shop_domain": "example.myshopify.com"}'),
('WooCommerce', 'ecommerce', '{"api_version": "v3", "webhook_events": ["order.created", "product.updated"]}',
 '{"consumer_key": "encrypted_key", "consumer_secret": "encrypted_secret", "store_url": "https://example.com"}'),
('Amazon Seller Central', 'marketplace', '{"api_version": "v0", "marketplace_id": "ATVPDKIKX0DER"}',
 '{"access_key": "encrypted_key", "secret_key": "encrypted_secret", "seller_id": "A123456789"}');

INSERT INTO process_optimization_rules (rule_name, rule_type, rule_conditions, rule_actions, rule_priority) VALUES
('Price Optimization Rule', 'pricing', '{"min_margin": 0.3, "competitor_threshold": 0.1}', 
 '{"action": "adjust_price", "max_adjustment": 0.05}', 1),
('Inventory Reorder Rule', 'inventory', '{"stock_threshold": 10, "lead_time_days": 7}',
 '{"action": "create_purchase_order", "quantity_multiplier": 2}', 2),
('Performance Monitoring Rule', 'monitoring', '{"response_time_threshold": 200, "error_rate_threshold": 0.05}',
 '{"action": "send_alert", "escalation_level": 1}', 3);

INSERT INTO exception_handling_rules (rule_name, exception_type, exception_conditions, handling_actions, escalation_level) VALUES
('API Rate Limit Exception', 'rate_limit', '{"error_code": "429", "retry_after": 60}',
 '{"action": "exponential_backoff", "max_retries": 5}', 1),
('Inventory Mismatch Exception', 'data_inconsistency', '{"field": "inventory_count", "tolerance": 0.1}',
 '{"action": "reconcile_data", "notify_admin": true}', 2),
('Payment Processing Exception', 'payment_failure', '{"error_codes": ["insufficient_funds", "card_declined"]}',
 '{"action": "retry_payment", "fallback_method": "manual_review"}', 3);
