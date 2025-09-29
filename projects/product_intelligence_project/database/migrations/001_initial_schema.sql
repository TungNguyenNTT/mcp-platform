-- Migration: 001_initial_schema.sql
-- Description: Initial database schema creation for Product Intelligence MCP Server
-- Created: 2025-09-16
-- Author: Product Intelligence Team

-- PostgreSQL Migration
-- ===================

-- Create database if not exists (run as superuser)
-- CREATE DATABASE product_intelligence;

-- Connect to the database
-- \c product_intelligence;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create schema version tracking table
CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(50) PRIMARY KEY,
    description TEXT NOT NULL,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    checksum VARCHAR(64)
);

-- Insert this migration record
INSERT INTO schema_migrations (version, description, checksum) 
VALUES ('001_initial_schema', 'Initial database schema creation for Product Intelligence MCP Server', 'a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6')
ON CONFLICT (version) DO NOTHING;

-- Products table - Core product information
CREATE TABLE IF NOT EXISTS products (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sku VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    category_id UUID NOT NULL,
    category_name VARCHAR(100) NOT NULL,
    brand VARCHAR(100),
    weight DECIMAL(8,2),
    dimensions JSONB,
    attributes JSONB,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'discontinued')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by VARCHAR(100),
    updated_by VARCHAR(100)
);

-- Categories table
CREATE TABLE IF NOT EXISTS categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    parent_id UUID REFERENCES categories(id),
    level INTEGER DEFAULT 0,
    path VARCHAR(500), -- Materialized path for hierarchy
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Product performance metrics table
CREATE TABLE IF NOT EXISTS product_performance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    time_period VARCHAR(20) NOT NULL, -- '1d', '7d', '30d', '90d', '1y'
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_sales INTEGER DEFAULT 0,
    total_revenue DECIMAL(12,2) DEFAULT 0,
    average_order_value DECIMAL(10,2) DEFAULT 0,
    sales_growth_rate DECIMAL(5,4) DEFAULT 0,
    total_views INTEGER DEFAULT 0,
    unique_visitors INTEGER DEFAULT 0,
    page_views_per_session DECIMAL(5,2) DEFAULT 0,
    bounce_rate DECIMAL(5,4) DEFAULT 0,
    conversion_rate DECIMAL(5,4) DEFAULT 0,
    click_through_rate DECIMAL(5,4) DEFAULT 0,
    add_to_cart_rate DECIMAL(5,4) DEFAULT 0,
    checkout_completion_rate DECIMAL(5,4) DEFAULT 0,
    customer_acquisition_cost DECIMAL(10,2) DEFAULT 0,
    customer_lifetime_value DECIMAL(10,2) DEFAULT 0,
    repeat_purchase_rate DECIMAL(5,4) DEFAULT 0,
    market_rank INTEGER,
    competitor_count INTEGER DEFAULT 0,
    price_position VARCHAR(20) DEFAULT 'unknown',
    trends JSONB,
    seasonality JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Product opportunities table
