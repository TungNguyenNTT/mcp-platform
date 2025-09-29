-- Customer Intelligence ClickHouse Schema
-- Customer analytics and behavior tracking

-- Customer behavior events table
CREATE TABLE customer_behavior_events (
    event_date Date,
    event_time DateTime,
    customer_id String,
    event_type String,
    event_properties Map(String, String),
    session_id String,
    page_url String,
    device_type String,
    country String,
    city String,
    user_agent String,
    referrer String,
    ip_address String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, customer_id)
SETTINGS index_granularity = 8192;

-- Customer sentiment analysis table
CREATE TABLE customer_sentiment_analysis (
    date Date,
    customer_id String,
    sentiment_score Float32,
    sentiment_label String,
    feedback_count UInt32,
    positive_feedback UInt32,
    negative_feedback UInt32,
    neutral_feedback UInt32,
    source String,
    language String,
    confidence_score Float32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id)
SETTINGS index_granularity = 8192;

-- Customer segmentation table
CREATE TABLE customer_segments (
    date Date,
    customer_id String,
    segment_name String,
    segment_score Float32,
    persona_type String,
    engagement_level String,
    lifetime_value Decimal(10,2),
    behavior_score Float32,
    churn_probability Float32,
    next_purchase_probability Float32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id)
SETTINGS index_granularity = 8192;

-- Customer journey analytics table
CREATE TABLE customer_journey_analytics (
    date Date,
    customer_id String,
    journey_stage String,
    touchpoint String,
    channel String,
    conversion_value Decimal(10,2),
    time_to_convert UInt32,
    bounce_rate Float32,
    engagement_score Float32,
    session_duration UInt32,
    page_views UInt32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id, journey_stage)
SETTINGS index_granularity = 8192;

-- Customer support analytics table
CREATE TABLE customer_support_analytics (
    date Date,
    customer_id String,
    ticket_id String,
    ticket_type String,
    priority String,
    resolution_time UInt32,
    satisfaction_score Float32,
    first_response_time UInt32,
    escalation_count UInt32,
    resolution_method String,
    agent_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id, ticket_id)
SETTINGS index_granularity = 8192;

-- Customer lifetime value analytics table
CREATE TABLE customer_lifetime_value_analytics (
    date Date,
    customer_id String,
    total_revenue Decimal(12,2),
    total_orders UInt32,
    average_order_value Decimal(10,2),
    customer_age_days UInt32,
    predicted_lifetime_value Decimal(12,2),
    churn_risk_score Float32,
    next_purchase_date Date,
    cohort_month String,
    acquisition_channel String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id)
SETTINGS index_granularity = 8192;

-- Customer product preferences table
CREATE TABLE customer_product_preferences (
    date Date,
    customer_id String,
    category String,
    brand String,
    price_range String,
    preference_score Float32,
    purchase_frequency Float32,
    last_purchase_date Date,
    total_purchases UInt32,
    total_spent Decimal(10,2),
    recommendation_score Float32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id, category)
SETTINGS index_granularity = 8192;

-- Customer communication preferences table
CREATE TABLE customer_communication_preferences (
    date Date,
    customer_id String,
    communication_channel String,
    frequency_preference String,
    content_preference String,
    time_preference String,
    opt_in_status String,
    engagement_rate Float32,
    open_rate Float32,
    click_rate Float32,
    unsubscribe_rate Float32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id, communication_channel)
SETTINGS index_granularity = 8192;

-- Customer anomaly detection table
CREATE TABLE customer_anomaly_detection (
    date Date,
    customer_id String,
    anomaly_type String,
    anomaly_score Float32,
    severity String,
    description String,
    detected_at DateTime,
    resolved_at DateTime,
    false_positive Boolean,
    action_taken String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id, anomaly_type)
SETTINGS index_granularity = 8192;

-- Customer prediction models table
CREATE TABLE customer_prediction_models (
    date Date,
    customer_id String,
    model_name String,
    prediction_type String,
    prediction_value Float32,
    confidence_score Float32,
    model_version String,
    features_used Array(String),
    prediction_horizon UInt32,
    actual_value Float32,
    accuracy_score Float32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, customer_id, model_name)
SETTINGS index_granularity = 8192;
