"""
Tests for Enterprise Data Models

Unit tests for all data models and utilities.
"""

import pytest
from datetime import datetime, date
from decimal import Decimal
import uuid

from enterprise_data_models_mcp.models import (
    Product, User, Store, Collection, CollectionItem, TrackingProduct, MarketAnalysis, ProductVariant,
    MarketTrend, CustomerBehavior, SystemMonitoring, AIDiscovery,
    UniversalEntityRelationship, UniversalAuditTrail, UniversalConfiguration, AIModelManagement, AIFeatureStore,
    ValidationUtils, SerializationUtils, ModelFactory, ModelBuilder,
    PlatformType, ProductStatus, BusinessType, CompetitionLevel, AccountStatus, RelationshipType, AuditAction, ModelType, ModelStatus
)


class TestProductModel:
    """Test Product model"""
    
    def test_product_creation(self):
        """Test basic product creation"""
        product = Product(
            name="Test Product",
            source_platform=PlatformType.ALIEXPRESS,
            price=Decimal("99.99"),
            currency="USD"
        )
        
        assert product.name == "Test Product"
        assert product.source_platform == PlatformType.ALIEXPRESS
        assert product.price == Decimal("99.99")
        assert product.currency == "USD"
        assert product.availability_status == ProductStatus.ACTIVE
        assert product.competition_level == CompetitionLevel.UNKNOWN
    
    def test_product_validation(self):
        """Test product validation"""
        # Valid product
        product = Product(
            name="Valid Product",
            source_platform=PlatformType.SHOPIFY,
            price=Decimal("50.00")
        )
        assert product.name == "Valid Product"
        
        # Invalid product - missing required fields
        with pytest.raises(ValueError):
            Product(name="Invalid Product")  # Missing source_platform
    
    def test_product_embeddings_validation(self):
        """Test embeddings validation"""
        # Valid embeddings (1536 dimensions)
        valid_embeddings = [0.1] * 1536
        product = Product(
            name="Test Product",
            source_platform=PlatformType.ALIEXPRESS,
            embeddings=valid_embeddings
        )
        assert product.embeddings == valid_embeddings
        
        # Invalid embeddings (wrong dimensions)
        with pytest.raises(ValueError):
            Product(
                name="Test Product",
                source_platform=PlatformType.ALIEXPRESS,
                embeddings=[0.1] * 100  # Wrong dimensions
            )


class TestUserModel:
    """Test User model"""
    
    def test_user_creation(self):
        """Test basic user creation"""
        user = User(
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            business_type=BusinessType.INDIVIDUAL
        )
        
        assert user.email == "test@example.com"
        assert user.first_name == "John"
        assert user.last_name == "Doe"
        assert user.business_type == BusinessType.INDIVIDUAL
        assert user.account_status == AccountStatus.ACTIVE
    
    def test_user_email_validation(self):
        """Test email validation"""
        # Valid email
        user = User(email="valid@example.com")
        assert user.email == "valid@example.com"
        
        # Invalid email
        with pytest.raises(ValueError):
            User(email="invalid-email")
    
    def test_user_currency_preferences_validation(self):
        """Test currency preferences validation"""
        # Valid currencies
        user = User(
            email="test@example.com",
            currency_preferences=["USD", "EUR", "GBP"]
        )
        assert user.currency_preferences == ["USD", "EUR", "GBP"]
        
        # Invalid currency
        with pytest.raises(ValueError):
            User(
                email="test@example.com",
                currency_preferences=["INVALID"]
            )


class TestStoreModel:
    """Test Store model"""
    
    def test_store_creation(self):
        """Test basic store creation"""
        store = Store(
            name="Test Store",
            platform=PlatformType.SHOPIFY,
            domain="test-store.com"
        )
        
        assert store.name == "Test Store"
        assert store.platform == PlatformType.SHOPIFY
        assert store.domain == "test-store.com"
        assert store.currency == "USD"
        assert store.language == "en"
    
    def test_store_domain_validation(self):
        """Test domain validation"""
        # Valid domain
        store = Store(
            name="Test Store",
            platform=PlatformType.SHOPIFY,
            domain="valid-domain.com"
        )
        assert store.domain == "valid-domain.com"
        
        # Invalid domain
        with pytest.raises(ValueError):
            Store(
                name="Test Store",
                platform=PlatformType.SHOPIFY,
                domain="invalid..domain"
            )