CREATE TABLE IF NOT EXISTS product_opportunities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100) NOT NULL,
    market_size DECIMAL(15,2),
    competition_level VARCHAR(20) DEFAULT 'medium',
    entry_barrier VARCHAR(20) DEFAULT 'medium',
    profit_margin DECIMAL(5,4),
    demand_trend VARCHAR(20) DEFAULT 'stable',
    seasonality JSONB,
    target_audience JSONB,
    key_success_factors JSONB,
    risks JSONB,
    investment_required DECIMAL(12,2),
    expected_roi DECIMAL(5,4),
    time_to_market INTEGER, -- days
    priority_score DECIMAL(5,4) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'identified' CHECK (status IN ('identified', 'analyzing', 'pursuing', 'rejected', 'completed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by VARCHAR(100),
    updated_by VARCHAR(100)
);

-- Product comparisons table
CREATE TABLE IF NOT EXISTS product_comparisons (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    comparison_name VARCHAR(255) NOT NULL,
    product_ids UUID[] NOT NULL,
    comparison_metrics TEXT[] NOT NULL,
    comparison_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    feature_matrix JSONB,
    performance_ranking JSONB,
    price_analysis JSONB,
    value_assessment JSONB,
    best_overall UUID,
    best_value UUID,
    best_performance UUID,
    recommendations JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by VARCHAR(100)
);

-- Product predictions table
CREATE TABLE IF NOT EXISTS product_predictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    product_data JSONB NOT NULL,
    prediction_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    success_probability DECIMAL(5,4) NOT NULL,
    confidence_interval DECIMAL(5,4)[] NOT NULL,
    prediction_horizon INTEGER NOT NULL, -- days
    top_success_factors JSONB,
    risk_factors JSONB,
    predicted_sales INTEGER,
    predicted_revenue DECIMAL(12,2),
    predicted_conversion_rate DECIMAL(5,4),
    optimization_opportunities JSONB,
    recommended_improvements TEXT[],
    model_version VARCHAR(20) NOT NULL,
    model_accuracy DECIMAL(5,4) NOT NULL,
    last_trained TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Product metrics updates table (for real-time updates)
CREATE TABLE IF NOT EXISTS product_metrics_updates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,4) NOT NULL,
    metric_type VARCHAR(20) NOT NULL, -- 'counter', 'gauge', 'rate'
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    source VARCHAR(100) NOT NULL, -- 'api', 'analytics', 'manual'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Data synchronization log table
CREATE TABLE IF NOT EXISTS data_sync_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sync_id VARCHAR(100) NOT NULL,
    source_system VARCHAR(100) NOT NULL,
    target_system VARCHAR(100) NOT NULL,
    sync_type VARCHAR(20) NOT NULL, -- 'full', 'incremental', 'delta'
    status VARCHAR(20) NOT NULL, -- 'started', 'in_progress', 'completed', 'failed'
    total_records INTEGER DEFAULT 0,
    successful_records INTEGER DEFAULT 0,
    failed_records INTEGER DEFAULT 0,
    error_details JSONB,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    duration_seconds INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_products_sku ON products(sku);
CREATE INDEX IF NOT EXISTS idx_products_category_id ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_products_category_name ON products(category_name);
CREATE INDEX IF NOT EXISTS idx_products_status ON products(status);
CREATE INDEX IF NOT EXISTS idx_products_created_at ON products(created_at);
CREATE INDEX IF NOT EXISTS idx_products_price ON products(price);
CREATE INDEX IF NOT EXISTS idx_products_attributes ON products USING GIN(attributes);

CREATE INDEX IF NOT EXISTS idx_categories_name ON categories(name);
CREATE INDEX IF NOT EXISTS idx_categories_parent_id ON categories(parent_id);
CREATE INDEX IF NOT EXISTS idx_categories_level ON categories(level);
CREATE INDEX IF NOT EXISTS idx_categories_path ON categories(path);

CREATE INDEX IF NOT EXISTS idx_product_performance_product_id ON product_performance(product_id);
CREATE INDEX IF NOT EXISTS idx_product_performance_time_period ON product_performance(time_period);
CREATE INDEX IF NOT EXISTS idx_product_performance_start_date ON product_performance(start_date);
CREATE INDEX IF NOT EXISTS idx_product_performance_end_date ON product_performance(end_date);
CREATE INDEX IF NOT EXISTS idx_product_performance_created_at ON product_performance(created_at);
CREATE INDEX IF NOT EXISTS idx_product_performance_sales ON product_performance(total_sales);
CREATE INDEX IF NOT EXISTS idx_product_performance_revenue ON product_performance(total_revenue);
CREATE INDEX IF NOT EXISTS idx_product_performance_conversion ON product_performance(conversion_rate);

