-- Platform BI PostgreSQL Schema
-- Business data storage with ACID transactions

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create database if not exists (run as superuser)
-- CREATE DATABASE platform_bi;

-- Sales transactions table
CREATE TABLE IF NOT EXISTS sales_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL,
    product_id UUID NOT NULL,
    amount DECIMAL(10,2) NOT NULL CHECK (amount > 0),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    transaction_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'completed', 'cancelled', 'refunded')),
    payment_method VARCHAR(50),
    currency VARCHAR(3) DEFAULT 'USD',
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Revenue metrics table
CREATE TABLE IF NOT EXISTS revenue_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    date DATE NOT NULL,
    total_revenue DECIMAL(12,2) NOT NULL CHECK (total_revenue >= 0),
    gross_profit DECIMAL(12,2) NOT NULL CHECK (gross_profit >= 0),
    net_profit DECIMAL(12,2) NOT NULL CHECK (net_profit >= 0),
    currency VARCHAR(3) DEFAULT 'USD',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(date, currency)
);

-- Customer analytics table
CREATE TABLE IF NOT EXISTS customer_analytics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL,
    total_orders INTEGER DEFAULT 0,
    total_spent DECIMAL(12,2) DEFAULT 0,
    average_order_value DECIMAL(10,2) DEFAULT 0,
    last_order_date TIMESTAMP WITH TIME ZONE,
    customer_lifetime_value DECIMAL(12,2) DEFAULT 0,
    customer_segment VARCHAR(50),
    acquisition_channel VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(customer_id)
);

-- Business performance metrics
CREATE TABLE IF NOT EXISTS business_performance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    date DATE NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,4) NOT NULL,
    metric_unit VARCHAR(20),
    category VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(date, metric_name, category)
);

-- ROI analysis table
CREATE TABLE IF NOT EXISTS roi_analysis (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id UUID,
    campaign_name VARCHAR(255),
    investment_amount DECIMAL(12,2) NOT NULL CHECK (investment_amount >= 0),
    return_amount DECIMAL(12,2) NOT NULL,
    roi_percentage DECIMAL(8,4) GENERATED ALWAYS AS (
        CASE 
            WHEN investment_amount > 0 THEN ((return_amount - investment_amount) / investment_amount) * 100
            ELSE 0
        END
    ) STORED,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Market analysis table
CREATE TABLE IF NOT EXISTS market_analysis (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_date DATE NOT NULL,
    market_segment VARCHAR(100) NOT NULL,
    market_size DECIMAL(15,2),
    market_share DECIMAL(5,4),
    growth_rate DECIMAL(8,4),
    competition_level VARCHAR(20),
    analysis_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(analysis_date, market_segment)
);

-- Business reports table
CREATE TABLE IF NOT EXISTS business_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_name VARCHAR(255) NOT NULL,
    report_type VARCHAR(50) NOT NULL,
    report_data JSONB NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    generated_by VARCHAR(100),
    report_period_start DATE,
    report_period_end DATE,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'archived', 'deleted'))
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_sales_transactions_customer_id ON sales_transactions(customer_id);
CREATE INDEX IF NOT EXISTS idx_sales_transactions_product_id ON sales_transactions(product_id);
CREATE INDEX IF NOT EXISTS idx_sales_transactions_date ON sales_transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_sales_transactions_status ON sales_transactions(status);

CREATE INDEX IF NOT EXISTS idx_revenue_metrics_date ON revenue_metrics(date);
CREATE INDEX IF NOT EXISTS idx_revenue_metrics_currency ON revenue_metrics(currency);

CREATE INDEX IF NOT EXISTS idx_customer_analytics_customer_id ON customer_analytics(customer_id);
CREATE INDEX IF NOT EXISTS idx_customer_analytics_segment ON customer_analytics(customer_segment);
CREATE INDEX IF NOT EXISTS idx_customer_analytics_clv ON customer_analytics(customer_lifetime_value);

CREATE INDEX IF NOT EXISTS idx_business_performance_date ON business_performance(date);
CREATE INDEX IF NOT EXISTS idx_business_performance_metric ON business_performance(metric_name);
CREATE INDEX IF NOT EXISTS idx_business_performance_category ON business_performance(category);

CREATE INDEX IF NOT EXISTS idx_roi_analysis_campaign ON roi_analysis(campaign_id);
CREATE INDEX IF NOT EXISTS idx_roi_analysis_period ON roi_analysis(period_start, period_end);

CREATE INDEX IF NOT EXISTS idx_market_analysis_date ON market_analysis(analysis_date);
CREATE INDEX IF NOT EXISTS idx_market_analysis_segment ON market_analysis(market_segment);

CREATE INDEX IF NOT EXISTS idx_business_reports_type ON business_reports(report_type);
CREATE INDEX IF NOT EXISTS idx_business_reports_generated ON business_reports(generated_at);
CREATE INDEX IF NOT EXISTS idx_business_reports_period ON business_reports(report_period_start, report_period_end);

-- Create triggers for updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_sales_transactions_updated_at 
    BEFORE UPDATE ON sales_transactions 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_revenue_metrics_updated_at 
    BEFORE UPDATE ON revenue_metrics 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_customer_analytics_updated_at 
    BEFORE UPDATE ON customer_analytics 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_roi_analysis_updated_at 
    BEFORE UPDATE ON roi_analysis 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create views for common queries
CREATE OR REPLACE VIEW daily_sales_summary AS
SELECT 
    DATE(transaction_date) as sale_date,
    COUNT(*) as total_transactions,
    SUM(amount) as total_revenue,
    AVG(amount) as average_transaction_value,
    COUNT(DISTINCT customer_id) as unique_customers,
    COUNT(DISTINCT product_id) as unique_products
FROM sales_transactions 
WHERE status = 'completed'
GROUP BY DATE(transaction_date)
ORDER BY sale_date DESC;

CREATE OR REPLACE VIEW customer_performance_summary AS
SELECT 
    customer_id,
    total_orders,
    total_spent,
    average_order_value,
    customer_lifetime_value,
    customer_segment,
    last_order_date,
    CASE 
        WHEN last_order_date > NOW() - INTERVAL '30 days' THEN 'active'
        WHEN last_order_date > NOW() - INTERVAL '90 days' THEN 'at_risk'
        ELSE 'inactive'
    END as customer_status
FROM customer_analytics
ORDER BY customer_lifetime_value DESC;

CREATE OR REPLACE VIEW revenue_trends AS
SELECT 
    date,
    total_revenue,
    LAG(total_revenue) OVER (ORDER BY date) as previous_day_revenue,
    total_revenue - LAG(total_revenue) OVER (ORDER BY date) as daily_change,
    ROUND(
        ((total_revenue - LAG(total_revenue) OVER (ORDER BY date)) / 
         LAG(total_revenue) OVER (ORDER BY date)) * 100, 2
    ) as daily_change_percentage
FROM revenue_metrics
ORDER BY date DESC;