class TestValidationUtils:
    """Test ValidationUtils"""
    
    def test_validate_model_data(self):
        """Test model data validation"""
        # Valid data
        data = {
            "name": "Test Product",
            "source_platform": "aliexpress",
            "price": 99.99
        }
        product = ValidationUtils.validate_model_data(Product, data)
        assert product.name == "Test Product"
        
        # Invalid data
        with pytest.raises(ValueError):
            ValidationUtils.validate_model_data(Product, {"name": "Test"})  # Missing required fields
    
    def test_validate_required_fields(self):
        """Test required fields validation"""
        data = {"name": "Test", "source_platform": "aliexpress"}
        ValidationUtils.validate_required_fields(data, ["name", "source_platform"])
        
        with pytest.raises(ValueError):
            ValidationUtils.validate_required_fields(data, ["name", "missing_field"])
    
    def test_validate_email_fields(self):
        """Test email fields validation"""
        data = {"email": "test@example.com"}
        ValidationUtils.validate_email_fields(data, ["email"])
        
        with pytest.raises(ValueError):
            ValidationUtils.validate_email_fields({"email": "invalid-email"}, ["email"])


class TestSerializationUtils:
    """Test SerializationUtils"""
    
    def test_serialize_to_json(self):
        """Test JSON serialization"""
        product = Product(
            name="Test Product",
            source_platform=PlatformType.ALIEXPRESS,
            price=Decimal("99.99")
        )
        
        json_str = SerializationUtils.serialize_to_json(product)
        assert isinstance(json_str, str)
        assert "Test Product" in json_str
    
    def test_serialize_to_dict(self):
        """Test dictionary serialization"""
        product = Product(
            name="Test Product",
            source_platform=PlatformType.ALIEXPRESS,
            price=Decimal("99.99")
        )
        
        data_dict = SerializationUtils.serialize_to_dict(product)
        assert isinstance(data_dict, dict)
        assert data_dict["name"] == "Test Product"
    
    def test_convert_to_database_format(self):
        """Test database format conversion"""
        product = Product(
            name="Test Product",
            source_platform=PlatformType.ALIEXPRESS,
            price=Decimal("99.99")
        )
        
        # PostgreSQL format
        pg_data = SerializationUtils.convert_to_database_format(product, "postgresql")
        assert isinstance(pg_data, dict)
        assert pg_data["name"] == "Test Product"
        assert isinstance(pg_data["price"], float)  # Decimal converted to float
    
    def test_deserialize_from_dict(self):
        """Test deserialization from dictionary"""
        data = {
            "name": "Test Product",
            "source_platform": "aliexpress",
            "price": 99.99
        }
        
        product = SerializationUtils.deserialize_from_dict(Product, data)
        assert product.name == "Test Product"
        assert product.source_platform == PlatformType.ALIEXPRESS


class TestModelFactory:
    """Test ModelFactory"""
    
    def test_create_model(self):
        """Test model creation"""
        data = {
            "name": "Test Product",
            "source_platform": "aliexpress",
            "price": 99.99
        }
        
        product = ModelFactory.create_model(Product, **data)
        assert product.name == "Test Product"
        assert product.source_platform == PlatformType.ALIEXPRESS
    
    def test_create_model_from_dict(self):
        """Test model creation from dictionary"""
        data = {
            "name": "Test Product",
            "source_platform": "aliexpress",
            "price": 99.99
        }
        
        product = ModelFactory.create_model_from_dict(Product, data)
        assert product.name == "Test Product"
    
    def test_create_batch_models(self):
        """Test batch model creation"""
        data_list = [
            {"name": "Product 1", "source_platform": "aliexpress", "price": 99.99},
            {"name": "Product 2", "source_platform": "shopify", "price": 149.99}
        ]
        
        products = ModelFactory.create_batch_models(Product, data_list)
        assert len(products) == 2
        assert products[0].name == "Product 1"
        assert products[1].name == "Product 2"


class TestModelBuilder:
    """Test ModelBuilder"""
    
    def test_model_builder(self):
        """Test model builder"""
        builder = ModelBuilder(Product)
        builder.set_field("name", "Test Product")
        builder.set_field("source_platform", "aliexpress")
        builder.set_field("price", 99.99)
        
        product = builder.build()
        assert product.name == "Test Product"
        assert product.source_platform == PlatformType.ALIEXPRESS
    
    def test_model_builder_with_validation(self):
        """Test model builder with validation"""
        builder = ModelBuilder(Product)
        builder.set_field("name", "Test Product")
        builder.set_field("source_platform", "aliexpress")
        builder.add_validation_rule("required_fields", ["name", "source_platform"])
        
        product = builder.build()
        assert product.name == "Test Product"
    
    def test_model_builder_reset(self):
        """Test model builder reset"""
        builder = ModelBuilder(Product)
        builder.set_field("name", "Test Product")
        builder.reset()
        
        # Should work with empty data due to defaults
        product = builder.build_with_defaults()
        assert product.name is None  # No name set after reset


