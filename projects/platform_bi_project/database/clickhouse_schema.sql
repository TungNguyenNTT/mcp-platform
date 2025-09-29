-- Platform BI ClickHouse Schema
-- Analytics data storage for high-performance queries

-- Create database if not exists
-- CREATE DATABASE analytics;

-- Sales analytics events table
CREATE TABLE IF NOT EXISTS sales_analytics_events (
    event_date Date,
    event_time DateTime,
    customer_id String,
    product_id String,
    event_type String,
    revenue Decimal(10,2),
    quantity UInt32,
    country String,
    device_type String,
    campaign_id String,
    session_id String,
    user_agent String,
    ip_address String,
    referrer String,
    utm_source String,
    utm_medium String,
    utm_campaign String,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, customer_id, product_id)
SETTINGS index_granularity = 8192;

-- Revenue trends table
CREATE TABLE IF NOT EXISTS revenue_trends (
    date Date,
    total_revenue Decimal(12,2),
    daily_orders UInt32,
    average_order_value Decimal(10,2),
    conversion_rate Float32,
    customer_acquisition_cost Decimal(10,2),
    customer_lifetime_value Decimal(12,2),
    gross_margin Decimal(10,2),
    net_margin Decimal(10,2),
    refund_rate Float32,
    chargeback_rate Float32,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date)
SETTINGS index_granularity = 8192;

-- Customer behavior analytics
CREATE TABLE IF NOT EXISTS customer_behavior_analytics (
    customer_id String,
    analysis_date Date,
    session_count UInt32,
    page_views UInt32,
    time_on_site UInt32,
    bounce_rate Float32,
    conversion_rate Float32,
    cart_abandonment_rate Float32,
    return_visitor_rate Float32,
    device_preference String,
    browser_preference String,
    os_preference String,
    country String,
    city String,
    timezone String,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date, customer_id)
SETTINGS index_granularity = 8192;

-- Product performance analytics
CREATE TABLE IF NOT EXISTS product_performance_analytics (
    product_id String,
    analysis_date Date,
    views UInt32,
    clicks UInt32,
    purchases UInt32,
    revenue Decimal(10,2),
    conversion_rate Float32,
    average_rating Float32,
    review_count UInt32,
    return_rate Float32,
    profit_margin Float32,
    inventory_turnover Float32,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date, product_id)
SETTINGS index_granularity = 8192;

-- Market intelligence data
CREATE TABLE IF NOT EXISTS market_intelligence (
    analysis_date Date,
    market_segment String,
    competitor_count UInt32,
    market_share Float32,
    price_index Float32,
    demand_index Float32,
    supply_index Float32,
    growth_rate Float32,
    volatility Float32,
    market_cap Decimal(15,2),
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date, market_segment)
SETTINGS index_granularity = 8192;

-- Business KPI metrics
CREATE TABLE IF NOT EXISTS business_kpi_metrics (
    metric_date Date,
    metric_name String,
    metric_value Decimal(15,4),
    metric_unit String,
    category String,
    subcategory String,
    dimension String,
    dimension_value String,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(metric_date)
ORDER BY (metric_date, metric_name, category, dimension)
SETTINGS index_granularity = 8192;

-- ROI and campaign analytics
CREATE TABLE IF NOT EXISTS roi_campaign_analytics (
    campaign_id String,
    analysis_date Date,
    campaign_name String,
    investment_amount Decimal(12,2),
    return_amount Decimal(12,2),
    roi_percentage Float32,
    cost_per_acquisition Decimal(10,2),
    cost_per_click Decimal(10,2),
    click_through_rate Float32,
    conversion_rate Float32,
    revenue_per_visitor Decimal(10,2),
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date, campaign_id)
SETTINGS index_granularity = 8192;

-- Financial performance metrics
CREATE TABLE IF NOT EXISTS financial_performance (
    analysis_date Date,
    total_revenue Decimal(15,2),
    gross_profit Decimal(15,2),
    net_profit Decimal(15,2),
    operating_expenses Decimal(15,2),
    marketing_spend Decimal(15,2),
    operational_costs Decimal(15,2),
    ebitda Decimal(15,2),
    cash_flow Decimal(15,2),
    working_capital Decimal(15,2),
    debt_to_equity Float32,
    return_on_investment Float32,
    return_on_equity Float32,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date)
SETTINGS index_granularity = 8192;

-- Customer segmentation data
CREATE TABLE IF NOT EXISTS customer_segmentation (
    customer_id String,
    analysis_date Date,
    segment String,
    segment_score Float32,
    recency_score UInt8,
    frequency_score UInt8,
    monetary_score UInt8,
    predicted_lifetime_value Decimal(12,2),
    churn_probability Float32,
    next_purchase_probability Float32,
    recommended_products Array(String),
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date, customer_id)
SETTINGS index_granularity = 8192;

-- Real-time dashboard metrics
CREATE TABLE IF NOT EXISTS real_time_dashboard (
    metric_timestamp DateTime,
    metric_name String,
    metric_value Decimal(15,4),
    metric_category String,
    dimension String,
    dimension_value String,
    created_at DateTime DEFAULT now()
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(metric_timestamp)
ORDER BY (metric_timestamp, metric_name, metric_category)
SETTINGS index_granularity = 8192;

-- Create materialized views for common aggregations
CREATE MATERIALIZED VIEW IF NOT EXISTS daily_revenue_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, currency)
AS SELECT
    event_date as date,
    'USD' as currency,
    sum(revenue) as total_revenue,
    count() as total_transactions,
    uniq(customer_id) as unique_customers,
    uniq(product_id) as unique_products
FROM sales_analytics_events
WHERE event_type = 'purchase'
GROUP BY event_date;

CREATE MATERIALIZED VIEW IF NOT EXISTS customer_lifetime_value_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date, segment)
AS SELECT
    analysis_date,
    segment,
    count() as customer_count,
    avg(predicted_lifetime_value) as avg_lifetime_value,
    sum(predicted_lifetime_value) as total_lifetime_value,
    avg(churn_probability) as avg_churn_probability
FROM customer_segmentation
GROUP BY analysis_date, segment;

CREATE MATERIALIZED VIEW IF NOT EXISTS product_performance_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date, product_id)
AS SELECT
    analysis_date,
    product_id,
    sum(views) as total_views,
    sum(clicks) as total_clicks,
    sum(purchases) as total_purchases,
    sum(revenue) as total_revenue,
    avg(conversion_rate) as avg_conversion_rate,
    avg(average_rating) as avg_rating,
    sum(review_count) as total_reviews
FROM product_performance_analytics
GROUP BY analysis_date, product_id;

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_sales_events_customer ON sales_analytics_events(customer_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX IF NOT EXISTS idx_sales_events_product ON sales_analytics_events(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX IF NOT EXISTS idx_sales_events_campaign ON sales_analytics_events(campaign_id) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX IF NOT EXISTS idx_customer_behavior_customer ON customer_behavior_analytics(customer_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX IF NOT EXISTS idx_customer_behavior_country ON customer_behavior_analytics(country) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX IF NOT EXISTS idx_product_performance_product ON product_performance_analytics(product_id) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX IF NOT EXISTS idx_roi_campaign_campaign ON roi_campaign_analytics(campaign_id) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX IF NOT EXISTS idx_customer_segmentation_customer ON customer_segmentation(customer_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX IF NOT EXISTS idx_customer_segmentation_segment ON customer_segmentation(segment) TYPE bloom_filter GRANULARITY 1;