CREATE INDEX IF NOT EXISTS idx_product_opportunities_category ON product_opportunities(category);
CREATE INDEX IF NOT EXISTS idx_product_opportunities_priority_score ON product_opportunities(priority_score);
CREATE INDEX IF NOT EXISTS idx_product_opportunities_status ON product_opportunities(status);
CREATE INDEX IF NOT EXISTS idx_product_opportunities_created_at ON product_opportunities(created_at);
CREATE INDEX IF NOT EXISTS idx_product_opportunities_expected_roi ON product_opportunities(expected_roi);

CREATE INDEX IF NOT EXISTS idx_product_comparisons_comparison_date ON product_comparisons(comparison_date);
CREATE INDEX IF NOT EXISTS idx_product_comparisons_created_at ON product_comparisons(created_at);
CREATE INDEX IF NOT EXISTS idx_product_comparisons_product_ids ON product_comparisons USING GIN(product_ids);

CREATE INDEX IF NOT EXISTS idx_product_predictions_product_id ON product_predictions(product_id);
CREATE INDEX IF NOT EXISTS idx_product_predictions_prediction_date ON product_predictions(prediction_date);
CREATE INDEX IF NOT EXISTS idx_product_predictions_success_probability ON product_predictions(success_probability);
CREATE INDEX IF NOT EXISTS idx_product_predictions_model_version ON product_predictions(model_version);
CREATE INDEX IF NOT EXISTS idx_product_predictions_created_at ON product_predictions(created_at);

CREATE INDEX IF NOT EXISTS idx_product_metrics_updates_product_id ON product_metrics_updates(product_id);
CREATE INDEX IF NOT EXISTS idx_product_metrics_updates_metric_name ON product_metrics_updates(metric_name);
CREATE INDEX IF NOT EXISTS idx_product_metrics_updates_timestamp ON product_metrics_updates(timestamp);
CREATE INDEX IF NOT EXISTS idx_product_metrics_updates_source ON product_metrics_updates(source);

CREATE INDEX IF NOT EXISTS idx_data_sync_log_sync_id ON data_sync_log(sync_id);
CREATE INDEX IF NOT EXISTS idx_data_sync_log_source_system ON data_sync_log(source_system);
CREATE INDEX IF NOT EXISTS idx_data_sync_log_target_system ON data_sync_log(target_system);
CREATE INDEX IF NOT EXISTS idx_data_sync_log_status ON data_sync_log(status);
CREATE INDEX IF NOT EXISTS idx_data_sync_log_started_at ON data_sync_log(started_at);

-- Create triggers for updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Drop existing triggers if they exist
DROP TRIGGER IF EXISTS update_products_updated_at ON products;
DROP TRIGGER IF EXISTS update_categories_updated_at ON categories;
DROP TRIGGER IF EXISTS update_product_performance_updated_at ON product_performance;
DROP TRIGGER IF EXISTS update_product_opportunities_updated_at ON product_opportunities;
DROP TRIGGER IF EXISTS update_product_comparisons_updated_at ON product_comparisons;
DROP TRIGGER IF EXISTS update_product_predictions_updated_at ON product_predictions;

-- Create triggers
CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_categories_updated_at BEFORE UPDATE ON categories
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_product_performance_updated_at BEFORE UPDATE ON product_performance
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_product_opportunities_updated_at BEFORE UPDATE ON product_opportunities
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_product_comparisons_updated_at BEFORE UPDATE ON product_comparisons
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_product_predictions_updated_at BEFORE UPDATE ON product_predictions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create views
CREATE OR REPLACE VIEW product_summary AS
SELECT 
    p.id,
    p.sku,
    p.name,
    p.price,
    p.category_name,
    p.status,
    pp.total_sales,
    pp.total_revenue,
    pp.conversion_rate,
    pp.market_rank,
    p.created_at,
    p.updated_at
FROM products p
LEFT JOIN product_performance pp ON p.id = pp.product_id
WHERE pp.time_period = '30d' OR pp.time_period IS NULL;

