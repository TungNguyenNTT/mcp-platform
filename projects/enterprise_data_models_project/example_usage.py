#!/usr/bin/env python3
"""
Enterprise Data Models MCP Server - Example Usage

This script demonstrates how to use the Enterprise Data Models MCP Server
to work with various data models and perform common operations.
"""

import asyncio
import json
from datetime import datetime
from decimal import Decimal
import uuid

from enterprise_data_models_mcp import (
    Product, User, Store, MarketTrend, CustomerBehavior,
    ValidationUtils, SerializationUtils, ModelFactory, ModelBuilder,
    PlatformType, ProductStatus, BusinessType, CompetitionLevel
)


async def main():
    """Main example function"""
    print("🚀 Enterprise Data Models MCP Server - Example Usage")
    print("=" * 60)
    
    # Example 1: Create a Product
    print("\n1. Creating a Product")
    print("-" * 30)
    
    product_data = {
        "name": "Wireless Bluetooth Headphones",
        "description": "High-quality wireless headphones with noise cancellation",
        "brand": "TechSound",
        "price": Decimal("129.99"),
        "currency": "USD",
        "source_platform": PlatformType.ALIEXPRESS,
        "category_hierarchy": ["Electronics", "Audio", "Headphones"],
        "availability_status": ProductStatus.ACTIVE,
        "competition_level": CompetitionLevel.MEDIUM,
        "quality_score": Decimal("4.5"),
        "rating": Decimal("4.3"),
        "review_count": 1250,
        "popularity_score": Decimal("85.5"),
        "demand_score": Decimal("78.2"),
        "ai_insights": {
            "trend_analysis": "Growing market demand",
            "pricing_optimization": "Competitive pricing recommended",
            "market_opportunity": "High potential in premium segment"
        }
    }
    
    try:
        product = Product(**product_data)
        print(f"✅ Product created successfully!")
        print(f"   ID: {product.id}")
        print(f"   Name: {product.name}")
        print(f"   Price: ${product.price}")
        print(f"   Platform: {product.source_platform}")
        print(f"   Quality Score: {product.quality_score}")
    except Exception as e:
        print(f"❌ Error creating product: {e}")
    
    # Example 2: Create a User
    print("\n2. Creating a User")
    print("-" * 30)
    
    user_data = {
        "email": "john.doe@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "business_name": "TechStore Solutions",
        "business_type": BusinessType.BUSINESS,
        "business_category": "Electronics Retail",
        "account_status": "active",
        "total_revenue_generated": Decimal("50000.00"),
        "monthly_recurring_revenue": Decimal("5000.00"),
        "customer_satisfaction_score": Decimal("4.7"),
        "platform_engagement_score": Decimal("0.85"),
        "ai_insights": {
            "success_probability": 0.92,
            "growth_potential": "high",
            "recommended_actions": ["Expand product catalog", "Improve customer service"]
        }
    }
    
    try:
        user = User(**user_data)
        print(f"✅ User created successfully!")
        print(f"   ID: {user.id}")
        print(f"   Name: {user.first_name} {user.last_name}")
        print(f"   Business: {user.business_name}")
        print(f"   Revenue: ${user.total_revenue_generated}")
        print(f"   Engagement Score: {user.platform_engagement_score}")
    except Exception as e:
        print(f"❌ Error creating user: {e}")
    
    # Example 3: Create a Store
    print("\n3. Creating a Store")
    print("-" * 30)
    
    store_data = {
        "name": "TechStore Solutions",
        "domain": "techstore-solutions.com",
        "platform": PlatformType.SHOPIFY,
        "description": "Premium electronics and tech accessories store",
        "country": "US",
        "currency": "USD",
        "language": "en",
        "total_products": 1500,
        "monthly_traffic": 50000,
        "bounce_rate": Decimal("0.25"),
        "conversion_rate": Decimal("0.035"),
        "competition_level": CompetitionLevel.MEDIUM,
        "growth_potential": Decimal("0.75"),
        "ai_insights": {
            "performance_analysis": "Above average conversion rates",
            "optimization_opportunities": ["Improve mobile experience", "Add product reviews"]
        }
    }
    
    try:
        store = Store(**store_data)
        print(f"✅ Store created successfully!")
        print(f"   ID: {store.id}")
        print(f"   Name: {store.name}")
        print(f"   Domain: {store.domain}")
        print(f"   Platform: {store.platform}")
        print(f"   Products: {store.total_products}")
        print(f"   Conversion Rate: {store.conversion_rate * 100:.2f}%")
    except Exception as e:
        print(f"❌ Error creating store: {e}")
    
    # Example 4: Create a Market Trend
    print("\n4. Creating a Market Trend")
    print("-" * 30)
    
    trend_data = {
        "trend_identifier": "wireless-audio-2024",
        "name": "Wireless Audio Technology Revolution",
        "description": "Rapid adoption of wireless audio technologies across consumer electronics",
        "category": "Technology",
        "subcategory": "Audio Technology",
        "market_segment": "Consumer Electronics",
        "geographic_scope": ["North America", "Europe", "Asia"],
        "trend_type": "Technology Adoption",
        "trend_direction": "upward",
        "trend_strength": Decimal("0.85"),
        "trend_velocity": Decimal("0.75"),
        "market_impact_score": Decimal("78.5"),
        "trend_confidence_score": Decimal("0.92"),
        "growth_rate_percentage": Decimal("25.5"),
        "ai_insights": {
            "market_analysis": "Strong growth potential in premium segment",
            "competitive_landscape": "High competition but room for innovation",
            "investment_opportunities": ["Advanced noise cancellation", "Battery optimization"]
        }
    }
    
    try:
        trend = MarketTrend(**trend_data)
        print(f"✅ Market Trend created successfully!")
        print(f"   ID: {trend.id}")
        print(f"   Name: {trend.name}")
        print(f"   Category: {trend.category}")
        print(f"   Direction: {trend.trend_direction}")
        print(f"   Strength: {trend.trend_strength}")
        print(f"   Growth Rate: {trend.growth_rate_percentage}%")
    except Exception as e:
        print(f"❌ Error creating market trend: {e}")
    
    # Example 5: Data Validation
    print("\n5. Data Validation Example")
    print("-" * 30)
    
    # Valid data
    valid_product_data = {
        "name": "Valid Product",
        "source_platform": "aliexpress",
        "price": 99.99
    }
    
    try:
        validated_product = ValidationUtils.validate_model_data(Product, valid_product_data)
        print(f"✅ Data validation successful!")
        print(f"   Validated product: {validated_product.name}")
    except Exception as e:
        print(f"❌ Data validation failed: {e}")
    
    # Invalid data
    invalid_product_data = {
        "name": "Invalid Product"
        # Missing required field: source_platform
    }
    
    try:
        ValidationUtils.validate_model_data(Product, invalid_product_data)
        print("❌ This should have failed!")
    except Exception as e:
        print(f"✅ Data validation correctly caught error: {e}")
    
    # Example 6: Serialization
    print("\n6. Serialization Example")
    print("-" * 30)
    
    try:
        # Serialize to JSON
        json_data = SerializationUtils.serialize_to_json(product)
        print(f"✅ Product serialized to JSON ({len(json_data)} characters)")
        
        # Serialize to dictionary
        dict_data = SerializationUtils.serialize_to_dict(product)
        print(f"✅ Product serialized to dictionary ({len(dict_data)} fields)")
        
        # Convert to database format
        db_data = SerializationUtils.convert_to_database_format(product, "postgresql")
        print(f"✅ Product converted to PostgreSQL format")
        print(f"   Price type: {type(db_data['price'])} (should be float)")
        
    except Exception as e:
        print(f"❌ Serialization error: {e}")
    
    # Example 7: Model Factory
    print("\n7. Model Factory Example")
    print("-" * 30)
    
    try:
        # Create model using factory
        factory_product = ModelFactory.create_model(Product, **product_data)
        print(f"✅ Product created using ModelFactory")
        print(f"   ID: {factory_product.id}")
        
        # Create model from dictionary
        dict_product = ModelFactory.create_model_from_dict(Product, product_data)
        print(f"✅ Product created from dictionary using ModelFactory")
        
    except Exception as e:
        print(f"❌ Model factory error: {e}")
    
    # Example 8: Model Builder
    print("\n8. Model Builder Example")
    print("-" * 30)
    
    try:
        # Create product using builder
        builder = ModelBuilder(Product)
        builder.set_field("name", "Builder Product")
        builder.set_field("source_platform", "shopify")
        builder.set_field("price", 199.99)
        builder.set_field("description", "Built with ModelBuilder")
        
        built_product = builder.build()
        print(f"✅ Product created using ModelBuilder")
        print(f"   ID: {built_product.id}")
        print(f"   Name: {built_product.name}")
        print(f"   Price: ${built_product.price}")
        
    except Exception as e:
        print(f"❌ Model builder error: {e}")
    
    # Example 9: Batch Operations
    print("\n9. Batch Operations Example")
    print("-" * 30)
    
    try:
        # Create multiple products
        products_data = [
            {"name": "Product 1", "source_platform": "aliexpress", "price": 99.99},
            {"name": "Product 2", "source_platform": "shopify", "price": 149.99},
            {"name": "Product 3", "source_platform": "amazon", "price": 79.99}
        ]
        
        products = ModelFactory.create_batch_models(Product, products_data)
        print(f"✅ Created {len(products)} products in batch")
        for i, product in enumerate(products, 1):
            print(f"   Product {i}: {product.name} - ${product.price}")
        
    except Exception as e:
        print(f"❌ Batch operations error: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Example usage completed successfully!")
    print("\nTo start the MCP server, run:")
    print("  python -m enterprise_data_models_mcp.main")
    print("\nOr use the CLI:")
    print("  enterprise-data-models-cli start-server")


if __name__ == "__main__":
    asyncio.run(main())
