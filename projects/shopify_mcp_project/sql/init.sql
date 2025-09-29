-- Shopify MCP Server Database Schema
-- PostgreSQL schema for Shopify integration data

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Shopify stores table
CREATE TABLE shopify_stores (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id VARCHAR(255) NOT NULL UNIQUE,
    store_name VARCHAR(255) NOT NULL,
    store_domain VARCHAR(255) NOT NULL,
    access_token TEXT NOT NULL,
    webhook_secret VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    last_sync TIMESTAMP WITH TIME ZONE,
    sync_frequency_minutes INTEGER DEFAULT 60,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    store_config JSONB
);

-- Shopify products table
CREATE TABLE shopify_products (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id UUID REFERENCES shopify_stores(id) ON DELETE CASCADE,
    shopify_product_id BIGINT NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    handle VARCHAR(255),
    product_type VARCHAR(100),
    vendor VARCHAR(100),
    tags TEXT[],
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    product_data JSONB,
    UNIQUE(store_id, shopify_product_id)
);

-- Shopify orders table
CREATE TABLE shopify_orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id UUID REFERENCES shopify_stores(id) ON DELETE CASCADE,
    shopify_order_id BIGINT NOT NULL,
    order_number VARCHAR(50),
    customer_email VARCHAR(255),
    total_price DECIMAL(10,2),
    currency VARCHAR(3),
    status VARCHAR(50),
    fulfillment_status VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    order_data JSONB,
    UNIQUE(store_id, shopify_order_id)
);

-- Shopify customers table
CREATE TABLE shopify_customers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id UUID REFERENCES shopify_stores(id) ON DELETE CASCADE,
    shopify_customer_id BIGINT NOT NULL,
    email VARCHAR(255),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    total_spent DECIMAL(10,2) DEFAULT 0,
    orders_count INTEGER DEFAULT 0,
    state VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    customer_data JSONB,
    UNIQUE(store_id, shopify_customer_id)
);

-- Shopify webhooks table
CREATE TABLE shopify_webhooks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id UUID REFERENCES shopify_stores(id) ON DELETE CASCADE,
    webhook_id BIGINT,
    webhook_url VARCHAR(500) NOT NULL,
    webhook_topic VARCHAR(100) NOT NULL,
    webhook_secret VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    last_triggered TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    webhook_data JSONB
);

-- Shopify inventory table
CREATE TABLE shopify_inventory (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id UUID REFERENCES shopify_stores(id) ON DELETE CASCADE,
    product_id UUID REFERENCES shopify_products(id) ON DELETE CASCADE,
    variant_id BIGINT NOT NULL,
    sku VARCHAR(100),
    quantity INTEGER DEFAULT 0,
    available_quantity INTEGER DEFAULT 0,
    reserved_quantity INTEGER DEFAULT 0,
    cost_price DECIMAL(10,2),
    price DECIMAL(10,2),
    compare_at_price DECIMAL(10,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    inventory_data JSONB,
    UNIQUE(store_id, variant_id)
);

-- Shopify sync jobs table
CREATE TABLE shopify_sync_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id UUID REFERENCES shopify_stores(id) ON DELETE CASCADE,
    job_name VARCHAR(255) NOT NULL,
    job_type VARCHAR(100) NOT NULL,
    job_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    records_processed INTEGER DEFAULT 0,
    records_failed INTEGER DEFAULT 0,
    error_details JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    job_data JSONB
);

-- Shopify logs table
CREATE TABLE shopify_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id UUID REFERENCES shopify_stores(id) ON DELETE CASCADE,
    log_type VARCHAR(100) NOT NULL,
    log_message TEXT NOT NULL,
    log_level VARCHAR(20) NOT NULL,
    log_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    log_metadata JSONB
);

-- Create indexes for performance
CREATE INDEX idx_shopify_stores_domain ON shopify_stores(store_domain);
CREATE INDEX idx_shopify_stores_active ON shopify_stores(is_active);

CREATE INDEX idx_shopify_products_store_id ON shopify_products(store_id);
CREATE INDEX idx_shopify_products_shopify_id ON shopify_products(shopify_product_id);
CREATE INDEX idx_shopify_products_status ON shopify_products(status);
CREATE INDEX idx_shopify_products_type ON shopify_products(product_type);

CREATE INDEX idx_shopify_orders_store_id ON shopify_orders(store_id);
CREATE INDEX idx_shopify_orders_shopify_id ON shopify_orders(shopify_order_id);
CREATE INDEX idx_shopify_orders_status ON shopify_orders(status);
CREATE INDEX idx_shopify_orders_created_at ON shopify_orders(created_at);

CREATE INDEX idx_shopify_customers_store_id ON shopify_customers(store_id);
CREATE INDEX idx_shopify_customers_shopify_id ON shopify_customers(shopify_customer_id);
CREATE INDEX idx_shopify_customers_email ON shopify_customers(email);

CREATE INDEX idx_shopify_webhooks_store_id ON shopify_webhooks(store_id);
CREATE INDEX idx_shopify_webhooks_topic ON shopify_webhooks(webhook_topic);
CREATE INDEX idx_shopify_webhooks_active ON shopify_webhooks(is_active);

CREATE INDEX idx_shopify_inventory_store_id ON shopify_inventory(store_id);
CREATE INDEX idx_shopify_inventory_product_id ON shopify_inventory(product_id);
CREATE INDEX idx_shopify_inventory_sku ON shopify_inventory(sku);

CREATE INDEX idx_shopify_sync_jobs_store_id ON shopify_sync_jobs(store_id);
CREATE INDEX idx_shopify_sync_jobs_status ON shopify_sync_jobs(job_status);
CREATE INDEX idx_shopify_sync_jobs_created_at ON shopify_sync_jobs(created_at);

CREATE INDEX idx_shopify_logs_store_id ON shopify_logs(store_id);
CREATE INDEX idx_shopify_logs_type ON shopify_logs(log_type);
CREATE INDEX idx_shopify_logs_level ON shopify_logs(log_level);
CREATE INDEX idx_shopify_logs_created_at ON shopify_logs(created_at);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Add updated_at triggers
CREATE TRIGGER update_shopify_stores_updated_at BEFORE UPDATE ON shopify_stores FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_shopify_products_updated_at BEFORE UPDATE ON shopify_products FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_shopify_orders_updated_at BEFORE UPDATE ON shopify_orders FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_shopify_customers_updated_at BEFORE UPDATE ON shopify_customers FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_shopify_webhooks_updated_at BEFORE UPDATE ON shopify_webhooks FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_shopify_inventory_updated_at BEFORE UPDATE ON shopify_inventory FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