class TestIntelligenceModels:
    """Test Intelligence Category Models"""
    
    def test_market_trend_creation(self):
        """Test MarketTrend creation"""
        trend = MarketTrend(
            trend_identifier="test-trend-001",
            name="Test Trend",
            category="Technology",
            trend_type="Emerging Technology",
            trend_direction="upward"
        )
        
        assert trend.trend_identifier == "test-trend-001"
        assert trend.name == "Test Trend"
        assert trend.category == "Technology"
        assert trend.trend_direction == "upward"
    
    def test_customer_behavior_creation(self):
        """Test CustomerBehavior creation"""
        behavior = CustomerBehavior(
            aggregation_period_start=datetime.utcnow(),
            aggregation_period_end=datetime.utcnow(),
            merchant_id=uuid.uuid4(),
            store_identifier="test-store",
            customer_cohort_size=100
        )
        
        assert behavior.store_identifier == "test-store"
        assert behavior.customer_cohort_size == 100
        assert behavior.aggregation_method == "differential_privacy"
    
    def test_system_monitoring_creation(self):
        """Test SystemMonitoring creation"""
        monitoring = SystemMonitoring(
            system_name="Test System",
            component_name="Test Component",
            monitoring_period_start=datetime.utcnow(),
            monitoring_period_end=datetime.utcnow()
        )
        
        assert monitoring.system_name == "Test System"
        assert monitoring.component_name == "Test Component"
        assert monitoring.overall_health_score == Decimal("0.00")
    
    def test_ai_discovery_creation(self):
        """Test AIDiscovery creation"""
        discovery = AIDiscovery(
            discovery_session_id="session-001",
            discovery_type="product_research",
            target_market="Electronics",
            discovery_scope="global"
        )
        
        assert discovery.discovery_session_id == "session-001"
        assert discovery.discovery_type == "product_research"
        assert discovery.target_market == "Electronics"


class TestUniversalFrameworkModels:
    """Test Universal Framework Models"""
    
    def test_universal_entity_relationship_creation(self):
        """Test UniversalEntityRelationship creation"""
        relationship = UniversalEntityRelationship(
            source_entity_type="Product",
            source_entity_id=uuid.uuid4(),
            target_entity_type="User",
            target_entity_id=uuid.uuid4(),
            relationship_type=RelationshipType.BELONGS_TO
        )
        
        assert relationship.source_entity_type == "Product"
        assert relationship.target_entity_type == "User"
        assert relationship.relationship_type == RelationshipType.BELONGS_TO
    
    def test_universal_audit_trail_creation(self):
        """Test UniversalAuditTrail creation"""
        audit = UniversalAuditTrail(
            entity_type="Product",
            entity_id=uuid.uuid4(),
            action=AuditAction.CREATE
        )
        
        assert audit.entity_type == "Product"
        assert audit.action == AuditAction.CREATE
    
    def test_universal_configuration_creation(self):
        """Test UniversalConfiguration creation"""
        config = UniversalConfiguration(
            config_key="test.config",
            config_value="test_value",
            config_type="string",
            config_category="test"
        )
        
        assert config.config_key == "test.config"
        assert config.config_value == "test_value"
        assert config.config_type == "string"
    
    def test_ai_model_management_creation(self):
        """Test AIModelManagement creation"""
        model = AIModelManagement(
            model_name="Test Model",
            model_version="1.0.0",
            model_type=ModelType.CLASSIFICATION,
            model_status=ModelStatus.DEPLOYED,
            model_framework="scikit-learn"
        )
        
        assert model.model_name == "Test Model"
        assert model.model_version == "1.0.0"
        assert model.model_type == ModelType.CLASSIFICATION
        assert model.model_status == ModelStatus.DEPLOYED
    
    def test_ai_feature_store_creation(self):
        """Test AIFeatureStore creation"""
        feature = AIFeatureStore(
            feature_name="test_feature",
            feature_type="numerical",
            feature_category="demographics",
            data_source="user_database",
            data_source_type="database"
        )
        
        assert feature.feature_name == "test_feature"
        assert feature.feature_type == "numerical"
        assert feature.feature_category == "demographics"


if __name__ == "__main__":
    pytest.main([__file__])
