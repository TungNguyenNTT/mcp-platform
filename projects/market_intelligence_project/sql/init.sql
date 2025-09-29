-- Market Intelligence Database Initialization Script
-- PostgreSQL schema for market intelligence data

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Market trends table
CREATE TABLE IF NOT EXISTS market_trends (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    trend_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    trend_type VARCHAR(50) NOT NULL,
    confidence_score DECIMAL(3,2),
    start_date DATE NOT NULL,
    end_date DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB
);

-- Competitors table
CREATE TABLE IF NOT EXISTS competitors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255),
    industry VARCHAR(100),
    market_share DECIMAL(5,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    tracking_config JSONB
);

-- Market niches table
CREATE TABLE IF NOT EXISTS market_niches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    niche_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    market_size DECIMAL(15,2),
    growth_rate DECIMAL(5,2),
    competition_level VARCHAR(20),
    opportunity_score DECIMAL(3,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    niche_data JSONB
);

-- Market sentiment table
CREATE TABLE IF NOT EXISTS market_sentiment (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    category VARCHAR(100) NOT NULL,
    sentiment_score DECIMAL(3,2) NOT NULL,
    sentiment_label VARCHAR(20) NOT NULL,
    mention_count INTEGER NOT NULL,
    positive_mentions INTEGER NOT NULL,
    negative_mentions INTEGER NOT NULL,
    neutral_mentions INTEGER NOT NULL,
    country VARCHAR(10),
    date DATE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_market_trends_category ON market_trends(category);
CREATE INDEX IF NOT EXISTS idx_market_trends_start_date ON market_trends(start_date);
CREATE INDEX IF NOT EXISTS idx_market_trends_confidence ON market_trends(confidence_score);
CREATE INDEX IF NOT EXISTS idx_market_trends_created_at ON market_trends(created_at);

CREATE INDEX IF NOT EXISTS idx_competitors_industry ON competitors(industry);
CREATE INDEX IF NOT EXISTS idx_competitors_market_share ON competitors(market_share);
CREATE INDEX IF NOT EXISTS idx_competitors_created_at ON competitors(created_at);

CREATE INDEX IF NOT EXISTS idx_market_niches_category ON market_niches(category);
CREATE INDEX IF NOT EXISTS idx_market_niches_opportunity_score ON market_niches(opportunity_score);
CREATE INDEX IF NOT EXISTS idx_market_niches_market_size ON market_niches(market_size);
CREATE INDEX IF NOT EXISTS idx_market_niches_created_at ON market_niches(created_at);

CREATE INDEX IF NOT EXISTS idx_market_sentiment_category ON market_sentiment(category);
CREATE INDEX IF NOT EXISTS idx_market_sentiment_date ON market_sentiment(date);
CREATE INDEX IF NOT EXISTS idx_market_sentiment_sentiment_score ON market_sentiment(sentiment_score);
CREATE INDEX IF NOT EXISTS idx_market_sentiment_created_at ON market_sentiment(created_at);

-- Insert sample data for testing
INSERT INTO market_trends (trend_name, category, trend_type, confidence_score, start_date, end_date, metadata) VALUES
('AI Integration', 'technology', 'growing', 0.85, '2024-01-01', NULL, '{"source": "industry_reports", "key_drivers": ["automation", "efficiency"]}'),
('Sustainability Focus', 'general', 'growing', 0.92, '2024-01-01', NULL, '{"source": "consumer_surveys", "key_drivers": ["environmental_awareness", "regulations"]}'),
('E-commerce Growth', 'retail', 'growing', 0.78, '2024-01-01', NULL, '{"source": "market_analysis", "key_drivers": ["digital_transformation", "convenience"]}'),
('Remote Work Tools', 'technology', 'stable', 0.65, '2023-06-01', '2024-06-01', '{"source": "usage_analytics", "key_drivers": ["hybrid_work", "productivity"]}');

INSERT INTO competitors (name, domain, industry, market_share, tracking_config) VALUES
('TechCorp Inc', 'techcorp.com', 'technology', 25.5, '{"tracking_enabled": true, "metrics": ["price", "product_count", "market_share"]}'),
('InnovateLabs', 'innovatelabs.com', 'technology', 18.2, '{"tracking_enabled": true, "metrics": ["price", "revenue", "social_media"]}'),
('FutureTech', 'futuretech.com', 'technology', 12.8, '{"tracking_enabled": true, "metrics": ["price", "product_count"]}'),
('EcoSolutions', 'ecosolutions.com', 'sustainability', 8.5, '{"tracking_enabled": true, "metrics": ["price", "market_share", "revenue"]}');

INSERT INTO market_niches (niche_name, category, market_size, growth_rate, competition_level, opportunity_score, niche_data) VALUES
('Eco-Friendly Electronics', 'technology', 50000000, 15.5, 'medium', 0.82, '{"target_audience": "environmentally_conscious", "key_benefits": ["sustainability", "energy_efficiency"]}'),
('Smart Home Automation', 'technology', 75000000, 22.3, 'high', 0.75, '{"target_audience": "tech_enthusiasts", "key_benefits": ["convenience", "energy_savings"]}'),
('Pet Tech Accessories', 'pet_care', 25000000, 18.7, 'low', 0.88, '{"target_audience": "pet_owners", "key_benefits": ["pet_health", "convenience"]}'),
('Sustainable Fashion', 'fashion', 40000000, 12.1, 'medium', 0.79, '{"target_audience": "fashion_conscious", "key_benefits": ["sustainability", "quality"]}');

INSERT INTO market_sentiment (category, sentiment_score, sentiment_label, mention_count, positive_mentions, negative_mentions, neutral_mentions, country, date) VALUES
('technology', 0.2, 'positive', 1000, 600, 200, 200, 'US', '2024-12-19'),
('technology', 0.1, 'positive', 1200, 650, 250, 300, 'US', '2024-12-18'),
('sustainability', 0.3, 'positive', 800, 500, 150, 150, 'US', '2024-12-19'),
('sustainability', 0.25, 'positive', 900, 550, 180, 170, 'US', '2024-12-18'),
('fashion', -0.1, 'negative', 600, 250, 300, 50, 'US', '2024-12-19'),
('fashion', 0.05, 'neutral', 700, 350, 200, 150, 'US', '2024-12-18');
