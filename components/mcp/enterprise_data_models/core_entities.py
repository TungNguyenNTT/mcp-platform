"""
Core Entity Models for Enterprise Data Models

Business entities that form the foundation of the data architecture.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from decimal import Decimal
import uuid

from .base import BaseEntity, ValidationMixin
from .enums import PlatformType, ProductStatus, BusinessType, CompetitionLevel, AccountStatus
from .common import VectorEmbedding, ImageData, VideoData, Dimensions, Address, PriceRange, PerformanceMetrics


class Product(BaseEntity):
    """Product entity with comprehensive AI enhancements and business intelligence"""
    
    # Basic Product Information
    name: str = Field(..., max_length=500, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    brand: Optional[str] = Field(None, max_length=100, description="Brand name")
    manufacturer: Optional[str] = Field(None, max_length=200, description="Manufacturer")
    model_number: Optional[str] = Field(None, max_length=100, description="Model number")
    
    # Classification and Categorization
    primary_category_id: Optional[uuid.UUID] = Field(None, description="Primary category ID")
    category_hierarchy: List[str] = Field(default_factory=list, description="Category hierarchy")
    product_type: Optional[str] = Field(None, max_length=100, description="Product type")
    product_classification: Optional[str] = Field(None, max_length=100, description="Product classification")
    
    # Pricing and Financial Information
    price: Optional[Decimal] = Field(None, ge=0, description="Current price")
    original_price: Optional[Decimal] = Field(None, ge=0, description="Original price")
    currency: str = Field(default="USD", max_length=10, description="Currency code")
    cost_basis: Optional[Decimal] = Field(None, ge=0, description="Cost basis")
    margin_percentage: Optional[Decimal] = Field(None, ge=0, le=100, description="Margin percentage")
    
    # Physical Characteristics
    dimensions: Optional[Dict[str, Any]] = Field(None, description="Product dimensions")
    weight_grams: Optional[int] = Field(None, ge=0, description="Weight in grams")
    images: List[Dict[str, Any]] = Field(default_factory=list, description="Product images")
    videos: List[Dict[str, Any]] = Field(default_factory=list, description="Product videos")
    color_variants: List[Dict[str, Any]] = Field(default_factory=list, description="Color variants")
    size_variants: List[Dict[str, Any]] = Field(default_factory=list, description="Size variants")
    material_composition: Dict[str, Any] = Field(default_factory=dict, description="Material composition")
    
    # Availability and Inventory
    availability_status: ProductStatus = Field(default=ProductStatus.ACTIVE, description="Availability status")
    stock_level_indicator: Optional[str] = Field(None, max_length=50, description="Stock level indicator")
    minimum_order_quantity: int = Field(default=1, ge=1, description="Minimum order quantity")
    maximum_order_quantity: Optional[int] = Field(None, ge=1, description="Maximum order quantity")
    lead_time_days: Optional[int] = Field(None, ge=0, description="Lead time in days")
    
    # Quality and Compliance
    quality_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=5, description="Quality score")
    rating: Decimal = Field(default=Decimal('0.00'), ge=0, le=5, description="Customer rating")
    review_count: int = Field(default=0, ge=0, description="Number of reviews")
    compliance_certifications: List[str] = Field(default_factory=list, description="Compliance certifications")
    safety_ratings: Dict[str, Any] = Field(default_factory=dict, description="Safety ratings")
    regulatory_compliance: Dict[str, Any] = Field(default_factory=dict, description="Regulatory compliance")
    
    # Performance and Market Metrics
    popularity_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Popularity score")
    demand_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Demand score")
    competition_level: CompetitionLevel = Field(default=CompetitionLevel.UNKNOWN, description="Competition level")
    market_saturation_level: Optional[str] = Field(None, max_length=50, description="Market saturation level")
    
    # SEO and Marketing
    seo_keywords: List[str] = Field(default_factory=list, description="SEO keywords")
    search_tags: List[str] = Field(default_factory=list, description="Search tags")
    marketing_attributes: Dict[str, Any] = Field(default_factory=dict, description="Marketing attributes")
    seasonal_indicators: Dict[str, Any] = Field(default_factory=dict, description="Seasonal indicators")
    
    # Source and Correlation
    source_platform: PlatformType = Field(..., description="Source platform")
    source_count: int = Field(default=0, ge=0, description="Source count")
    primary_source_id: Optional[uuid.UUID] = Field(None, description="Primary source ID")
    correlation_cluster_id: Optional[uuid.UUID] = Field(None, description="Correlation cluster ID")
    duplicate_group_id: Optional[uuid.UUID] = Field(None, description="Duplicate group ID")
    
    # Variants and Relationships
    parent_product_id: Optional[uuid.UUID] = Field(None, description="Parent product ID")
    variant_type: Optional[str] = Field(None, max_length=50, description="Variant type")
    variant_attributes: Dict[str, Any] = Field(default_factory=dict, description="Variant attributes")
    related_products: List[uuid.UUID] = Field(default_factory=list, description="Related product IDs")
    
    # External Integration Fields
    external_product_id: Optional[str] = Field(None, max_length=255, description="External product identifier")
    seller_id: Optional[str] = Field(None, max_length=255, description="Seller ID")
    seller_name: Optional[str] = Field(None, max_length=255, description="Seller name")
    source_url: Optional[str] = Field(None, description="Source URL")
    profit_estimate: Decimal = Field(default=Decimal('0.00'), ge=0, description="Profit estimate")
    thumbnail_url: Optional[str] = Field(None, max_length=500, description="Thumbnail URL")
    display_order: int = Field(default=0, ge=0, description="Display order")
    potential_score: int = Field(default=0, ge=0, description="Potential score")
    likes_count: int = Field(default=0, ge=0, description="Likes count")
    views_count: int = Field(default=0, ge=0, description="Views count")
    price_range: Optional[Dict[str, Any]] = Field(None, description="Price range")
    margin_level: Optional[str] = Field(None, max_length=50, description="Margin level")
    top_countries: List[str] = Field(default_factory=list, description="Top countries")
    saturation_data: Dict[str, Any] = Field(default_factory=dict, description="Saturation data")
    ads_data: Dict[str, Any] = Field(default_factory=dict, description="Ads data")
    shipping_type: Optional[str] = Field(None, max_length=50, description="Shipping type")
    origin_country: Optional[str] = Field(None, max_length=10, description="Origin country")
    published_at: Optional[datetime] = Field(None, description="Published timestamp")
    publish_schedule: Optional[datetime] = Field(None, description="Publish schedule")
    
    # AI Intelligence
    embeddings: Optional[VectorEmbedding] = Field(None, description="Vector embeddings")
    similarity_score: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Similarity score")
    trend_score: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Trend score")
    market_opportunity: Optional[str] = Field(None, description="Market opportunity analysis")
    
    # Enhanced Intelligence
    cross_platform_availability: Dict[str, bool] = Field(default_factory=dict, description="Cross-platform availability")
    platform_specific_pricing: Dict[str, Decimal] = Field(default_factory=dict, description="Platform-specific pricing")
    platform_performance_metrics: Dict[str, Any] = Field(default_factory=dict, description="Platform performance metrics")
    
    # Supply Chain Intelligence
    supplier_network: List[Dict[str, Any]] = Field(default_factory=list, description="Supplier network")
    supply_chain_reliability_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Supply chain reliability")
    lead_time_variability: Decimal = Field(default=Decimal('0.00'), ge=0, description="Lead time variability")
    supplier_risk_assessment: Dict[str, Any] = Field(default_factory=dict, description="Supplier risk assessment")
    
    # Market Positioning
    market_share_percentage: Decimal = Field(default=Decimal('0.0000'), ge=0, le=100, description="Market share percentage")
    competitive_ranking: Optional[int] = Field(None, ge=1, description="Competitive ranking")
    market_penetration_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Market penetration score")
    brand_recognition_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Brand recognition score")
    
    # Customer Intelligence
    customer_sentiment_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Customer sentiment score")
    customer_satisfaction_trend: Dict[str, Any] = Field(default_factory=dict, description="Customer satisfaction trend")
    repeat_purchase_probability: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Repeat purchase probability")
    customer_lifetime_value_estimate: Decimal = Field(default=Decimal('0.00'), ge=0, description="Customer lifetime value estimate")
    
    # AI-Driven Insights
    ai_market_opportunity_analysis: Dict[str, Any] = Field(default_factory=dict, description="AI market opportunity analysis")
    ai_competitive_advantage_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="AI competitive advantage score")
    ai_pricing_optimization_recommendations: List[Dict[str, Any]] = Field(default_factory=list, description="AI pricing optimization recommendations")
    ai_content_optimization_suggestions: List[Dict[str, Any]] = Field(default_factory=list, description="AI content optimization suggestions")
    ai_seo_optimization_recommendations: List[Dict[str, Any]] = Field(default_factory=list, description="AI SEO optimization recommendations")
    
    # Temporal Intelligence
    seasonal_demand_pattern: Dict[str, Any] = Field(default_factory=dict, description="Seasonal demand pattern")
    trend_velocity_score: Decimal = Field(default=Decimal('0.00'), ge=0, description="Trend velocity score")
    trend_acceleration_score: Decimal = Field(default=Decimal('0.00'), ge=0, description="Trend acceleration score")
    market_maturity_stage: str = Field(default="emerging", max_length=50, description="Market maturity stage")
    
    # Quality and Compliance
    quality_certifications: List[str] = Field(default_factory=list, description="Quality certifications")
    regulatory_compliance_status: Dict[str, Any] = Field(default_factory=dict, description="Regulatory compliance status")
    safety_incident_history: List[Dict[str, Any]] = Field(default_factory=list, description="Safety incident history")
    environmental_impact_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Environmental impact score")
    
    # Financial Intelligence
    profit_margin_forecast: Dict[str, Any] = Field(default_factory=dict, description="Profit margin forecast")
    revenue_potential_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Revenue potential score")
    investment_attractiveness: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Investment attractiveness")
    break_even_analysis: Dict[str, Any] = Field(default_factory=dict, description="Break-even analysis")
    
    # Operational Intelligence
    inventory_optimization_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Inventory optimization score")
    fulfillment_efficiency_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Fulfillment efficiency score")
    return_rate_prediction: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Return rate prediction")
    customer_service_impact_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Customer service impact score")
    
    @field_validator('embeddings')
    @classmethod
    def validate_embeddings(cls, v):
        if v is not None and len(v) != 1536:
            raise ValueError('Embeddings must have exactly 1536 dimensions')
        return v
    
    @field_validator('category_hierarchy')
    @classmethod
    def validate_category_hierarchy(cls, v):
        if len(v) > 10:
            raise ValueError('Category hierarchy cannot exceed 10 levels')
        return v
    
    @field_validator('images')
    @classmethod
    def validate_images(cls, v):
        if len(v) > 50:
            raise ValueError('Cannot have more than 50 images per product')
        for img in v:
            if not isinstance(img, dict) or 'url' not in img:
                raise ValueError('Each image must have a URL')
        return v
    
    @field_validator('videos')
    @classmethod
    def validate_videos(cls, v):
        if len(v) > 20:
            raise ValueError('Cannot have more than 20 videos per product')
        for video in v:
            if not isinstance(video, dict) or 'url' not in video:
                raise ValueError('Each video must have a URL')
        return v


class User(BaseEntity):
    """User entity with comprehensive business intelligence and platform integration"""
    
    # Basic Information
    email: str = Field(..., description="Email address")
    first_name: Optional[str] = Field(None, max_length=200, description="First name")
    last_name: Optional[str] = Field(None, max_length=200, description="Last name")
    
    # Profile Data
    profile_data: Dict[str, Any] = Field(default_factory=dict, description="Profile data")
    preferences: Dict[str, Any] = Field(default_factory=dict, description="User preferences")
    quota_limits: Dict[str, Any] = Field(default_factory=dict, description="Quota limits")
    
    # Business Profile
    business_name: Optional[str] = Field(None, max_length=300, description="Business name")
    business_legal_name: Optional[str] = Field(None, max_length=300, description="Legal business name")
    business_type: BusinessType = Field(default=BusinessType.INDIVIDUAL, description="Business type")
    business_registration_number: Optional[str] = Field(None, max_length=100, description="Business registration number")
    tax_identification_number: Optional[str] = Field(None, max_length=100, description="Tax ID number")
    
    # Contact Information
    contact_email: Optional[str] = Field(None, max_length=200, description="Contact email")
    contact_phone: Optional[str] = Field(None, max_length=50, description="Contact phone")
    business_address: Optional[Dict[str, Any]] = Field(None, description="Business address")
    business_website: Optional[str] = Field(None, max_length=500, description="Business website")
    
    # Classification
    business_category: Optional[str] = Field(None, max_length=100, description="Business category")
    business_subcategory: Optional[str] = Field(None, max_length=100, description="Business subcategory")
    target_market_segments: List[str] = Field(default_factory=list, description="Target market segments")
    business_model_type: str = Field(default="dropshipping", max_length=100, description="Business model type")
    business_size_classification: str = Field(default="small", max_length=50, description="Business size classification")
    
    # Platform Engagement
    platform_join_date: Optional[date] = Field(None, description="Platform join date")
    account_status: AccountStatus = Field(default=AccountStatus.ACTIVE, description="Account status")
    last_login_date: Optional[datetime] = Field(None, description="Last login date")
    total_login_sessions: int = Field(default=0, ge=0, description="Total login sessions")
    average_session_duration_minutes: int = Field(default=0, ge=0, description="Average session duration")
    
    # Performance Metrics
    total_revenue_generated: Decimal = Field(default=Decimal('0.00'), ge=0, description="Total revenue generated")
    monthly_recurring_revenue: Decimal = Field(default=Decimal('0.00'), ge=0, description="Monthly recurring revenue")
    average_order_value: Decimal = Field(default=Decimal('0.00'), ge=0, description="Average order value")
    total_orders_processed: int = Field(default=0, ge=0, description="Total orders processed")
    order_fulfillment_rate: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Order fulfillment rate")
    
    # Customer Success
    customer_satisfaction_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=5, description="Customer satisfaction score")
    net_promoter_score: int = Field(default=0, ge=-100, le=100, description="Net promoter score")
    customer_retention_rate: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Customer retention rate")
    customer_lifetime_value: Decimal = Field(default=Decimal('0.00'), ge=0, description="Customer lifetime value")
    churn_risk_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Churn risk score")
    
    # Platform Usage
    features_utilized: List[str] = Field(default_factory=list, description="Features utilized")
    feature_adoption_rate: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Feature adoption rate")
    platform_engagement_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Platform engagement score")
    automation_utilization_level: str = Field(default="basic", max_length=50, description="Automation utilization level")
    api_usage_volume: int = Field(default=0, ge=0, description="API usage volume")
    
    # Financial Intelligence
    subscription_tier: str = Field(default="basic", max_length=100, description="Subscription tier")
    monthly_subscription_value: Decimal = Field(default=Decimal('0.00'), ge=0, description="Monthly subscription value")
    total_platform_fees_paid: Decimal = Field(default=Decimal('0.00'), ge=0, description="Total platform fees paid")
    payment_history_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Payment history score")
    credit_rating: str = Field(default="unknown", max_length=50, description="Credit rating")
    
    # Growth Metrics
    revenue_growth_rate: Decimal = Field(default=Decimal('0.00'), ge=-100, le=1000, description="Revenue growth rate")
    order_volume_growth_rate: Decimal = Field(default=Decimal('0.00'), ge=-100, le=1000, description="Order volume growth rate")
    customer_acquisition_rate: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Customer acquisition rate")
    market_expansion_progress: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Market expansion progress")
    business_maturity_stage: str = Field(default="startup", max_length=50, description="Business maturity stage")
    
    # Strategic Intelligence
    competitive_positioning: str = Field(default="follower", max_length=100, description="Competitive positioning")
    market_opportunity_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=100, description="Market opportunity score")
    strategic_value_assessment: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Strategic value assessment")
    partnership_potential_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Partnership potential score")
    expansion_readiness_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Expansion readiness score")
    
    # Risk Assessment
    business_risk_level: str = Field(default="medium", max_length=50, description="Business risk level")
    financial_stability_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Financial stability score")
    operational_risk_factors: List[str] = Field(default_factory=list, description="Operational risk factors")
    compliance_status: str = Field(default="compliant", max_length=50, description="Compliance status")
    fraud_risk_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Fraud risk score")
    
    # Support Management
    assigned_success_manager_id: Optional[uuid.UUID] = Field(None, description="Assigned success manager ID")
    support_tier_level: str = Field(default="standard", max_length=50, description="Support tier level")
    total_support_tickets: int = Field(default=0, ge=0, description="Total support tickets")
    average_resolution_time_hours: int = Field(default=0, ge=0, description="Average resolution time")
    support_satisfaction_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=5, description="Support satisfaction score")
    
    # Marketing
    marketing_segment: str = Field(default="general", max_length=100, description="Marketing segment")
    communication_preferences: Dict[str, Any] = Field(default_factory=dict, description="Communication preferences")
    marketing_consent_status: bool = Field(default=False, description="Marketing consent status")
    last_marketing_interaction: Optional[datetime] = Field(None, description="Last marketing interaction")
    marketing_response_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Marketing response rate")
    
    # Integration Profile
    integrated_platforms: List[str] = Field(default_factory=list, description="Integrated platforms")
    technical_integration_level: str = Field(default="basic", max_length=50, description="Technical integration level")
    api_integration_status: str = Field(default="none", max_length=50, description="API integration status")
    webhook_configuration: Dict[str, Any] = Field(default_factory=dict, description="Webhook configuration")
    data_sync_frequency: str = Field(default="daily", max_length=100, description="Data sync frequency")
    
    # Geographic Intelligence
    primary_market_regions: List[str] = Field(default_factory=list, description="Primary market regions")
    international_expansion_status: str = Field(default="domestic_only", max_length=50, description="International expansion status")
    currency_preferences: List[str] = Field(default_factory=lambda: ["USD"], description="Currency preferences")
    timezone: str = Field(default="UTC", max_length=50, description="Timezone")
    localization_requirements: List[str] = Field(default_factory=list, description="Localization requirements")
    
    # Behavioral Analytics
    user_behavior_patterns: Dict[str, Any] = Field(default_factory=dict, description="User behavior patterns")
    feature_usage_patterns: Dict[str, Any] = Field(default_factory=dict, description="Feature usage patterns")
    seasonal_activity_patterns: Dict[str, Any] = Field(default_factory=dict, description="Seasonal activity patterns")
    peak_usage_times: List[str] = Field(default_factory=list, description="Peak usage times")
    engagement_trend_analysis: Dict[str, Any] = Field(default_factory=dict, description="Engagement trend analysis")
    
    # Predictive Intelligence
    success_probability_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Success probability score")
    growth_potential_assessment: str = Field(default="medium", max_length=50, description="Growth potential assessment")
    churn_prediction_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Churn prediction score")
    upsell_opportunity_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Upsell opportunity score")
    cross_sell_potential: List[str] = Field(default_factory=list, description="Cross-sell potential")
    
    # Additional Fields
    external_user_id: Optional[str] = Field(None, max_length=255, description="External user identifier")
    user_metadata: Dict[str, Any] = Field(default_factory=dict, description="User metadata")
    custom_user_attributes: Dict[str, Any] = Field(default_factory=dict, description="Custom user attributes")
    analytical_extensions: Dict[str, Any] = Field(default_factory=dict, description="Analytical extensions")
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        return ValidationMixin.validate_email(v)
    
    @field_validator('currency_preferences')
    @classmethod
    def validate_currency_preferences(cls, v):
        valid_currencies = ['USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD', 'CHF', 'CNY', 'INR', 'BRL']
        for currency in v:
            if currency not in valid_currencies:
                raise ValueError(f'Invalid currency: {currency}')
        return v


class Store(BaseEntity):
    """Store entity with platform integration and business intelligence"""
    
    # Basic Store Information
    name: str = Field(..., max_length=255, description="Store name")
    domain: Optional[str] = Field(None, max_length=255, description="Store domain")
    platform: PlatformType = Field(..., description="Platform type")
    description: Optional[str] = Field(None, description="Store description")
    logo_url: Optional[str] = Field(None, max_length=500, description="Logo URL")
    
    # Store Configuration
    sequence_number: int = Field(default=0, ge=0, description="Sequence number")
    original_url: Optional[str] = Field(None, max_length=500, description="Original URL")
    theme_name: Optional[str] = Field(None, max_length=100, description="Theme name")
    facebook_id: Optional[str] = Field(None, max_length=255, description="Facebook ID")
    screenshot_url: Optional[str] = Field(None, max_length=500, description="Screenshot URL")
    country_rank: Optional[int] = Field(None, ge=1, description="Country rank")
    category_rank: Optional[int] = Field(None, ge=1, description="Category rank")
    is_library: bool = Field(default=False, description="Is library store")
    has_inventory_info: bool = Field(default=False, description="Has inventory info")
    
    # Location & Localization
    country: Optional[str] = Field(None, max_length=10, description="Country code")
    currency: str = Field(default="USD", max_length=10, description="Currency code")
    language: str = Field(default="en", max_length=10, description="Language code")
    
    # Store Metrics
    total_products: int = Field(default=0, ge=0, description="Total products")
    monthly_traffic: int = Field(default=0, ge=0, description="Monthly traffic")
    bounce_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Bounce rate")
    conversion_rate: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Conversion rate")
    
    # Store Configuration
    categories: List[str] = Field(default_factory=list, description="Store categories")
    social_links: Dict[str, str] = Field(default_factory=dict, description="Social media links")
    apps_used: List[str] = Field(default_factory=list, description="Apps used")
    theme_info: Dict[str, Any] = Field(default_factory=dict, description="Theme information")
    contact_info: Dict[str, Any] = Field(default_factory=dict, description="Contact information")
    
    # AI Intelligence
    embeddings: Optional[VectorEmbedding] = Field(None, description="Vector embeddings")
    competition_level: CompetitionLevel = Field(default=CompetitionLevel.UNKNOWN, description="Competition level")
    market_position: str = Field(default="unknown", max_length=50, description="Market position")
    growth_potential: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Growth potential")
    
    # Enhanced Store Intelligence
    store_performance_metrics: Dict[str, Any] = Field(default_factory=dict, description="Store performance metrics")
    customer_analytics: Dict[str, Any] = Field(default_factory=dict, description="Customer analytics")
    product_analytics: Dict[str, Any] = Field(default_factory=dict, description="Product analytics")
    marketing_analytics: Dict[str, Any] = Field(default_factory=dict, description="Marketing analytics")
    
    # Business Intelligence
    revenue_analytics: Dict[str, Any] = Field(default_factory=dict, description="Revenue analytics")
    profit_analytics: Dict[str, Any] = Field(default_factory=dict, description="Profit analytics")
    cost_analytics: Dict[str, Any] = Field(default_factory=dict, description="Cost analytics")
    roi_analytics: Dict[str, Any] = Field(default_factory=dict, description="ROI analytics")
    
    # Market Intelligence
    market_share_analysis: Dict[str, Any] = Field(default_factory=dict, description="Market share analysis")
    competitive_analysis: Dict[str, Any] = Field(default_factory=dict, description="Competitive analysis")
    trend_analysis: Dict[str, Any] = Field(default_factory=dict, description="Trend analysis")
    opportunity_analysis: Dict[str, Any] = Field(default_factory=dict, description="Opportunity analysis")
    
    # Operational Intelligence
    operational_metrics: Dict[str, Any] = Field(default_factory=dict, description="Operational metrics")
    efficiency_metrics: Dict[str, Any] = Field(default_factory=dict, description="Efficiency metrics")
    quality_metrics: Dict[str, Any] = Field(default_factory=dict, description="Quality metrics")
    performance_metrics: Dict[str, Any] = Field(default_factory=dict, description="Performance metrics")
    
    # Additional Fields
    videos: List[Dict[str, Any]] = Field(default_factory=list, description="Store videos")
    
    @field_validator('embeddings')
    @classmethod
    def validate_embeddings(cls, v):
        if v is not None and len(v) != 1536:
            raise ValueError('Embeddings must have exactly 1536 dimensions')
        return v
    
    @field_validator('domain')
    @classmethod
    def validate_domain(cls, v):
        if v is not None:
            import re
            domain_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
            if not re.match(domain_pattern, v):
                raise ValueError('Invalid domain format')
        return v


# Additional core entities would be implemented here...
# For brevity, I'll implement a few more key ones

class Collection(BaseEntity):
    """Collection entity with AI enhancements and product intelligence"""
    
    # Basic Collection Information
    user_id: uuid.UUID = Field(..., description="User ID")
    name: str = Field(..., max_length=255, description="Collection name")
    type: str = Field(..., max_length=50, description="Collection type")
    description: Optional[str] = Field(None, description="Collection description")
    is_public: bool = Field(default=False, description="Is public collection")
    
    # Collection Configuration
    tags: List[str] = Field(default_factory=list, description="Collection tags")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Collection metadata")
    
    # AI Intelligence
    auto_categorization: Dict[str, Any] = Field(default_factory=dict, description="Auto categorization")
    similarity_analysis: Dict[str, Any] = Field(default_factory=dict, description="Similarity analysis")
    trend_analysis: Dict[str, Any] = Field(default_factory=dict, description="Trend analysis")
    
    # Collection Analytics
    item_count: int = Field(default=0, ge=0, description="Item count")
    view_count: int = Field(default=0, ge=0, description="View count")
    share_count: int = Field(default=0, ge=0, description="Share count")
    engagement_score: Decimal = Field(default=Decimal('0.00'), ge=0, le=1, description="Engagement score")
    
    # Enhanced Collection Intelligence
    collection_performance_metrics: Dict[str, Any] = Field(default_factory=dict, description="Collection performance metrics")
    user_engagement_analytics: Dict[str, Any] = Field(default_factory=dict, description="User engagement analytics")
    content_analytics: Dict[str, Any] = Field(default_factory=dict, description="Content analytics")
    discovery_analytics: Dict[str, Any] = Field(default_factory=dict, description="Discovery analytics")
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v):
        valid_types = ['IDEA', 'PRODUCT', 'STORE', 'TREND', 'CATEGORY', 'BRAND']
        if v not in valid_types:
            raise ValueError(f'Invalid collection type: {v}')
        return v


class CollectionItem(BaseEntity):
    """Collection item entity with platform integration"""
    
    # Basic Information
    collection_id: uuid.UUID = Field(..., description="Collection ID")
    item_id: str = Field(..., max_length=255, description="Item ID")
    item_type: str = Field(..., max_length=50, description="Item type")
    source_platform: PlatformType = Field(..., description="Source platform")
    
    # Item Details
    name: Optional[str] = Field(None, max_length=500, description="Item name")
    image_url: Optional[str] = Field(None, max_length=500, description="Image URL")
    price_min: Optional[Decimal] = Field(None, ge=0, description="Minimum price")
    price_max: Optional[Decimal] = Field(None, ge=0, description="Maximum price")
    original_price: Optional[Decimal] = Field(None, ge=0, description="Original price")
    url: Optional[str] = Field(None, description="Item URL")
    
    # Temporal Information
    last_updated: Optional[datetime] = Field(None, description="Last updated timestamp")
    
    # AI Intelligence
    similarity_score: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Similarity score")
    relevance_score: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Relevance score")
    trend_score: Decimal = Field(default=Decimal('0.0000'), ge=0, le=1, description="Trend score")
    
    # Enhanced Item Intelligence
    item_performance_metrics: Dict[str, Any] = Field(default_factory=dict, description="Item performance metrics")
    user_interaction_analytics: Dict[str, Any] = Field(default_factory=dict, description="User interaction analytics")
    market_analytics: Dict[str, Any] = Field(default_factory=dict, description="Market analytics")
    competitive_analytics: Dict[str, Any] = Field(default_factory=dict, description="Competitive analytics")
    
    # Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Item metadata")
    
    @field_validator('item_type')
    @classmethod
    def validate_item_type(cls, v):
        valid_types = ['PRODUCT', 'STORE', 'TREND', 'INSIGHT', 'CATEGORY', 'BRAND']
        if v not in valid_types:
            raise ValueError(f'Invalid item type: {v}')
        return v
    
    @field_validator('price_max')
    @classmethod
    def validate_price_max(cls, v, info):
        if v is not None and 'price_min' in info.data and info.data['price_min'] is not None:
            if v < info.data['price_min']:
                raise ValueError('price_max must be greater than or equal to price_min')
        return v


class TrackingProduct(BaseEntity):
    """Tracking product entity for product monitoring and analytics"""
    
    # Basic Information
    product_id: uuid.UUID = Field(..., description="Product ID")
    external_product_id: str = Field(..., max_length=255, description="External product ID")
    source_platform: PlatformType = Field(..., description="Source platform")
    status: str = Field(default="active", max_length=20, description="Tracking status")
    
    # Tracking Data
    tracking_data: Dict[str, Any] = Field(default_factory=dict, description="Tracking data")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        valid_statuses = ['active', 'inactive', 'paused', 'completed', 'failed']
        if v not in valid_statuses:
            raise ValueError(f'Invalid tracking status: {v}')
        return v


class MarketAnalysis(BaseEntity):
    """Market analysis entity for market intelligence and insights"""
    
    # Basic Information
    name: str = Field(..., max_length=255, description="Analysis name")
    category: Optional[str] = Field(None, max_length=100, description="Analysis category")
    analysis_type: Optional[str] = Field(None, max_length=50, description="Analysis type")
    
    # Analysis Data
    results: Dict[str, Any] = Field(default_factory=dict, description="Analysis results")
    status: str = Field(default="pending", max_length=50, description="Analysis status")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        valid_statuses = ['pending', 'in_progress', 'completed', 'failed', 'cancelled']
        if v not in valid_statuses:
            raise ValueError(f'Invalid analysis status: {v}')
        return v


class ProductVariant(BaseEntity):
    """Product variant entity for product variations and options"""
    
    # Basic Information
    product_id: uuid.UUID = Field(..., description="Product ID")
    variant_name: str = Field(..., max_length=255, description="Variant name")
    variant_type: Optional[str] = Field(None, max_length=50, description="Variant type")
    variant_attributes: Dict[str, Any] = Field(default_factory=dict, description="Variant attributes")
    
    # Pricing
    price: Optional[Decimal] = Field(None, ge=0, description="Variant price")
    original_price: Optional[Decimal] = Field(None, ge=0, description="Original price")
    currency: str = Field(default="USD", max_length=10, description="Currency code")
    
    # Availability
    stock_quantity: int = Field(default=0, ge=0, description="Stock quantity")
    availability_status: str = Field(default="unknown", max_length=50, description="Availability status")
    
    @field_validator('availability_status')
    @classmethod
    def validate_availability_status(cls, v):
        valid_statuses = ['available', 'out_of_stock', 'discontinued', 'unknown', 'limited']
        if v not in valid_statuses:
            raise ValueError(f'Invalid availability status: {v}')
        return v
