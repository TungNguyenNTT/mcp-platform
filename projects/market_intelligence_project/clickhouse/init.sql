-- Market Intelligence ClickHouse Analytics Tables
-- ClickHouse schema for analytics and time-series data

-- Market trend analytics table
CREATE TABLE IF NOT EXISTS market_trend_analytics (
    event_date Date,
    event_time DateTime,
    trend_id String,
    trend_name String,
    category String,
    trend_strength Float32,
    market_volume Decimal(15,2),
    competitor_count UInt32,
    country String,
    region String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, trend_id);

-- Competitor tracking events table
CREATE TABLE IF NOT EXISTS competitor_tracking_events (
    event_date Date,
    event_time DateTime,
    competitor_id String,
    competitor_name String,
    event_type String,
    price_change Decimal(10,2),
    product_count UInt32,
    market_share Float32,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, competitor_id);

-- Market sentiment analysis table
CREATE TABLE IF NOT EXISTS market_sentiment_analysis (
    date Date,
    category String,
    sentiment_score Float32,
    sentiment_label String,
    mention_count UInt32,
    positive_mentions UInt32,
    negative_mentions UInt32,
    neutral_mentions UInt32,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, category, country);

-- Market sizing analytics table
CREATE TABLE IF NOT EXISTS market_sizing_analytics (
    date Date,
    category String,
    geographic_scope String,
    market_size Decimal(15,2),
    growth_rate Float32,
    segment_breakdown String,
    key_drivers String,
    confidence_score Float32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, category, geographic_scope);

-- Niche identification analytics table
CREATE TABLE IF NOT EXISTS niche_identification_analytics (
    date Date,
    category String,
    niche_name String,
    opportunity_score Float32,
    market_size Decimal(15,2),
    growth_rate Float32,
    competition_level String,
    discovery_method String,
    confidence_score Float32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, category, niche_name);

-- Insert sample analytics data
INSERT INTO market_trend_analytics VALUES
('2024-12-19', '2024-12-19 10:00:00', 'trend-1', 'AI Integration', 'technology', 0.85, 1000000000, 15, 'US', 'North America'),
('2024-12-19', '2024-12-19 11:00:00', 'trend-2', 'Sustainability Focus', 'general', 0.92, 800000000, 12, 'US', 'North America'),
('2024-12-19', '2024-12-19 12:00:00', 'trend-3', 'E-commerce Growth', 'retail', 0.78, 1200000000, 20, 'US', 'North America'),
('2024-12-18', '2024-12-18 10:00:00', 'trend-1', 'AI Integration', 'technology', 0.82, 950000000, 14, 'US', 'North America'),
('2024-12-18', '2024-12-18 11:00:00', 'trend-2', 'Sustainability Focus', 'general', 0.89, 780000000, 11, 'US', 'North America');

INSERT INTO competitor_tracking_events VALUES
('2024-12-19', '2024-12-19 10:00:00', 'comp-1', 'TechCorp Inc', 'price_change', 5.50, 150, 25.5, 'US'),
('2024-12-19', '2024-12-19 10:30:00', 'comp-2', 'InnovateLabs', 'product_launch', 0.00, 200, 18.2, 'US'),
('2024-12-19', '2024-12-19 11:00:00', 'comp-3', 'FutureTech', 'market_share_change', -2.10, 120, 12.8, 'US'),
('2024-12-18', '2024-12-18 10:00:00', 'comp-1', 'TechCorp Inc', 'price_change', 3.20, 145, 25.8, 'US'),
('2024-12-18', '2024-12-18 10:30:00', 'comp-2', 'InnovateLabs', 'market_share_change', 1.50, 195, 17.8, 'US');

INSERT INTO market_sentiment_analysis VALUES
('2024-12-19', 'technology', 0.2, 'positive', 1000, 600, 200, 200, 'US'),
('2024-12-19', 'sustainability', 0.3, 'positive', 800, 500, 150, 150, 'US'),
('2024-12-19', 'fashion', -0.1, 'negative', 600, 250, 300, 50, 'US'),
('2024-12-18', 'technology', 0.1, 'positive', 1200, 650, 250, 300, 'US'),
('2024-12-18', 'sustainability', 0.25, 'positive', 900, 550, 180, 170, 'US');

INSERT INTO market_sizing_analytics VALUES
('2024-12-19', 'technology', 'global', 1000000000, 8.5, '{"premium": 200000000, "mid_range": 400000000, "budget": 400000000}', '["AI adoption", "Digital transformation"]', 0.85),
('2024-12-19', 'sustainability', 'global', 800000000, 12.1, '{"eco_products": 300000000, "sustainable_services": 500000000}', '["Environmental awareness", "Regulations"]', 0.92),
('2024-12-18', 'technology', 'global', 950000000, 8.2, '{"premium": 190000000, "mid_range": 380000000, "budget": 380000000}', '["AI adoption", "Digital transformation"]', 0.82);

INSERT INTO niche_identification_analytics VALUES
('2024-12-19', 'technology', 'Eco-Friendly Electronics', 0.82, 50000000, 15.5, 'medium', 'ai_analysis', 0.85),
('2024-12-19', 'technology', 'Smart Home Automation', 0.75, 75000000, 22.3, 'high', 'ai_analysis', 0.78),
('2024-12-19', 'pet_care', 'Pet Tech Accessories', 0.88, 25000000, 18.7, 'low', 'ai_analysis', 0.90),
('2024-12-18', 'technology', 'Eco-Friendly Electronics', 0.80, 48000000, 15.2, 'medium', 'ai_analysis', 0.83),
('2024-12-18', 'fashion', 'Sustainable Fashion', 0.79, 40000000, 12.1, 'medium', 'ai_analysis', 0.81);
