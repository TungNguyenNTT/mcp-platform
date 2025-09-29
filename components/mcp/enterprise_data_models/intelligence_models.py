"""
Intelligence Category Models for Enterprise Data Models

AI-driven analytics and insights models for different intelligence categories.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from decimal import Decimal
import uuid

from .base import BaseEntity, ValidationMixin
from .enums import PlatformType, CompetitionLevel
from .common import VectorEmbedding


class MarketTrend(BaseEntity):
    """Market trend entity with comprehensive market intelligence and predictive analytics"""
    
    # Basic Trend Information
    trend_identifier: str = Field(..., max_length=100, description="Unique trend identifier")
    name: str = Field(..., max_length=300, description="Trend name")
    description: Optional[str] = Field(None, description="Trend description")
    category: str = Field(..., max_length=100, description="Trend category")
    subcategory: Optional[str] = Field(None, max_length=100, description="Trend subcategory")
    
    # Market Scope
    market_segment: Optional[str] = Field(None, max_length=200, description="Market segment")
    geographic_scope: List[str] = Field(default_factory=list, description="Geographic scope")
    product_categories_affected: List[str] = Field(default_factory=list, description="Product categories affected")
    target_demographics: Dict[str, Any] = Field(default_factory=dict, description="Target demographics")
    
    # Trend Characteristics
    trend_type: str = Field(..., max_length=100, description="Trend type")
    trend_direction: str = Field(..., max_length=50, description="Trend direction")
    trend_strength: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Trend strength")
    trend_velocity: Decimal = Field(default=Decimal('0.00'), ge=0, description="Trend velocity")
    trend_acceleration: Decimal = Field(default=Decimal('0.00'), ge=0, description="Trend acceleration")
    
    # Temporal Analysis
    trend_start_date: Optional[date] = Field(None, description="Trend start date")
    trend_peak_date: Optional[date] = Field(None, description="Trend peak date")
    trend_end_date: Optional[date] = Field(None, description="Trend end date")
    trend_duration_days: Optional[int] = Field(None, ge=0, description="Trend duration in days")
    trend_lifecycle_stage: str = Field(default="emerging", max_length=50, description="Trend lifecycle stage")
    
    # Impact Assessment
    market_impact_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Market impact score")
    revenue_impact_estimate: Decimal = Field(default=Decimal('0.00'), ge=0, description="Revenue impact estimate")
    competitive_impact_level: str = Field(default="medium", max_length=50, description="Competitive impact level")
    consumer_adoption_rate: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Consumer adoption rate")
    
    # Confidence & Reliability
    trend_confidence_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Trend confidence score")
    data_quality_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Data quality score")
    source_reliability_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Source reliability score")
    analytical_certainty_level: str = Field(default="moderate", max_length=50, description="Analytical certainty level")
    
    # Predictive Analytics
    growth_rate_percentage: Decimal = Field(default=Decimal('0.00'), ge=-100, le=1000, description="Growth rate percentage")
    projected_peak_value: Decimal = Field(default=Decimal('0.00'), ge=0, description="Projected peak value")
    sustainability_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Sustainability score")
    disruption_potential: str = Field(default="low", max_length=50, description="Disruption potential")
    
    # Market Drivers
    primary_drivers: List[str] = Field(default_factory=list, description="Primary drivers")
    supporting_factors: List[str] = Field(default_factory=list, description="Supporting factors")
    inhibiting_factors: List[str] = Field(default_factory=list, description="Inhibiting factors")
    external_influences: List[str] = Field(default_factory=list, description="External influences")
    
    # Competitive Landscape
    competitive_response_level: str = Field(default="low", max_length=50, description="Competitive response level")
    market_saturation_level: str = Field(default="low", max_length=50, description="Market saturation level")
    entry_barrier_height: str = Field(default="medium", max_length=50, description="Entry barrier height")
    competitive_intensity_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Competitive intensity score")
    
    # Consumer Analysis
    consumer_interest_level: str = Field(default="moderate", max_length=50, description="Consumer interest level")
    demand_elasticity: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Demand elasticity")
    price_sensitivity_level: str = Field(default="medium", max_length=50, description="Price sensitivity level")
    seasonal_variation_pattern: Dict[str, Any] = Field(default_factory=dict, description="Seasonal variation pattern")
    
    # Strategic Opportunities
    opportunity_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Opportunity score")
    strategic_priority_level: str = Field(default="medium", max_length=50, description="Strategic priority level")
    investment_attractiveness: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Investment attractiveness")
    risk_assessment_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Risk assessment score")
    
    # Geographic Analysis
    regional_performance: Dict[str, Any] = Field(default_factory=dict, description="Regional performance")
    cultural_adaptation_requirements: List[str] = Field(default_factory=list, description="Cultural adaptation requirements")
    regulatory_considerations: List[str] = Field(default_factory=list, description="Regulatory considerations")
    localization_complexity: str = Field(default="medium", max_length=50, description="Localization complexity")
    
    # AI Intelligence
    ai_prediction_confidence: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="AI prediction confidence")
    ai_trend_analysis: Dict[str, Any] = Field(default_factory=dict, description="AI trend analysis")
    ai_market_insights: Dict[str, Any] = Field(default_factory=dict, description="AI market insights")
    ai_competitive_analysis: Dict[str, Any] = Field(default_factory=dict, description="AI competitive analysis")
    
    # Enhanced Intelligence
    data_source_confidence: Dict[str, Decimal] = Field(default_factory=dict, description="Data source confidence")
    cross_source_validation_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Cross-source validation score")
    source_reliability_weights: Dict[str, Decimal] = Field(default_factory=dict, description="Source reliability weights")
    data_freshness_scores: Dict[str, Decimal] = Field(default_factory=dict, description="Data freshness scores")
    
    # Predictive Analytics Enhancement
    trend_persistence_probability: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Trend persistence probability")
    trend_reversal_indicators: List[str] = Field(default_factory=list, description="Trend reversal indicators")
    trend_amplification_factors: List[str] = Field(default_factory=list, description="Trend amplification factors")
    trend_dampening_factors: List[str] = Field(default_factory=list, description="Trend dampening factors")
    
    # Market Dynamics Enhancement
    market_volatility_index: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Market volatility index")
    competitive_intensity_trend: Dict[str, Any] = Field(default_factory=dict, description="Competitive intensity trend")
    market_saturation_velocity: Decimal = Field(default=Decimal('0.00'), ge=0, description="Market saturation velocity")
    entry_barrier_evolution: Dict[str, Any] = Field(default_factory=dict, description="Entry barrier evolution")
    
    # Consumer Behavior Enhancement
    consumer_adoption_curve: Dict[str, Any] = Field(default_factory=dict, description="Consumer adoption curve")
    consumer_sentiment_trend: Dict[str, Any] = Field(default_factory=dict, description="Consumer sentiment trend")
    demographic_penetration: Dict[str, Any] = Field(default_factory=dict, description="Demographic penetration")
    psychographic_alignment: Dict[str, Any] = Field(default_factory=dict, description="Psychographic alignment")
    
    # Economic Impact Enhancement
    economic_sensitivity_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Economic sensitivity score")
    inflation_impact_assessment: Dict[str, Any] = Field(default_factory=dict, description="Inflation impact assessment")
    currency_fluctuation_impact: Dict[str, Any] = Field(default_factory=dict, description="Currency fluctuation impact")
    economic_cycle_correlation: Decimal = Field(default=Decimal('0.00'), ge=-1, le=1, description="Economic cycle correlation")
    
    # Technology Impact Enhancement
    technology_dependency_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Technology dependency score")
    innovation_impact_assessment: Dict[str, Any] = Field(default_factory=dict, description="Innovation impact assessment")
    digital_transformation_correlation: Decimal = Field(default=Decimal('0.00'), ge=-1, le=1, description="Digital transformation correlation")
    technology_adoption_curve: Dict[str, Any] = Field(default_factory=dict, description="Technology adoption curve")
    
    # Regulatory Impact Enhancement
    regulatory_risk_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Regulatory risk score")
    compliance_requirements: List[str] = Field(default_factory=list, description="Compliance requirements")
    policy_impact_assessment: Dict[str, Any] = Field(default_factory=dict, description="Policy impact assessment")
    regulatory_trend_alignment: Decimal = Field(default=Decimal('0.00'), ge=-1, le=1, description="Regulatory trend alignment")
    
    @field_validator('trend_direction')
    @classmethod
    def validate_trend_direction(cls, v):
        valid_directions = ['upward', 'downward', 'stable', 'volatile', 'cyclical']
        if v not in valid_directions:
            raise ValueError(f'Invalid trend direction: {v}')
        return v
    
    @field_validator('trend_lifecycle_stage')
    @classmethod
    def validate_lifecycle_stage(cls, v):
        valid_stages = ['emerging', 'growing', 'mature', 'declining', 'transforming']
        if v not in valid_stages:
            raise ValueError(f'Invalid lifecycle stage: {v}')
        return v


class CustomerBehavior(BaseEntity):
    """Customer behavior entity with privacy-compliant analytics and behavioral intelligence"""
    
    # Aggregation Period
    aggregation_period_start: datetime = Field(..., description="Aggregation period start")
    aggregation_period_end: datetime = Field(..., description="Aggregation period end")
    
    # Merchant Context (Non-PII)
    merchant_id: uuid.UUID = Field(..., description="Merchant ID")
    store_identifier: str = Field(..., max_length=200, description="Store identifier")
    store_category: Optional[str] = Field(None, max_length=100, description="Store category")
    store_geographic_region: Optional[str] = Field(None, max_length=100, description="Store geographic region")
    
    # Privacy Protection
    customer_cohort_size: int = Field(..., ge=5, description="Customer cohort size")
    aggregation_method: str = Field(default="differential_privacy", max_length=100, description="Aggregation method")
    privacy_epsilon_consumed: Decimal = Field(default=Decimal('0.000000'), ge=0, le=1, description="Privacy epsilon consumed")
    k_anonymity_level: int = Field(default=5, ge=5, description="K-anonymity level")
    
    # Behavioral Analytics (Aggregated)
    average_session_duration_minutes: Decimal = Field(default=Decimal('0.00'), ge=0, description="Average session duration")
    median_session_duration_minutes: Decimal = Field(default=Decimal('0.00'), ge=0, description="Median session duration")
    total_page_views_aggregated: int = Field(default=0, ge=0, description="Total page views aggregated")
    unique_page_views_aggregated: int = Field(default=0, ge=0, description="Unique page views aggregated")
    bounce_rate_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Bounce rate percentage")
    
    # Product Interaction (Privacy-Protected)
    products_viewed_per_session_avg: Decimal = Field(default=Decimal('0.00'), ge=0, description="Products viewed per session average")
    product_detail_view_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Product detail view rate")
    add_to_cart_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Add to cart rate")
    cart_abandonment_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Cart abandonment rate")
    checkout_initiation_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Checkout initiation rate")
    
    # Engagement Depth
    scroll_depth_average_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Scroll depth average percentage")
    time_on_product_pages_avg_seconds: int = Field(default=0, ge=0, description="Time on product pages average seconds")
    search_queries_per_session_avg: Decimal = Field(default=Decimal('0.00'), ge=0, description="Search queries per session average")
    filter_usage_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Filter usage rate")
    wishlist_interaction_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Wishlist interaction rate")
    
    # Conversion Intelligence
    conversion_rate_percentage: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Conversion rate percentage")
    average_order_value: Decimal = Field(default=Decimal('0.00'), ge=0, description="Average order value")
    median_order_value: Decimal = Field(default=Decimal('0.00'), ge=0, description="Median order value")
    repeat_purchase_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Repeat purchase rate")
    customer_lifetime_value_avg: Decimal = Field(default=Decimal('0.00'), ge=0, description="Customer lifetime value average")
    
    # Temporal Patterns
    peak_activity_hour_of_day: Optional[int] = Field(None, ge=0, le=23, description="Peak activity hour of day")
    peak_activity_day_of_week: Optional[int] = Field(None, ge=0, le=6, description="Peak activity day of week")
    seasonal_activity_pattern: Optional[str] = Field(None, max_length=100, description="Seasonal activity pattern")
    weekend_vs_weekday_ratio: Decimal = Field(default=Decimal('1.00'), ge=0, description="Weekend vs weekday ratio")
    
    # Device & Channel
    mobile_usage_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Mobile usage percentage")
    desktop_usage_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Desktop usage percentage")
    tablet_usage_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Tablet usage percentage")
    organic_traffic_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Organic traffic percentage")
    paid_traffic_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Paid traffic percentage")
    social_traffic_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Social traffic percentage")
    
    # Geographic & Demographic (Broad Categories)
    geographic_distribution: Dict[str, Any] = Field(default_factory=dict, description="Geographic distribution")
    age_group_distribution: Dict[str, Any] = Field(default_factory=dict, description="Age group distribution")
    gender_distribution: Dict[str, Any] = Field(default_factory=dict, description="Gender distribution")
    
    # Customer Journey
    average_days_to_first_purchase: Decimal = Field(default=Decimal('0.00'), ge=0, description="Average days to first purchase")
    average_touchpoints_before_purchase: Decimal = Field(default=Decimal('0.00'), ge=0, description="Average touchpoints before purchase")
    most_common_entry_points: List[str] = Field(default_factory=list, description="Most common entry points")
    most_common_exit_points: List[str] = Field(default_factory=list, description="Most common exit points")
    cross_category_browsing_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Cross category browsing rate")
    
    # Engagement Quality
    high_engagement_session_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="High engagement session rate")
    content_interaction_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Content interaction rate")
    social_sharing_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Social sharing rate")
    review_submission_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Review submission rate")
    customer_service_interaction_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Customer service interaction rate")
    
    # Predictive Indicators
    churn_risk_cohort_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Churn risk cohort percentage")
    high_value_customer_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="High value customer percentage")
    expansion_opportunity_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Expansion opportunity rate")
    loyalty_program_engagement_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Loyalty program engagement rate")
    
    # Enhanced Behavioral Segmentation
    customer_segment_primary: str = Field(default="general", max_length=100, description="Primary customer segment")
    customer_segment_secondary: Optional[str] = Field(None, max_length=100, description="Secondary customer segment")
    behavioral_archetype: str = Field(default="explorer", max_length=100, description="Behavioral archetype")
    engagement_level: str = Field(default="moderate", max_length=50, description="Engagement level")
    
    # Enhanced Purchase Intelligence
    purchase_decision_factors: List[str] = Field(default_factory=list, description="Purchase decision factors")
    price_sensitivity_level: str = Field(default="medium", max_length=50, description="Price sensitivity level")
    brand_loyalty_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Brand loyalty score")
    product_preference_patterns: Dict[str, Any] = Field(default_factory=dict, description="Product preference patterns")
    
    # Enhanced Digital Behavior
    digital_native_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Digital native score")
    mobile_first_behavior: bool = Field(default=False, description="Mobile first behavior")
    social_commerce_engagement: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Social commerce engagement")
    omnichannel_usage_pattern: Dict[str, Any] = Field(default_factory=dict, description="Omnichannel usage pattern")
    
    # Enhanced Content Engagement
    content_preference_types: List[str] = Field(default_factory=list, description="Content preference types")
    content_consumption_pattern: Dict[str, Any] = Field(default_factory=dict, description="Content consumption pattern")
    social_sharing_behavior: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Social sharing behavior")
    user_generated_content_participation: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="User generated content participation")
    
    # Enhanced Communication Preferences
    communication_channel_preferences: List[str] = Field(default_factory=list, description="Communication channel preferences")
    notification_engagement_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Notification engagement rate")
    email_marketing_responsiveness: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Email marketing responsiveness")
    social_media_engagement_level: str = Field(default="moderate", max_length=50, description="Social media engagement level")
    
    # Enhanced Seasonal Behavior
    seasonal_purchase_patterns: Dict[str, Any] = Field(default_factory=dict, description="Seasonal purchase patterns")
    holiday_shopping_behavior: Dict[str, Any] = Field(default_factory=dict, description="Holiday shopping behavior")
    seasonal_engagement_variation: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Seasonal engagement variation")
    weather_sensitivity_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Weather sensitivity score")
    
    # Enhanced Lifecycle Intelligence
    customer_lifecycle_stage: str = Field(default="new", max_length=50, description="Customer lifecycle stage")
    lifecycle_progression_velocity: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Lifecycle progression velocity")
    lifecycle_optimization_opportunities: List[str] = Field(default_factory=list, description="Lifecycle optimization opportunities")
    retention_strategy_effectiveness: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Retention strategy effectiveness")
    
    # Data Quality
    data_completeness_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Data completeness score")
    data_accuracy_confidence: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Data accuracy confidence")
    statistical_significance_level: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Statistical significance level")
    margin_of_error_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Margin of error percentage")
    
    # Privacy & Compliance
    privacy_compliance_status: str = Field(default="compliant", max_length=50, description="Privacy compliance status")
    data_retention_policy: str = Field(default="standard", max_length=100, description="Data retention policy")
    consent_management_status: str = Field(default="active", max_length=50, description="Consent management status")
    anonymization_technique: str = Field(default="differential_privacy", max_length=100, description="Anonymization technique")
    
    # AI Intelligence
    ai_behavioral_patterns: Dict[str, Any] = Field(default_factory=dict, description="AI behavioral patterns")
    ai_predictive_insights: Dict[str, Any] = Field(default_factory=dict, description="AI predictive insights")
    ai_segmentation_analysis: Dict[str, Any] = Field(default_factory=dict, description="AI segmentation analysis")
    ai_engagement_optimization: Dict[str, Any] = Field(default_factory=dict, description="AI engagement optimization")
    
    # Enhanced AI-Driven Insights
    ai_behavioral_prediction_confidence: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="AI behavioral prediction confidence")
    ai_personalization_effectiveness: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="AI personalization effectiveness")
    ai_recommendation_acceptance_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="AI recommendation acceptance rate")
    ai_engagement_optimization_insights: Dict[str, Any] = Field(default_factory=dict, description="AI engagement optimization insights")
    
    @field_validator('aggregation_period_end')
    @classmethod
    def validate_aggregation_period(cls, v, info):
        if 'aggregation_period_start' in info.data and v <= info.data['aggregation_period_start']:
            raise ValueError('aggregation_period_end must be after aggregation_period_start')
        return v


class SystemMonitoring(BaseEntity):
    """System monitoring entity with operational intelligence and performance analytics"""
    
    # Basic Information
    system_name: str = Field(..., max_length=200, description="System name")
    component_name: str = Field(..., max_length=200, description="Component name")
    monitoring_period_start: datetime = Field(..., description="Monitoring period start")
    monitoring_period_end: datetime = Field(..., description="Monitoring period end")
    
    # System Health
    overall_health_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Overall health score")
    availability_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Availability percentage")
    uptime_seconds: int = Field(default=0, ge=0, description="Uptime in seconds")
    downtime_seconds: int = Field(default=0, ge=0, description="Downtime in seconds")
    
    # Performance Metrics
    response_time_avg_ms: Decimal = Field(default=Decimal('0.00'), ge=0, description="Average response time in milliseconds")
    response_time_p95_ms: Decimal = Field(default=Decimal('0.00'), ge=0, description="95th percentile response time")
    response_time_p99_ms: Decimal = Field(default=Decimal('0.00'), ge=0, description="99th percentile response time")
    throughput_requests_per_second: Decimal = Field(default=Decimal('0.00'), ge=0, description="Throughput requests per second")
    
    # Resource Utilization
    cpu_usage_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="CPU usage percentage")
    memory_usage_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Memory usage percentage")
    disk_usage_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Disk usage percentage")
    network_bandwidth_usage_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Network bandwidth usage percentage")
    
    # Error Metrics
    error_rate_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Error rate percentage")
    total_errors: int = Field(default=0, ge=0, description="Total errors")
    critical_errors: int = Field(default=0, ge=0, description="Critical errors")
    warning_count: int = Field(default=0, ge=0, description="Warning count")
    
    # Business Impact
    business_impact_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Business impact score")
    user_affected_count: int = Field(default=0, ge=0, description="Number of users affected")
    revenue_impact_estimate: Decimal = Field(default=Decimal('0.00'), ge=0, description="Revenue impact estimate")
    sla_compliance_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="SLA compliance percentage")
    
    # Capacity Planning
    capacity_utilization_percentage: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Capacity utilization percentage")
    projected_capacity_exhaustion_days: Optional[int] = Field(None, ge=0, description="Projected capacity exhaustion in days")
    scaling_recommendations: List[str] = Field(default_factory=list, description="Scaling recommendations")
    cost_optimization_opportunities: List[str] = Field(default_factory=list, description="Cost optimization opportunities")
    
    # Security Metrics
    security_incidents: int = Field(default=0, ge=0, description="Security incidents count")
    failed_authentication_attempts: int = Field(default=0, ge=0, description="Failed authentication attempts")
    suspicious_activity_count: int = Field(default=0, ge=0, description="Suspicious activity count")
    security_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Security score")
    
    # Dependencies
    dependency_health_scores: Dict[str, Decimal] = Field(default_factory=dict, description="Dependency health scores")
    dependency_failure_count: int = Field(default=0, ge=0, description="Dependency failure count")
    critical_dependency_status: str = Field(default="healthy", max_length=50, description="Critical dependency status")
    
    # AI Intelligence
    ai_anomaly_detection: Dict[str, Any] = Field(default_factory=dict, description="AI anomaly detection results")
    ai_performance_predictions: Dict[str, Any] = Field(default_factory=dict, description="AI performance predictions")
    ai_optimization_recommendations: List[str] = Field(default_factory=list, description="AI optimization recommendations")
    ai_risk_assessment: Dict[str, Any] = Field(default_factory=dict, description="AI risk assessment")
    
    @field_validator('monitoring_period_end')
    @classmethod
    def validate_monitoring_period(cls, v, info):
        if 'monitoring_period_start' in info.data and v <= info.data['monitoring_period_start']:
            raise ValueError('monitoring_period_end must be after monitoring_period_start')
        return v


class AIDiscovery(BaseEntity):
    """AI discovery entity with dropshipping automation and market intelligence"""
    
    # Basic Information
    discovery_session_id: str = Field(..., max_length=200, description="Discovery session ID")
    discovery_type: str = Field(..., max_length=100, description="Type of discovery")
    target_market: str = Field(..., max_length=200, description="Target market")
    discovery_scope: str = Field(..., max_length=100, description="Discovery scope")
    
    # Discovery Parameters
    search_criteria: Dict[str, Any] = Field(default_factory=dict, description="Search criteria")
    filters_applied: List[str] = Field(default_factory=list, description="Filters applied")
    geographic_focus: List[str] = Field(default_factory=list, description="Geographic focus")
    product_categories: List[str] = Field(default_factory=list, description="Product categories")
    
    # Discovery Results
    total_products_discovered: int = Field(default=0, ge=0, description="Total products discovered")
    high_potential_products: int = Field(default=0, ge=0, description="High potential products")
    market_opportunities: int = Field(default=0, ge=0, description="Market opportunities identified")
    competitive_insights: int = Field(default=0, ge=0, description="Competitive insights generated")
    
    # AI Analysis
    ai_confidence_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="AI confidence score")
    market_viability_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Market viability score")
    competition_level: CompetitionLevel = Field(default=CompetitionLevel.UNKNOWN, description="Competition level")
    trend_alignment_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Trend alignment score")
    
    # Market Intelligence
    market_size_estimate: Decimal = Field(default=Decimal('0.00'), ge=0, description="Market size estimate")
    growth_rate_percentage: Decimal = Field(default=Decimal('0.00'), ge=-100, le=1000, description="Market growth rate")
    seasonality_pattern: Dict[str, Any] = Field(default_factory=dict, description="Seasonality pattern")
    demand_forecast: Dict[str, Any] = Field(default_factory=dict, description="Demand forecast")
    
    # Product Intelligence
    average_product_price: Decimal = Field(default=Decimal('0.00'), ge=0, description="Average product price")
    price_range: Dict[str, Decimal] = Field(default_factory=dict, description="Price range analysis")
    quality_indicators: Dict[str, Any] = Field(default_factory=dict, description="Quality indicators")
    supplier_availability: Dict[str, Any] = Field(default_factory=dict, description="Supplier availability")
    
    # Competitive Analysis
    competitor_count: int = Field(default=0, ge=0, description="Competitor count")
    market_saturation_level: str = Field(default="low", max_length=50, description="Market saturation level")
    entry_barrier_assessment: str = Field(default="low", max_length=50, description="Entry barrier assessment")
    competitive_advantage_opportunities: List[str] = Field(default_factory=list, description="Competitive advantage opportunities")
    
    # Automation Intelligence
    automation_potential_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Automation potential score")
    dropshipping_feasibility: str = Field(default="unknown", max_length=50, description="Dropshipping feasibility")
    supplier_reliability_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Supplier reliability score")
    fulfillment_complexity: str = Field(default="low", max_length=50, description="Fulfillment complexity")
    
    # Risk Assessment
    market_risk_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Market risk score")
    regulatory_risk_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Regulatory risk score")
    supply_chain_risk_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Supply chain risk score")
    overall_risk_assessment: str = Field(default="low", max_length=50, description="Overall risk assessment")
    
    # Recommendations
    recommended_actions: List[str] = Field(default_factory=list, description="Recommended actions")
    optimization_opportunities: List[str] = Field(default_factory=list, description="Optimization opportunities")
    next_steps: List[str] = Field(default_factory=list, description="Next steps")
    priority_level: str = Field(default="medium", max_length=50, description="Priority level")
    
    # AI Insights
    ai_market_insights: Dict[str, Any] = Field(default_factory=dict, description="AI market insights")
    ai_product_recommendations: List[Dict[str, Any]] = Field(default_factory=list, description="AI product recommendations")
    ai_strategic_guidance: Dict[str, Any] = Field(default_factory=dict, description="AI strategic guidance")
    ai_automation_suggestions: List[str] = Field(default_factory=list, description="AI automation suggestions")
    
    @field_validator('discovery_type')
    @classmethod
    def validate_discovery_type(cls, v):
        valid_types = ['product_research', 'market_analysis', 'competitor_analysis', 'trend_analysis', 'opportunity_scan']
        if v not in valid_types:
            raise ValueError(f'Invalid discovery type: {v}')
        return v
    
    @field_validator('discovery_scope')
    @classmethod
    def validate_discovery_scope(cls, v):
        valid_scopes = ['global', 'regional', 'national', 'local', 'niche']
        if v not in valid_scopes:
            raise ValueError(f'Invalid discovery scope: {v}')
        return v
