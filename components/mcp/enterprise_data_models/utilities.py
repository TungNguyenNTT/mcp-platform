"""
Utility classes for Enterprise Data Models

Validation, serialization, and factory utilities for data model operations.
"""

from typing import Any, Dict, List, Optional, Type, Union, TypeVar
from decimal import Decimal
from datetime import datetime, date
import json
import uuid
from enum import Enum

from pydantic import BaseModel, ValidationError
from .base import ValidationMixin

T = TypeVar('T', bound=BaseModel)


class ValidationUtils:
    """Utility class for data validation operations"""
    
    @staticmethod
    def validate_model_data(model_class: Type[T], data: Dict[str, Any]) -> T:
        """Validate data against a specific model schema"""
        try:
            return model_class(**data)
        except ValidationError as e:
            raise ValueError(f"Validation failed: {e}")
    
    @staticmethod
    def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> bool:
        """Validate that all required fields are present"""
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            raise ValueError(f"Missing required fields: {missing_fields}")
        return True
    
    @staticmethod
    def validate_field_types(data: Dict[str, Any], field_types: Dict[str, Type]) -> bool:
        """Validate field types"""
        for field, expected_type in field_types.items():
            if field in data and not isinstance(data[field], expected_type):
                raise ValueError(f"Field '{field}' must be of type {expected_type.__name__}")
        return True
    
    @staticmethod
    def validate_enum_values(data: Dict[str, Any], enum_fields: Dict[str, Type[Enum]]) -> bool:
        """Validate enum field values"""
        for field, enum_class in enum_fields.items():
            if field in data:
                try:
                    enum_class(data[field])
                except ValueError:
                    valid_values = [e.value for e in enum_class]
                    raise ValueError(f"Field '{field}' must be one of: {valid_values}")
        return True
    
    @staticmethod
    def validate_decimal_ranges(data: Dict[str, Any], decimal_ranges: Dict[str, tuple[Decimal, Decimal]]) -> bool:
        """Validate decimal field ranges"""
        for field, (min_val, max_val) in decimal_ranges.items():
            if field in data:
                value = Decimal(str(data[field]))
                if value < min_val or value > max_val:
                    raise ValueError(f"Field '{field}' must be between {min_val} and {max_val}")
        return True
    
    @staticmethod
    def validate_string_lengths(data: Dict[str, Any], string_lengths: Dict[str, int]) -> bool:
        """Validate string field lengths"""
        for field, max_length in string_lengths.items():
            if field in data and len(str(data[field])) > max_length:
                raise ValueError(f"Field '{field}' cannot exceed {max_length} characters")
        return True
    
    @staticmethod
    def validate_list_lengths(data: Dict[str, Any], list_lengths: Dict[str, int]) -> bool:
        """Validate list field lengths"""
        for field, max_length in list_lengths.items():
            if field in data and len(data[field]) > max_length:
                raise ValueError(f"Field '{field}' cannot exceed {max_length} items")
        return True
    
    @staticmethod
    def validate_uuid_fields(data: Dict[str, Any], uuid_fields: List[str]) -> bool:
        """Validate UUID field formats"""
        for field in uuid_fields:
            if field in data:
                try:
                    uuid.UUID(str(data[field]))
                except ValueError:
                    raise ValueError(f"Field '{field}' must be a valid UUID")
        return True
    
    @staticmethod
    def validate_datetime_fields(data: Dict[str, Any], datetime_fields: List[str]) -> bool:
        """Validate datetime field formats"""
        for field in datetime_fields:
            if field in data:
                if isinstance(data[field], str):
                    try:
                        datetime.fromisoformat(data[field].replace('Z', '+00:00'))
                    except ValueError:
                        raise ValueError(f"Field '{field}' must be a valid ISO datetime")
        return True
    
    @staticmethod
    def validate_email_fields(data: Dict[str, Any], email_fields: List[str]) -> bool:
        """Validate email field formats"""
        for field in email_fields:
            if field in data:
                ValidationMixin.validate_email(data[field])
        return True
    
    @staticmethod
    def validate_url_fields(data: Dict[str, Any], url_fields: List[str]) -> bool:
        """Validate URL field formats"""
        for field in url_fields:
            if field in data:
                ValidationMixin.validate_url(data[field])
        return True
    
    @staticmethod
    def comprehensive_validation(data: Dict[str, Any], validation_rules: Dict[str, Any]) -> bool:
        """Perform comprehensive validation using multiple validation rules"""
        try:
            # Required fields validation
            if 'required_fields' in validation_rules:
                ValidationUtils.validate_required_fields(data, validation_rules['required_fields'])
            
            # Field types validation
            if 'field_types' in validation_rules:
                ValidationUtils.validate_field_types(data, validation_rules['field_types'])
            
            # Enum values validation
            if 'enum_fields' in validation_rules:
                ValidationUtils.validate_enum_values(data, validation_rules['enum_fields'])
            
            # Decimal ranges validation
            if 'decimal_ranges' in validation_rules:
                ValidationUtils.validate_decimal_ranges(data, validation_rules['decimal_ranges'])
            
            # String lengths validation
            if 'string_lengths' in validation_rules:
                ValidationUtils.validate_string_lengths(data, validation_rules['string_lengths'])
            
            # List lengths validation
            if 'list_lengths' in validation_rules:
                ValidationUtils.validate_list_lengths(data, validation_rules['list_lengths'])
            
            # UUID fields validation
            if 'uuid_fields' in validation_rules:
                ValidationUtils.validate_uuid_fields(data, validation_rules['uuid_fields'])
            
            # Datetime fields validation
            if 'datetime_fields' in validation_rules:
                ValidationUtils.validate_datetime_fields(data, validation_rules['datetime_fields'])
            
            # Email fields validation
            if 'email_fields' in validation_rules:
                ValidationUtils.validate_email_fields(data, validation_rules['email_fields'])
            
            # URL fields validation
            if 'url_fields' in validation_rules:
                ValidationUtils.validate_url_fields(data, validation_rules['url_fields'])
            
            return True
        except Exception as e:
            raise ValueError(f"Comprehensive validation failed: {e}")