CREATE OR REPLACE VIEW top_performing_products AS
SELECT 
    p.id,
    p.sku,
    p.name,
    p.price,
    p.category_name,
    pp.total_sales,
    pp.total_revenue,
    pp.conversion_rate,
    pp.sales_growth_rate,
    RANK() OVER (ORDER BY pp.total_revenue DESC) as revenue_rank,
    RANK() OVER (ORDER BY pp.conversion_rate DESC) as conversion_rank
FROM products p
JOIN product_performance pp ON p.id = pp.product_id
WHERE pp.time_period = '30d'
    AND pp.total_sales > 0
ORDER BY pp.total_revenue DESC;

CREATE OR REPLACE VIEW product_opportunities_summary AS
SELECT 
    category,
    COUNT(*) as opportunity_count,
    AVG(priority_score) as avg_priority_score,
    AVG(expected_roi) as avg_expected_roi,
    AVG(investment_required) as avg_investment_required,
    COUNT(CASE WHEN status = 'pursuing' THEN 1 END) as pursuing_count,
    COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_count
FROM product_opportunities
GROUP BY category
ORDER BY avg_priority_score DESC;

-- Insert sample data
INSERT INTO categories (id, name, description, level, path) VALUES
    (uuid_generate_v4(), 'Electronics', 'Electronic devices and accessories', 0, 'Electronics'),
    (uuid_generate_v4(), 'Clothing', 'Apparel and fashion items', 0, 'Clothing'),
    (uuid_generate_v4(), 'Home & Garden', 'Home improvement and garden supplies', 0, 'Home & Garden'),
    (uuid_generate_v4(), 'Sports & Outdoors', 'Sports equipment and outdoor gear', 0, 'Sports & Outdoors'),
    (uuid_generate_v4(), 'Books', 'Books and educational materials', 0, 'Books')
ON CONFLICT (name) DO NOTHING;

-- Insert sample products
INSERT INTO products (sku, name, description, price, category_id, category_name, brand, attributes) 
SELECT 
    'ELEC-001',
    'Wireless Bluetooth Headphones',
    'High-quality wireless headphones with noise cancellation',
    99.99,
    c.id,
    c.name,
    'TechBrand',
    '{"color": "black", "battery_life": "20 hours", "connectivity": "Bluetooth 5.0", "noise_cancellation": true}'::jsonb
FROM categories c WHERE c.name = 'Electronics'
ON CONFLICT (sku) DO NOTHING;

INSERT INTO products (sku, name, description, price, category_id, category_name, brand, attributes) 
SELECT 
    'CLOTH-001',
    'Cotton T-Shirt',
    'Comfortable 100% cotton t-shirt',
    19.99,
    c.id,
    c.name,
    'FashionBrand',
    '{"color": "white", "size": "M", "material": "100% cotton", "care_instructions": "machine_wash"}'::jsonb
FROM categories c WHERE c.name = 'Clothing'
ON CONFLICT (sku) DO NOTHING;

-- Insert sample performance data
INSERT INTO product_performance (product_id, time_period, start_date, end_date, total_sales, total_revenue, conversion_rate)
SELECT 
    p.id,
    '30d',
    CURRENT_DATE - INTERVAL '30 days',
    CURRENT_DATE,
    150,
    14998.50,
    0.12
FROM products p WHERE p.sku = 'ELEC-001'
ON CONFLICT DO NOTHING;

INSERT INTO product_performance (product_id, time_period, start_date, end_date, total_sales, total_revenue, conversion_rate)
SELECT 
    p.id,
    '30d',
    CURRENT_DATE - INTERVAL '30 days',
    CURRENT_DATE,
    300,
    5997.00,
    0.08
FROM products p WHERE p.sku = 'CLOTH-001'
ON CONFLICT DO NOTHING;

-- Grant permissions (adjust as needed for your environment)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO product_intelligence_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO product_intelligence_user;
-- GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO product_intelligence_user;

COMMIT;
