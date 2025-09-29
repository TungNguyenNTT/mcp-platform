"""
Enterprise Data Models

Comprehensive Pydantic data models for AI-driven polyglot database architecture.
"""

from .base import BaseEntity, ValidationMixin
from .enums import (
    PlatformType,
    ProductStatus,
    BusinessType,
    CompetitionLevel,
    AccountStatus,
    RelationshipType,
    AuditAction,
    ModelType,
    ModelStatus,
)
from .common import (
    VectorEmbedding,
    ImageData,
    VideoData,
    Dimensions,
    Address,
    PriceRange,
    PerformanceMetrics,
)
from .core_entities import (
    Product,
    User,
    Store,
    Collection,
    CollectionItem,
    TrackingProduct,
    MarketAnalysis,
    ProductVariant,
)
from .intelligence_models import (
    MarketTrend,
    CustomerBehavior,
    SystemMonitoring,
    AIDiscovery,
)
from .universal_framework import (
    UniversalEntityRelationship,
    UniversalAuditTrail,
    UniversalConfiguration,
    AIModelManagement,
    AIFeatureStore,
)
from .utilities import (
    ValidationUtils,
    SerializationUtils,
    ModelFactory,
    ModelBuilder,
)

__all__ = [
    # Base Models
    "BaseEntity",
    "ValidationMixin",
    
    # Enumerations
    "PlatformType",
    "ProductStatus",
    "BusinessType",
    "CompetitionLevel",
    "AccountStatus",
    "RelationshipType",
    "AuditAction",
    "ModelType",
    "ModelStatus",
    
    # Common Types
    "VectorEmbedding",
    "ImageData",
    "VideoData",
    "Dimensions",
    "Address",
    "PriceRange",
    "PerformanceMetrics",
    
    # Core Entity Models
    "Product",
    "User",
    "Store",
    "Collection",
    "CollectionItem",
    "TrackingProduct",
    "MarketAnalysis",
    "ProductVariant",
    
    # Intelligence Category Models
    "MarketTrend",
    "CustomerBehavior",
    "SystemMonitoring",
    "AIDiscovery",
    
    # Universal Framework Models
    "UniversalEntityRelationship",
    "UniversalAuditTrail",
    "UniversalConfiguration",
    "AIModelManagement",
    "AIFeatureStore",
    
    # Utilities
    "ValidationUtils",
    "SerializationUtils",
    "ModelFactory",
    "ModelBuilder",
]
