-- ClickHouse Schema for Product Intelligence Analytics
-- This schema supports high-performance analytics and reporting

-- Product analytics events table (main analytics table)
CREATE TABLE product_analytics_events (
    event_id UUID,
    product_id UUID,
    event_type String,
    event_timestamp DateTime64(3),
    session_id String,
    user_id String,
    properties Map(String, String),
    metrics Map(String, Float64),
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_timestamp)
ORDER BY (product_id, event_timestamp, event_type)
SETTINGS index_granularity = 8192;

-- Product performance aggregations (pre-computed for fast queries)
CREATE TABLE product_performance_aggregated (
    product_id UUID,
    date Date,
    hour UInt8,
    time_period String, -- '1h', '1d', '7d', '30d'
    total_views UInt64,
    unique_visitors UInt64,
    total_sales UInt64,
    total_revenue Decimal64(2),
    conversion_rate Float64,
    bounce_rate Float64,
    avg_session_duration Float64,
    page_views_per_session Float64,
    add_to_cart_events UInt64,
    checkout_events UInt64,
    purchase_events UInt64,
    refund_events UInt64,
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (product_id, date, hour, time_period)
SETTINGS index_granularity = 8192;

-- Product search analytics
CREATE TABLE product_search_analytics (
    search_id UUID,
    product_id UUID,
    search_query String,
    search_timestamp DateTime64(3),
    user_id String,
    session_id String,
    search_filters Map(String, String),
    search_results_count UInt32,
    clicked_position UInt8,
    clicked_product_id UUID,
    conversion_occurred UInt8,
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(search_timestamp)
ORDER BY (product_id, search_timestamp, search_query)
SETTINGS index_granularity = 8192;

-- Product recommendation analytics
CREATE TABLE product_recommendation_analytics (
    recommendation_id UUID,
    product_id UUID,
    recommended_product_id UUID,
    recommendation_type String, -- 'similar', 'frequently_bought', 'trending', 'personalized'
    recommendation_engine String,
    recommendation_score Float64,
    user_id String,
    session_id String,
    recommendation_timestamp DateTime64(3),
    clicked UInt8,
    purchased UInt8,
    conversion_value Decimal64(2),
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(recommendation_timestamp)
ORDER BY (product_id, recommendation_timestamp, recommendation_type)
SETTINGS index_granularity = 8192;

-- Product price analytics
CREATE TABLE product_price_analytics (
    product_id UUID,
    price_change_timestamp DateTime64(3),
    old_price Decimal64(2),
    new_price Decimal64(2),
    price_change_percent Float64,
    price_change_reason String,
    competitor_prices Map(String, Decimal64(2)),
    market_position String, -- 'premium', 'competitive', 'budget'
    price_elasticity Float64,
    demand_impact Float64,
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(price_change_timestamp)
ORDER BY (product_id, price_change_timestamp)
SETTINGS index_granularity = 8192;

-- Product inventory analytics
CREATE TABLE product_inventory_analytics (
    product_id UUID,
    inventory_timestamp DateTime64(3),
    stock_level UInt32,
    stock_status String, -- 'in_stock', 'low_stock', 'out_of_stock', 'discontinued'
    reorder_point UInt32,
    max_stock_level UInt32,
    stock_turnover_rate Float64,
    days_of_inventory UInt16,
    stockout_events UInt32,
    overstock_events UInt32,
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(inventory_timestamp)
ORDER BY (product_id, inventory_timestamp)
SETTINGS index_granularity = 8192;

-- Product category analytics
CREATE TABLE product_category_analytics (
    category_id UUID,
    category_name String,
    analytics_date Date,
    total_products UInt32,
    active_products UInt32,
    total_sales UInt64,
    total_revenue Decimal64(2),
    avg_price Decimal64(2),
    conversion_rate Float64,
    market_share Float64,
    growth_rate Float64,
    seasonality_factor Float64,
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(analytics_date)
ORDER BY (category_id, analytics_date)
SETTINGS index_granularity = 8192;

-- Product trend analytics
CREATE TABLE product_trend_analytics (
    product_id UUID,
    trend_date Date,
    trend_type String, -- 'sales', 'views', 'conversion', 'price', 'inventory'
    trend_direction String, -- 'up', 'down', 'stable'
    trend_strength Float64, -- 0-1 scale
    trend_confidence Float64, -- 0-1 scale
    trend_duration_days UInt16,
    trend_peak_value Float64,
    trend_peak_date Date,
    seasonal_adjustment Float64,
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(trend_date)
ORDER BY (product_id, trend_date, trend_type)
SETTINGS index_granularity = 8192;

-- Product competitor analytics
CREATE TABLE product_competitor_analytics (
    product_id UUID,
    competitor_product_id String,
    competitor_name String,
    comparison_timestamp DateTime64(3),
    price_difference Decimal64(2),
    price_difference_percent Float64,
    feature_comparison Map(String, String),
    market_share_difference Float64,
    review_score_difference Float64,
    availability_difference Float64,
    competitive_advantage String,
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(comparison_timestamp)
ORDER BY (product_id, comparison_timestamp, competitor_name)
SETTINGS index_granularity = 8192;

-- Product ML predictions (for ML model results)
CREATE TABLE product_ml_predictions (
    prediction_id UUID,
    product_id UUID,
    model_name String,
    model_version String,
    prediction_timestamp DateTime64(3),
    prediction_type String, -- 'success', 'demand', 'price', 'inventory'
    prediction_value Float64,
    confidence_score Float64,
    feature_values Map(String, Float64),
    prediction_horizon_days UInt16,
    actual_value Float64,
    prediction_accuracy Float64,
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(prediction_timestamp)
ORDER BY (product_id, prediction_timestamp, model_name, prediction_type)
SETTINGS index_granularity = 8192;

-- Product anomaly detection
CREATE TABLE product_anomaly_detection (
    anomaly_id UUID,
    product_id UUID,
    anomaly_timestamp DateTime64(3),
    anomaly_type String, -- 'sales_spike', 'price_drop', 'inventory_shortage', 'conversion_drop'
    anomaly_severity String, -- 'low', 'medium', 'high', 'critical'
    anomaly_score Float64,
    expected_value Float64,
    actual_value Float64,
    deviation_percent Float64,
    anomaly_duration_hours UInt16,
    root_cause String,
    resolution_status String, -- 'detected', 'investigating', 'resolved', 'false_positive'
    created_at DateTime64(3) DEFAULT now64(3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(anomaly_timestamp)
ORDER BY (product_id, anomaly_timestamp, anomaly_type)
SETTINGS index_granularity = 8192;

-- Materialized views for real-time analytics

-- Real-time product performance summary
CREATE MATERIALIZED VIEW product_performance_realtime
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(toDate(now()))
ORDER BY (product_id, toStartOfHour(now()))
AS SELECT
    product_id,
    toStartOfHour(now()) as hour,
    toDate(now()) as date,
    '1h' as time_period,
    countIf(event_type = 'view') as total_views,
    uniqExactIf(user_id, event_type = 'view') as unique_visitors,
    countIf(event_type = 'purchase') as total_sales,
    sumIf(metrics['revenue'], event_type = 'purchase') as total_revenue,
    countIf(event_type = 'purchase') / countIf(event_type = 'view') as conversion_rate,
    countIf(event_type = 'bounce') / countIf(event_type = 'view') as bounce_rate,
    avgIf(metrics['session_duration'], event_type = 'session_end') as avg_session_duration,
    countIf(event_type = 'page_view') / countIf(event_type = 'session_start') as page_views_per_session,
    countIf(event_type = 'add_to_cart') as add_to_cart_events,
    countIf(event_type = 'checkout_start') as checkout_events,
    countIf(event_type = 'purchase') as purchase_events,
    countIf(event_type = 'refund') as refund_events,
    now64(3) as created_at
FROM product_analytics_events
WHERE event_timestamp >= now() - INTERVAL 1 HOUR
GROUP BY product_id;

-- Top products by revenue (last 24 hours)
CREATE MATERIALIZED VIEW top_products_revenue_24h
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(toDate(now()))
ORDER BY (toDate(now()), total_revenue DESC)
AS SELECT
    product_id,
    toDate(now()) as date,
    sum(total_revenue) as total_revenue,
    sum(total_sales) as total_sales,
    sum(total_views) as total_views,
    sum(total_sales) / sum(total_views) as conversion_rate,
    now64(3) as created_at
FROM product_performance_aggregated
WHERE date = toDate(now())
    AND time_period = '1h'
GROUP BY product_id;

-- Product search trends
CREATE MATERIALIZED VIEW product_search_trends
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(toDate(now()))
ORDER BY (toDate(now()), search_query, total_searches DESC)
AS SELECT
    search_query,
    toDate(now()) as date,
    count() as total_searches,
    uniqExact(user_id) as unique_searchers,
    countIf(clicked_position > 0) as total_clicks,
    countIf(conversion_occurred = 1) as total_conversions,
    countIf(conversion_occurred = 1) / countIf(clicked_position > 0) as search_conversion_rate,
    now64(3) as created_at
FROM product_search_analytics
WHERE search_timestamp >= now() - INTERVAL 1 DAY
GROUP BY search_query;

-- Product recommendation performance
CREATE MATERIALIZED VIEW product_recommendation_performance
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(toDate(now()))
ORDER BY (toDate(now()), recommendation_type, recommendation_engine)
AS SELECT
    recommendation_type,
    recommendation_engine,
    toDate(now()) as date,
    count() as total_recommendations,
    countIf(clicked = 1) as total_clicks,
    countIf(purchased = 1) as total_purchases,
    countIf(clicked = 1) / count() as click_through_rate,
    countIf(purchased = 1) / countIf(clicked = 1) as conversion_rate,
    sum(conversion_value) as total_conversion_value,
    avg(recommendation_score) as avg_recommendation_score,
    now64(3) as created_at
FROM product_recommendation_analytics
WHERE recommendation_timestamp >= now() - INTERVAL 1 DAY
GROUP BY recommendation_type, recommendation_engine;

-- Indexes for performance optimization

-- Product analytics events indexes
CREATE INDEX idx_product_analytics_events_product_id ON product_analytics_events(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_analytics_events_event_type ON product_analytics_events(event_type) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_analytics_events_user_id ON product_analytics_events(user_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_analytics_events_session_id ON product_analytics_events(session_id) TYPE bloom_filter GRANULARITY 1;

-- Product performance aggregated indexes
CREATE INDEX idx_product_performance_agg_product_id ON product_performance_aggregated(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_performance_agg_date ON product_performance_aggregated(date) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_performance_agg_time_period ON product_performance_aggregated(time_period) TYPE bloom_filter GRANULARITY 1;

-- Product search analytics indexes
CREATE INDEX idx_product_search_analytics_product_id ON product_search_analytics(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_search_analytics_search_query ON product_search_analytics(search_query) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_search_analytics_user_id ON product_search_analytics(user_id) TYPE bloom_filter GRANULARITY 1;

-- Product recommendation analytics indexes
CREATE INDEX idx_product_recommendation_analytics_product_id ON product_recommendation_analytics(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_recommendation_analytics_recommendation_type ON product_recommendation_analytics(recommendation_type) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_recommendation_analytics_user_id ON product_recommendation_analytics(user_id) TYPE bloom_filter GRANULARITY 1;

-- Product price analytics indexes
CREATE INDEX idx_product_price_analytics_product_id ON product_price_analytics(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_price_analytics_price_change_timestamp ON product_price_analytics(price_change_timestamp) TYPE bloom_filter GRANULARITY 1;

-- Product inventory analytics indexes
CREATE INDEX idx_product_inventory_analytics_product_id ON product_inventory_analytics(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_inventory_analytics_stock_status ON product_inventory_analytics(stock_status) TYPE bloom_filter GRANULARITY 1;

-- Product category analytics indexes
CREATE INDEX idx_product_category_analytics_category_id ON product_category_analytics(category_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_category_analytics_category_name ON product_category_analytics(category_name) TYPE bloom_filter GRANULARITY 1;

-- Product trend analytics indexes
CREATE INDEX idx_product_trend_analytics_product_id ON product_trend_analytics(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_trend_analytics_trend_type ON product_trend_analytics(trend_type) TYPE bloom_filter GRANULARITY 1;

-- Product competitor analytics indexes
CREATE INDEX idx_product_competitor_analytics_product_id ON product_competitor_analytics(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_competitor_analytics_competitor_name ON product_competitor_analytics(competitor_name) TYPE bloom_filter GRANULARITY 1;

-- Product ML predictions indexes
CREATE INDEX idx_product_ml_predictions_product_id ON product_ml_predictions(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_ml_predictions_model_name ON product_ml_predictions(model_name) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_ml_predictions_prediction_type ON product_ml_predictions(prediction_type) TYPE bloom_filter GRANULARITY 1;

-- Product anomaly detection indexes
CREATE INDEX idx_product_anomaly_detection_product_id ON product_anomaly_detection(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_anomaly_detection_anomaly_type ON product_anomaly_detection(anomaly_type) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_product_anomaly_detection_anomaly_severity ON product_anomaly_detection(anomaly_severity) TYPE bloom_filter GRANULARITY 1;