class SerializationUtils:
    """Utility class for data serialization and format conversion"""
    
    @staticmethod
    def serialize_to_json(model: BaseModel, **kwargs) -> str:
        """Serialize model to JSON string"""
        return model.model_dump_json(**kwargs)
    
    @staticmethod
    def serialize_to_dict(model: BaseModel, **kwargs) -> Dict[str, Any]:
        """Serialize model to dictionary"""
        return model.model_dump(**kwargs)
    
    @staticmethod
    def deserialize_from_json(model_class: Type[T], json_str: str) -> T:
        """Deserialize JSON string to model instance"""
        try:
            data = json.loads(json_str)
            return model_class(**data)
        except (json.JSONDecodeError, ValidationError) as e:
            raise ValueError(f"Deserialization failed: {e}")
    
    @staticmethod
    def deserialize_from_dict(model_class: Type[T], data: Dict[str, Any]) -> T:
        """Deserialize dictionary to model instance"""
        try:
            return model_class(**data)
        except ValidationError as e:
            raise ValueError(f"Deserialization failed: {e}")
    
    @staticmethod
    def convert_to_database_format(model: BaseModel, database_type: str) -> Dict[str, Any]:
        """Convert model to database-specific format"""
        data = model.model_dump()
        
        if database_type.lower() == 'postgresql':
            return SerializationUtils._convert_to_postgresql_format(data)
        elif database_type.lower() == 'clickhouse':
            return SerializationUtils._convert_to_clickhouse_format(data)
        elif database_type.lower() == 'elasticsearch':
            return SerializationUtils._convert_to_elasticsearch_format(data)
        elif database_type.lower() == 'redis':
            return SerializationUtils._convert_to_redis_format(data)
        else:
            return data
    
    @staticmethod
    def convert_from_database_format(model_class: Type[T], data: Dict[str, Any], database_type: str) -> T:
        """Convert database-specific format to model instance"""
        if database_type.lower() == 'postgresql':
            data = SerializationUtils._convert_from_postgresql_format(data)
        elif database_type.lower() == 'clickhouse':
            data = SerializationUtils._convert_from_clickhouse_format(data)
        elif database_type.lower() == 'elasticsearch':
            data = SerializationUtils._convert_from_elasticsearch_format(data)
        elif database_type.lower() == 'redis':
            data = SerializationUtils._convert_from_redis_format(data)
        
        return model_class(**data)
    
    @staticmethod
    def _convert_to_postgresql_format(data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert to PostgreSQL format"""
        converted = {}
        for key, value in data.items():
            if isinstance(value, datetime):
                converted[key] = value.isoformat()
            elif isinstance(value, date):
                converted[key] = value.isoformat()
            elif isinstance(value, Decimal):
                converted[key] = float(value)
            elif isinstance(value, uuid.UUID):
                converted[key] = str(value)
            elif isinstance(value, Enum):
                converted[key] = value.value
            else:
                converted[key] = value
        return converted
    
    @staticmethod
    def _convert_from_postgresql_format(data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert from PostgreSQL format"""
        return data  # PostgreSQL format is already compatible
    
    @staticmethod
    def _convert_to_clickhouse_format(data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert to ClickHouse format"""
        converted = {}
        for key, value in data.items():
            if isinstance(value, datetime):
                converted[key] = value.strftime('%Y-%m-%d %H:%M:%S')
            elif isinstance(value, date):
                converted[key] = value.strftime('%Y-%m-%d')
            elif isinstance(value, Decimal):
                converted[key] = float(value)
            elif isinstance(value, uuid.UUID):
                converted[key] = str(value)
            elif isinstance(value, Enum):
                converted[key] = value.value
            else:
                converted[key] = value
        return converted
    
    @staticmethod
    def _convert_from_clickhouse_format(data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert from ClickHouse format"""
        return data  # ClickHouse format is already compatible
    
    @staticmethod
    def _convert_to_elasticsearch_format(data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert to Elasticsearch format"""
        converted = {}
        for key, value in data.items():
            if isinstance(value, datetime):
                converted[key] = value.isoformat()
            elif isinstance(value, date):
                converted[key] = value.isoformat()
            elif isinstance(value, Decimal):
                converted[key] = float(value)
            elif isinstance(value, uuid.UUID):
                converted[key] = str(value)
            elif isinstance(value, Enum):
                converted[key] = value.value
            elif isinstance(value, dict):
                converted[key] = SerializationUtils._convert_to_elasticsearch_format(value)
            elif isinstance(value, list):
                converted[key] = [
                    SerializationUtils._convert_to_elasticsearch_format(item) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                converted[key] = value
        return converted
    
    @staticmethod
    def _convert_from_elasticsearch_format(data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert from Elasticsearch format"""
        return data  # Elasticsearch format is already compatible
    
    @staticmethod
    def _convert_to_redis_format(data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert to Redis format (JSON serializable)"""
        return SerializationUtils._convert_to_elasticsearch_format(data)
    
    @staticmethod
    def _convert_from_redis_format(data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert from Redis format"""
        return data  # Redis format is already compatible


class ModelFactory:
    """Factory class for creating model instances"""
    
    @staticmethod
    def create_model(model_class: Type[T], **kwargs) -> T:
        """Create a model instance with provided data"""
        try:
            return model_class(**kwargs)
        except ValidationError as e:
            raise ValueError(f"Model creation failed: {e}")
    
    @staticmethod
    def create_model_from_dict(model_class: Type[T], data: Dict[str, Any]) -> T:
        """Create a model instance from dictionary"""
        return ModelFactory.create_model(model_class, **data)
    
    @staticmethod
    def create_model_from_json(model_class: Type[T], json_str: str) -> T:
        """Create a model instance from JSON string"""
        data = json.loads(json_str)
        return ModelFactory.create_model_from_dict(model_class, data)
    
    @staticmethod
    def create_batch_models(model_class: Type[T], data_list: List[Dict[str, Any]]) -> List[T]:
        """Create multiple model instances from list of dictionaries"""
        models = []
        for data in data_list:
            try:
                model = model_class(**data)
                models.append(model)
            except ValidationError as e:
                raise ValueError(f"Batch model creation failed at item {len(models)}: {e}")
        return models
    
    @staticmethod
    def create_model_with_defaults(model_class: Type[T], **kwargs) -> T:
        """Create a model instance with default values for missing fields"""
        # Get model fields with defaults
        model_fields = model_class.model_fields
        default_data = {}
        
        for field_name, field_info in model_fields.items():
            if field_name not in kwargs and field_info.default is not None:
                default_data[field_name] = field_info.default
            elif field_name not in kwargs and field_info.default_factory is not None:
                default_data[field_name] = field_info.default_factory()
        
        # Merge with provided kwargs
        final_data = {**default_data, **kwargs}
        return ModelFactory.create_model(model_class, **final_data)


class ModelBuilder:
    """Builder class for complex model creation"""
    
    def __init__(self, model_class: Type[T]):
        self.model_class = model_class
        self.data: Dict[str, Any] = {}
        self.validation_rules: Dict[str, Any] = {}
    
    def set_field(self, field_name: str, value: Any) -> 'ModelBuilder':
        """Set a field value"""
        self.data[field_name] = value
        return self
    
    def set_fields(self, fields: Dict[str, Any]) -> 'ModelBuilder':
        """Set multiple field values"""
        self.data.update(fields)
        return self
    
    def add_validation_rule(self, rule_name: str, rule_value: Any) -> 'ModelBuilder':
        """Add a validation rule"""
        self.validation_rules[rule_name] = rule_value
        return self
    
    def validate(self) -> 'ModelBuilder':
        """Validate current data"""
        if self.validation_rules:
            ValidationUtils.comprehensive_validation(self.data, self.validation_rules)
        return self
    
    def build(self) -> T:
        """Build the model instance"""
        # Validate if rules are provided
        if self.validation_rules:
            ValidationUtils.comprehensive_validation(self.data, self.validation_rules)
        
        # Create the model
        return ModelFactory.create_model(self.model_class, **self.data)
    
    def build_with_defaults(self) -> T:
        """Build the model instance with defaults for missing fields"""
        return ModelFactory.create_model_with_defaults(self.model_class, **self.data)
    
    def reset(self) -> 'ModelBuilder':
        """Reset the builder"""
        self.data = {}
        self.validation_rules = {}
        return self
    
    def copy(self) -> 'ModelBuilder':
        """Create a copy of the builder"""
        new_builder = ModelBuilder(self.model_class)
        new_builder.data = self.data.copy()
        new_builder.validation_rules = self.validation_rules.copy()
        return new_builder
