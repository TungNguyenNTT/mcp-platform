-- Integration Servers Database Schema
-- PostgreSQL initialization script

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Integration platforms table
CREATE TABLE integration_platforms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_name VARCHAR(255) NOT NULL,
    platform_type VARCHAR(100) NOT NULL,
    platform_version VARCHAR(50),
    integration_config JSONB NOT NULL,
    credentials JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_sync TIMESTAMP WITH TIME ZONE,
    sync_frequency_minutes INTEGER DEFAULT 60,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    platform_data JSONB
);

-- Integration mappings table
CREATE TABLE integration_mappings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_id UUID REFERENCES integration_platforms(id) ON DELETE CASCADE,
    source_field VARCHAR(255) NOT NULL,
    target_field VARCHAR(255) NOT NULL,
    mapping_type VARCHAR(100) NOT NULL,
    transformation_rules JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    mapping_data JSONB
);

-- Data synchronization jobs table
CREATE TABLE data_sync_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_name VARCHAR(255) NOT NULL,
    platform_id UUID REFERENCES integration_platforms(id) ON DELETE CASCADE,
    job_type VARCHAR(100) NOT NULL,
    job_config JSONB NOT NULL,
    job_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    records_processed INTEGER DEFAULT 0,
    records_failed INTEGER DEFAULT 0,
    error_details JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    job_data JSONB
);

-- Integration webhooks table
CREATE TABLE integration_webhooks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    webhook_name VARCHAR(255) NOT NULL,
    platform_id UUID REFERENCES integration_platforms(id) ON DELETE CASCADE,
    webhook_url VARCHAR(500) NOT NULL,
    webhook_secret VARCHAR(255),
    webhook_events JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_triggered TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    webhook_data JSONB
);

-- Integration logs table
CREATE TABLE integration_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_id UUID REFERENCES integration_platforms(id) ON DELETE CASCADE,
    log_type VARCHAR(100) NOT NULL,
    log_message TEXT NOT NULL,
    log_level VARCHAR(20) NOT NULL,
    log_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    log_metadata JSONB
);

-- Create indexes for performance
CREATE INDEX idx_integration_platforms_name ON integration_platforms(platform_name);
CREATE INDEX idx_integration_platforms_type ON integration_platforms(platform_type);
CREATE INDEX idx_integration_platforms_active ON integration_platforms(is_active);
CREATE INDEX idx_integration_platforms_last_sync ON integration_platforms(last_sync);

CREATE INDEX idx_integration_mappings_platform_id ON integration_mappings(platform_id);
CREATE INDEX idx_integration_mappings_active ON integration_mappings(is_active);
CREATE INDEX idx_integration_mappings_type ON integration_mappings(mapping_type);

CREATE INDEX idx_data_sync_jobs_platform_id ON data_sync_jobs(platform_id);
CREATE INDEX idx_data_sync_jobs_status ON data_sync_jobs(job_status);
CREATE INDEX idx_data_sync_jobs_created_at ON data_sync_jobs(created_at);

CREATE INDEX idx_integration_webhooks_platform_id ON integration_webhooks(platform_id);
CREATE INDEX idx_integration_webhooks_active ON integration_webhooks(is_active);
CREATE INDEX idx_integration_webhooks_last_triggered ON integration_webhooks(last_triggered);

CREATE INDEX idx_integration_logs_platform_id ON integration_logs(platform_id);
CREATE INDEX idx_integration_logs_level ON integration_logs(log_level);
CREATE INDEX idx_integration_logs_created_at ON integration_logs(created_at);
CREATE INDEX idx_integration_logs_type ON integration_logs(log_type);

-- Insert sample data
INSERT INTO integration_platforms (platform_name, platform_type, integration_config, credentials) VALUES
('Shopify Store', 'ecommerce_platform', '{"api_version": "2023-10", "webhook_events": ["orders/create", "orders/updated"]}', '{"api_key": "sample_key", "api_secret": "sample_secret"}'),
('Stripe Payment', 'payment_processor', '{"api_version": "2023-10-26", "webhook_events": ["payment_intent.succeeded"]}', '{"publishable_key": "pk_test_...", "secret_key": "sk_test_..."}'),
('FedEx Shipping', 'shipping_provider', '{"api_version": "v1", "test_mode": true}', '{"api_key": "sample_key", "api_secret": "sample_secret"}');

-- Insert sample mappings
INSERT INTO integration_mappings (platform_id, source_field, target_field, mapping_type, transformation_rules) 
SELECT 
    p.id,
    'shopify_order_id',
    'internal_order_id',
    'order_mapping',
    '{"transform": "direct_copy", "validation": {"required": true}}'
FROM integration_platforms p WHERE p.platform_name = 'Shopify Store';

-- Insert sample webhooks
INSERT INTO integration_webhooks (webhook_name, platform_id, webhook_url, webhook_events, webhook_secret)
SELECT 
    'Order Created Webhook',
    p.id,
    'https://api.example.com/webhooks/orders',
    '["orders/create"]',
    'webhook_secret_123'
FROM integration_platforms p WHERE p.platform_name = 'Shopify Store';
