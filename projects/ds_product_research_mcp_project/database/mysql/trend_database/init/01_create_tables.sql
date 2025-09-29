-- Trend Database Initialization
-- This script creates the necessary tables for trend analysis

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS trend_database;
USE trend_database;

-- Trends table
CREATE TABLE IF NOT EXISTS trends (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    trend_type ENUM('product', 'market', 'social', 'seasonal') NOT NULL,
    confidence_score DECIMAL(3, 2),
    start_date DATE NOT NULL,
    end_date DATE,
    trend_direction ENUM('up', 'down', 'stable') DEFAULT 'stable',
    trend_strength DECIMAL(3, 2),
    description TEXT,
    metadata JSON,
    status ENUM('active', 'inactive', 'completed') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_trend_type (trend_type),
    INDEX idx_confidence_score (confidence_score),
    INDEX idx_start_date (start_date),
    INDEX idx_end_date (end_date),
    INDEX idx_trend_direction (trend_direction),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);

-- Trend data points table
CREATE TABLE IF NOT EXISTS trend_data_points (
    id VARCHAR(255) PRIMARY KEY,
    trend_id VARCHAR(255) NOT NULL,
    date DATE NOT NULL,
    value DECIMAL(15, 4),
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (trend_id) REFERENCES trends(id) ON DELETE CASCADE,
    INDEX idx_trend_id (trend_id),
    INDEX idx_date (date),
    INDEX idx_value (value),
    UNIQUE KEY unique_trend_date (trend_id, date)
);

-- Trend forecasts table
CREATE TABLE IF NOT EXISTS trend_forecasts (
    id VARCHAR(255) PRIMARY KEY,
    trend_id VARCHAR(255) NOT NULL,
    forecast_date DATE NOT NULL,
    predicted_value DECIMAL(15, 4),
    confidence_interval_lower DECIMAL(15, 4),
    confidence_interval_upper DECIMAL(15, 4),
    confidence_level DECIMAL(3, 2),
    forecast_model VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (trend_id) REFERENCES trends(id) ON DELETE CASCADE,
    INDEX idx_trend_id (trend_id),
    INDEX idx_forecast_date (forecast_date),
    INDEX idx_predicted_value (predicted_value),
    INDEX idx_confidence_level (confidence_level)
);

-- Trend categories table
CREATE TABLE IF NOT EXISTS trend_categories (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    parent_category_id VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_category_id) REFERENCES trend_categories(id) ON DELETE SET NULL,
    INDEX idx_name (name),
    INDEX idx_parent_category (parent_category_id),
    INDEX idx_is_active (is_active)
);

-- Trend keywords table
CREATE TABLE IF NOT EXISTS trend_keywords (
    id VARCHAR(255) PRIMARY KEY,
    keyword VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    search_volume INT DEFAULT 0,
    competition_level ENUM('low', 'medium', 'high') DEFAULT 'medium',
    trend_score DECIMAL(3, 2),
    trend_direction ENUM('up', 'down', 'stable') DEFAULT 'stable',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_keyword (keyword),
    INDEX idx_category (category),
    INDEX idx_search_volume (search_volume),
    INDEX idx_trend_score (trend_score),
    INDEX idx_trend_direction (trend_direction)
);

-- Trend analysis table
CREATE TABLE IF NOT EXISTS trend_analysis (
    id VARCHAR(255) PRIMARY KEY,
    trend_id VARCHAR(255) NOT NULL,
    analysis_type ENUM('seasonal', 'cyclical', 'trend', 'irregular') NOT NULL,
    analysis_data JSON,
    insights JSON,
    recommendations JSON,
    confidence_score DECIMAL(3, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (trend_id) REFERENCES trends(id) ON DELETE CASCADE,
    INDEX idx_trend_id (trend_id),
    INDEX idx_analysis_type (analysis_type),
    INDEX idx_confidence_score (confidence_score),
    INDEX idx_created_at (created_at)
);

-- AI summaries table
CREATE TABLE IF NOT EXISTS ai_summaries (
    id VARCHAR(255) PRIMARY KEY,
    trend_id VARCHAR(255) NOT NULL,
    summary_type ENUM('brief', 'detailed', 'executive') NOT NULL,
    summary_text TEXT NOT NULL,
    key_points JSON,
    confidence_score DECIMAL(3, 2),
    model_version VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (trend_id) REFERENCES trends(id) ON DELETE CASCADE,
    INDEX idx_trend_id (trend_id),
    INDEX idx_summary_type (summary_type),
    INDEX idx_confidence_score (confidence_score),
    INDEX idx_created_at (created_at)
);

-- Trend filters table
CREATE TABLE IF NOT EXISTS trend_filters (
    id VARCHAR(255) PRIMARY KEY,
    filter_name VARCHAR(255) NOT NULL,
    filter_type ENUM('category', 'date_range', 'confidence', 'trend_direction') NOT NULL,
    filter_value JSON NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_filter_name (filter_name),
    INDEX idx_filter_type (filter_type),
    INDEX idx_is_active (is_active)
);

-- Create views for common queries
CREATE OR REPLACE VIEW active_trends_summary AS
SELECT 
    t.id,
    t.name,
    t.category,
    t.trend_type,
    t.confidence_score,
    t.trend_direction,
    t.trend_strength,
    t.start_date,
    t.end_date,
    COUNT(tdp.id) as data_points_count,
    AVG(tdp.value) as avg_value,
    MAX(tdp.date) as last_data_date,
    t.created_at,
    t.updated_at
FROM trends t
LEFT JOIN trend_data_points tdp ON t.id = tdp.trend_id
WHERE t.status = 'active'
GROUP BY t.id, t.name, t.category, t.trend_type, t.confidence_score, t.trend_direction, t.trend_strength, t.start_date, t.end_date, t.created_at, t.updated_at;

CREATE OR REPLACE VIEW trend_performance AS
SELECT 
    t.id,
    t.name,
    t.category,
    t.trend_type,
    t.confidence_score,
    t.trend_direction,
    t.trend_strength,
    COUNT(tdp.id) as total_data_points,
    COUNT(tf.id) as total_forecasts,
    COUNT(ta.id) as total_analyses,
    COUNT(ais.id) as total_ai_summaries,
    t.created_at,
    t.updated_at
FROM trends t
LEFT JOIN trend_data_points tdp ON t.id = tdp.trend_id
LEFT JOIN trend_forecasts tf ON t.id = tf.trend_id
LEFT JOIN trend_analysis ta ON t.id = ta.trend_id
LEFT JOIN ai_summaries ais ON t.id = ais.trend_id
GROUP BY t.id, t.name, t.category, t.trend_type, t.confidence_score, t.trend_direction, t.trend_strength, t.created_at, t.updated_at;
