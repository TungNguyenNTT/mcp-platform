"""
Enterprise Data Models Business Logic Service

Core business logic for Enterprise Data Models operations.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union, Type
from uuid import UUID, uuid4

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from . import (
    # Core Entity Models
    Product, User, Store, Collection, CollectionItem, TrackingProduct, MarketAnalysis, ProductVariant,
    # Intelligence Category Models
    MarketTrend, CustomerBehavior, SystemMonitoring, AIDiscovery,
    # Universal Framework Models
    UniversalEntityRelationship, UniversalAuditTrail, UniversalConfiguration, AIModelManagement, AIFeatureStore,
    # Base Models
    BaseEntity, ValidationMixin,
    # Utilities
    ValidationUtils, SerializationUtils, ModelFactory, ModelBuilder,
    # Enums
    PlatformType, ProductStatus, BusinessType, CompetitionLevel, AccountStatus, RelationshipType, AuditAction, ModelType, ModelStatus
)

logger = structlog.get_logger(__name__)


class EnterpriseDataModelsService:
    """Core service for Enterprise Data Models operations."""
    
    def __init__(self):
        """Initialize the Enterprise Data Models service."""
        self.model_registry = self._build_model_registry()
        self.performance_metrics = {
            "model_validation_avg_ms": 0,
            "serialization_avg_ms": 0,
            "deserialization_avg_ms": 0,
            "model_creation_avg_ms": 0
        }
        self.request_count = 0
        self.start_time = datetime.utcnow()
    
    def _build_model_registry(self) -> Dict[str, Type]:
        """Build registry of all available models."""
        return {
            # Core Entity Models
            "Product": Product,
            "User": User,
            "Store": Store,
            "Collection": Collection,
            "CollectionItem": CollectionItem,
            "TrackingProduct": TrackingProduct,
            "MarketAnalysis": MarketAnalysis,
            "ProductVariant": ProductVariant,
            # Intelligence Category Models
            "MarketTrend": MarketTrend,
            "CustomerBehavior": CustomerBehavior,
            "SystemMonitoring": SystemMonitoring,
            "AIDiscovery": AIDiscovery,
            # Universal Framework Models
            "UniversalEntityRelationship": UniversalEntityRelationship,
            "UniversalAuditTrail": UniversalAuditTrail,
            "UniversalConfiguration": UniversalConfiguration,
            "AIModelManagement": AIModelManagement,
            "AIFeatureStore": AIFeatureStore,
            # Base Models
            "BaseEntity": BaseEntity,
        }
    
    async def get_model_schema(self, model_name: str) -> Dict[str, Any]:
        """Get JSON schema for a specific model."""
        try:
            logger.info("Getting model schema", model_name=model_name)
            
            if model_name not in self.model_registry:
                raise ValueError(f"Unknown model: {model_name}")
            
            model_class = self.model_registry[model_name]
            schema = model_class.model_json_schema()
            
            return {
                "model_name": model_name,
                "schema": schema,
                "field_count": len(schema.get("properties", {})),
                "required_fields": schema.get("required", []),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to get model schema", model_name=model_name, error=str(e))
            raise
    
    async def validate_model_data(self, model_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate data against a specific model schema."""
        start_time = time.time()
        try:
            logger.info("Validating model data", model_name=model_name)
            
            if model_name not in self.model_registry:
                raise ValueError(f"Unknown model: {model_name}")
            
            model_class = self.model_registry[model_name]
            
            # Validate data
            try:
                instance = model_class(**data)
                validation_time = (time.time() - start_time) * 1000
                self._update_performance_metrics("model_validation_avg_ms", validation_time)
                
                return {
                    "valid": True,
                    "model_name": model_name,
                    "validated_data": instance.model_dump(),
                    "validation_time_ms": validation_time,
                    "timestamp": datetime.utcnow().isoformat()
                }
            except Exception as validation_error:
                validation_time = (time.time() - start_time) * 1000
                self._update_performance_metrics("model_validation_avg_ms", validation_time)
                
                return {
                    "valid": False,
                    "model_name": model_name,
                    "error": str(validation_error),
                    "validation_time_ms": validation_time,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            logger.error("Failed to validate model data", model_name=model_name, error=str(e))
            raise
    
    async def serialize_model_to_database(self, model_name: str, data: Dict[str, Any], database_type: str) -> Dict[str, Any]:
        """Convert model to database-compatible format."""
        start_time = time.time()
        try:
            logger.info("Serializing model to database", model_name=model_name, database_type=database_type)
            
            if model_name not in self.model_registry:
                raise ValueError(f"Unknown model: {model_name}")
            
            model_class = self.model_registry[model_name]
            instance = model_class(**data)
            
            # Serialize to database format
            serialized_data = SerializationUtils.serialize_to_database(instance, database_type)
            
            serialization_time = (time.time() - start_time) * 1000
            self._update_performance_metrics("serialization_avg_ms", serialization_time)
            
            return {
                "model_name": model_name,
                "database_type": database_type,
                "serialized_data": serialized_data,
                "serialization_time_ms": serialization_time,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to serialize model to database", model_name=model_name, error=str(e))
            raise
    
    async def deserialize_model_from_database(self, model_name: str, data: Dict[str, Any], database_type: str) -> Dict[str, Any]:
        """Convert database format to model."""
        start_time = time.time()
        try:
            logger.info("Deserializing model from database", model_name=model_name, database_type=database_type)
            
            if model_name not in self.model_registry:
                raise ValueError(f"Unknown model: {model_name}")
            
            model_class = self.model_registry[model_name]
            
            # Deserialize from database format
            instance = SerializationUtils.deserialize_from_database(model_class, data, database_type)
            
            deserialization_time = (time.time() - start_time) * 1000
            self._update_performance_metrics("deserialization_avg_ms", deserialization_time)
            
            return {
                "model_name": model_name,
                "database_type": database_type,
                "deserialized_data": instance.model_dump(),
                "deserialization_time_ms": deserialization_time,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to deserialize model from database", model_name=model_name, error=str(e))
            raise
    
    async def create_model_instance(self, model_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create model instance using factory pattern."""
        start_time = time.time()
        try:
            logger.info("Creating model instance", model_name=model_name)
            
            if model_name not in self.model_registry:
                raise ValueError(f"Unknown model: {model_name}")
            
            model_class = self.model_registry[model_name]
            
            # Create instance using factory
            instance = ModelFactory.create_model(model_class, data)
            
            creation_time = (time.time() - start_time) * 1000
            self._update_performance_metrics("model_creation_avg_ms", creation_time)
            
            return {
                "model_name": model_name,
                "instance_data": instance.model_dump(),
                "instance_id": str(instance.id),
                "creation_time_ms": creation_time,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to create model instance", model_name=model_name, error=str(e))
            raise
    
    async def get_model_validation_rules(self, model_name: str) -> Dict[str, Any]:
        """Get validation rules for a specific model."""
        try:
            logger.info("Getting model validation rules", model_name=model_name)
            
            if model_name not in self.model_registry:
                raise ValueError(f"Unknown model: {model_name}")
            
            model_class = self.model_registry[model_name]
            schema = model_class.model_json_schema()
            
            validation_rules = {
                "required_fields": schema.get("required", []),
                "field_types": {field: info.get("type") for field, info in schema.get("properties", {}).items()},
                "field_constraints": {field: info for field, info in schema.get("properties", {}).items()}
            }
            
            return {
                "model_name": model_name,
                "validation_rules": validation_rules,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to get model validation rules", model_name=model_name, error=str(e))
            raise
    
    async def get_model_field_documentation(self, model_name: str) -> Dict[str, Any]:
        """Get field documentation for a specific model."""
        try:
            logger.info("Getting model field documentation", model_name=model_name)
            
            if model_name not in self.model_registry:
                raise ValueError(f"Unknown model: {model_name}")
            
            model_class = self.model_registry[model_name]
            schema = model_class.model_json_schema()
            
            field_documentation = {}
            for field_name, field_info in schema.get("properties", {}).items():
                field_documentation[field_name] = {
                    "type": field_info.get("type"),
                    "description": field_info.get("description", ""),
                    "required": field_name in schema.get("required", []),
                    "constraints": {k: v for k, v in field_info.items() if k not in ["type", "description"]}
                }
            
            return {
                "model_name": model_name,
                "field_documentation": field_documentation,
                "field_count": len(field_documentation),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to get model field documentation", model_name=model_name, error=str(e))
            raise
    
    async def get_available_models(self) -> Dict[str, Any]:
        """Get list of all available models."""
        try:
            logger.info("Getting available models")
            
            models_info = {}
            for model_name, model_class in self.model_registry.items():
                schema = model_class.model_json_schema()
                models_info[model_name] = {
                    "field_count": len(schema.get("properties", {})),
                    "required_fields": schema.get("required", []),
                    "description": schema.get("description", "")
                }
            
            return {
                "models": models_info,
                "total_models": len(models_info),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to get available models", error=str(e))
            raise
    
    async def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for model operations."""
        try:
            logger.info("Getting performance metrics")
            
            uptime = (datetime.utcnow() - self.start_time).total_seconds()
            
            return {
                "performance_metrics": self.performance_metrics.copy(),
                "request_count": self.request_count,
                "uptime_seconds": uptime,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to get performance metrics", error=str(e))
            raise
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get health status of the service."""
        try:
            logger.info("Getting health status")
            
            uptime = (datetime.utcnow() - self.start_time).total_seconds()
            
            return {
                "overall_status": "healthy",
                "status_code": 200,
                "components": {
                    "model_registry": {
                        "status": "healthy",
                        "models_loaded": len(self.model_registry)
                    },
                    "performance_metrics": {
                        "status": "healthy",
                        "avg_validation_time_ms": self.performance_metrics["model_validation_avg_ms"]
                    },
                    "service": {
                        "status": "healthy",
                        "uptime_seconds": uptime,
                        "request_count": self.request_count
                    }
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to get health status", error=str(e))
            raise
    
    def _update_performance_metrics(self, metric_name: str, value: float):
        """Update performance metrics with exponential moving average."""
        if self.performance_metrics[metric_name] == 0:
            self.performance_metrics[metric_name] = value
        else:
            # Exponential moving average with alpha=0.1
            self.performance_metrics[metric_name] = 0.9 * self.performance_metrics[metric_name] + 0.1 * value
        
        self.request_count += 1
