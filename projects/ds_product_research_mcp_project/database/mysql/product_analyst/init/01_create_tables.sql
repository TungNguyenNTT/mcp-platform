-- Product Analyst Database Initialization
-- This script creates the necessary tables for the DS Product Research MCP server

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS product_analyst;
USE product_analyst;

-- Products table
CREATE TABLE IF NOT EXISTS products (
    id VARCHAR(255) PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    price DECIMAL(10, 2),
    currency VARCHAR(3) DEFAULT 'USD',
    supplier_id VARCHAR(255),
    market_id VARCHAR(255),
    status ENUM('active', 'inactive', 'pending') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_supplier (supplier_id),
    INDEX idx_market (market_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);

-- Markets table
CREATE TABLE IF NOT EXISTS markets (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    region VARCHAR(100),
    size ENUM('small', 'medium', 'large') DEFAULT 'medium',
    growth_rate DECIMAL(5, 4),
    competition_level ENUM('low', 'medium', 'high') DEFAULT 'medium',
    profit_potential DECIMAL(5, 4),
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_region (region),
    INDEX idx_size (size),
    INDEX idx_status (status)
);

-- Suppliers table
CREATE TABLE IF NOT EXISTS suppliers (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    rating DECIMAL(3, 2),
    location VARCHAR(255),
    response_time VARCHAR(50),
    minimum_order INT DEFAULT 1,
    payment_terms VARCHAR(100),
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_rating (rating),
    INDEX idx_location (location),
    INDEX idx_status (status)
);

-- Product analysis table
CREATE TABLE IF NOT EXISTS product_analysis (
    id VARCHAR(255) PRIMARY KEY,
    product_id VARCHAR(255) NOT NULL,
    analysis_type ENUM('sales_volume', 'search_volume', 'profit_potential', 'competitor', 'social_media') NOT NULL,
    analysis_data JSON,
    confidence_score DECIMAL(3, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product_id (product_id),
    INDEX idx_analysis_type (analysis_type),
    INDEX idx_created_at (created_at)
);

-- Competitors table
CREATE TABLE IF NOT EXISTS competitors (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    product_id VARCHAR(255),
    price DECIMAL(10, 2),
    rating DECIMAL(3, 2),
    market_share DECIMAL(5, 4),
    strengths JSON,
    weaknesses JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product_id (product_id),
    INDEX idx_rating (rating),
    INDEX idx_market_share (market_share)
);

-- Social media data table
CREATE TABLE IF NOT EXISTS social_media_data (
    id VARCHAR(255) PRIMARY KEY,
    product_id VARCHAR(255) NOT NULL,
    platform VARCHAR(50) NOT NULL,
    mentions INT DEFAULT 0,
    sentiment_score DECIMAL(3, 2),
    engagement_rate DECIMAL(5, 4),
    reach INT DEFAULT 0,
    influencers JSON,
    trending_topics JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product_id (product_id),
    INDEX idx_platform (platform),
    INDEX idx_sentiment_score (sentiment_score),
    INDEX idx_created_at (created_at)
);

-- Samples table
CREATE TABLE IF NOT EXISTS samples (
    id VARCHAR(255) PRIMARY KEY,
    product_id VARCHAR(255) NOT NULL,
    sample_type ENUM('product', 'market', 'trend') NOT NULL,
    sample_data JSON,
    test_parameters JSON,
    status ENUM('active', 'completed', 'failed') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product_id (product_id),
    INDEX idx_sample_type (sample_type),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);

-- User preferences table
CREATE TABLE IF NOT EXISTS user_preferences (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    last_viewed_market_id VARCHAR(255),
    favorite_categories JSON,
    preferred_regions JSON,
    notification_settings JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (last_viewed_market_id) REFERENCES markets(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_last_viewed_market (last_viewed_market_id)
);

-- Create views for common queries
CREATE OR REPLACE VIEW product_summary AS
SELECT 
    p.id,
    p.title,
    p.category,
    p.price,
    p.currency,
    s.name as supplier_name,
    s.rating as supplier_rating,
    m.name as market_name,
    m.region as market_region,
    p.status,
    p.created_at,
    p.updated_at
FROM products p
LEFT JOIN suppliers s ON p.supplier_id = s.id
LEFT JOIN markets m ON p.market_id = m.id;

CREATE OR REPLACE VIEW market_performance AS
SELECT 
    m.id,
    m.name,
    m.category,
    m.region,
    m.growth_rate,
    m.competition_level,
    m.profit_potential,
    COUNT(p.id) as product_count,
    AVG(p.price) as avg_product_price,
    m.created_at,
    m.updated_at
FROM markets m
LEFT JOIN products p ON m.id = p.market_id AND p.status = 'active'
GROUP BY m.id, m.name, m.category, m.region, m.growth_rate, m.competition_level, m.profit_potential, m.created_at, m.updated_at;
