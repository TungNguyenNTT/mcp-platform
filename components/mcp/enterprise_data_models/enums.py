"""
Enumerations for Enterprise Data Models

Comprehensive enumerations used across all data models.
"""

from enum import Enum


class PlatformType(str, Enum):
    """Supported platform types"""
    ALIEXPRESS = "aliexpress"
    SHOPIFY = "shopify"
    AMAZON = "amazon"
    ETSY = "etsy"
    WOOCOMMERCE = "woocommerce"
    CUSTOM = "custom"


class ProductStatus(str, Enum):
    """Product status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"
    PENDING = "pending"
    DRAFT = "draft"


class BusinessType(str, Enum):
    """Business type enumeration"""
    INDIVIDUAL = "individual"
    BUSINESS = "business"
    ENTERPRISE = "enterprise"
    ANONYMOUS = "anonymous"


class CompetitionLevel(str, Enum):
    """Competition level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"
    UNKNOWN = "unknown"


class AccountStatus(str, Enum):
    """Account status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"
    CANCELLED = "cancelled"


class RelationshipType(str, Enum):
    """Relationship type enumeration"""
    BELONGS_TO = "belongs_to"
    HAS_MANY = "has_many"
    MANY_TO_MANY = "many_to_many"
    DEPENDS_ON = "depends_on"
    ASSOCIATED_WITH = "associated_with"


class AuditAction(str, Enum):
    """Audit action enumeration"""
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    READ = "READ"
    EXPORT = "EXPORT"
    IMPORT = "IMPORT"


class ModelType(str, Enum):
    """AI model type enumeration"""
    CLASSIFICATION = "CLASSIFICATION"
    REGRESSION = "REGRESSION"
    CLUSTERING = "CLUSTERING"
    NLP = "NLP"
    VISION = "VISION"
    RECOMMENDATION = "RECOMMENDATION"
    ANOMALY_DETECTION = "ANOMALY_DETECTION"


class ModelStatus(str, Enum):
    """AI model status enumeration"""
    TRAINING = "TRAINING"
    VALIDATING = "VALIDATING"
    DEPLOYED = "DEPLOYED"
    DEPRECATED = "DEPRECATED"
    FAILED = "FAILED"
