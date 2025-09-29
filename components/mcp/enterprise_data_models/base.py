"""
Base models and mixins for Enterprise Data Models

Foundation classes used by all data models.
"""

from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, List, Dict, Any, Union
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
import uuid


class BaseEntity(BaseModel):
    """Base model for all entities with common fields and validation"""
    
    model_config = ConfigDict(
        from_attributes=True,
        validate_assignment=True,
        arbitrary_types_allowed=True,
        json_encoders={
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v),
            uuid.UUID: lambda v: str(v)
        }
    )
    
    # Primary Keys
    id: uuid.UUID = Field(default_factory=uuid.uuid4, description="Unique identifier")
    
    # Platform Integration
    platform_identifiers: Dict[str, str] = Field(
        default_factory=dict, 
        description="Multi-platform identifiers"
    )
    
    # AI Intelligence
    ai_insights: Dict[str, Any] = Field(
        default_factory=dict, 
        description="AI-generated insights"
    )
    
    # Data Quality
    data_quality_score: Decimal = Field(
        default=Decimal('0.00'), 
        ge=0, le=1, 
        description="Data quality score"
    )
    data_completeness_percentage: Decimal = Field(
        default=Decimal('0.00'), 
        ge=0, le=100, 
        description="Data completeness percentage"
    )
    last_quality_assessment: Optional[datetime] = Field(
        None, 
        description="Last quality assessment timestamp"
    )
    data_source_reliability: Decimal = Field(
        default=Decimal('0.00'), 
        ge=0, le=1, 
        description="Source reliability score"
    )
    
    # Temporal Fields
    created_at: datetime = Field(
        default_factory=datetime.utcnow, 
        description="Creation timestamp"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow, 
        description="Last update timestamp"
    )
    
    @field_validator('updated_at', mode='before')
    @classmethod
    def update_timestamp(cls, v):
        return datetime.utcnow()


class ValidationMixin:
    """Mixin class providing common validation methods"""
    
    @staticmethod
    def validate_email(email: str) -> str:
        """Validate email format"""
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValueError('Invalid email format')
        return email.lower()
    
    @staticmethod
    def validate_url(url: str) -> str:
        """Validate URL format"""
        import re
        url_pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        if not re.match(url_pattern, url):
            raise ValueError('Invalid URL format')
        return url
    
    @staticmethod
    def validate_phone(phone: str) -> str:
        """Validate phone number format"""
        import re
        # Remove all non-digit characters
        digits_only = re.sub(r'\D', '', phone)
        if len(digits_only) < 10:
            raise ValueError('Phone number must have at least 10 digits')
        return digits_only
    
    @staticmethod
    def validate_currency_code(currency: str) -> str:
        """Validate currency code format"""
        valid_currencies = ['USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD', 'CHF', 'CNY', 'INR', 'BRL']
        if currency not in valid_currencies:
            raise ValueError(f'Invalid currency code: {currency}')
        return currency
    
    @staticmethod
    def validate_country_code(country: str) -> str:
        """Validate country code format (ISO 3166-1 alpha-2)"""
        import re
        if not re.match(r'^[A-Z]{2}$', country):
            raise ValueError('Country code must be 2 uppercase letters (ISO 3166-1 alpha-2)')
        return country
    
    @staticmethod
    def validate_language_code(language: str) -> str:
        """Validate language code format (ISO 639-1)"""
        import re
        if not re.match(r'^[a-z]{2}$', language):
            raise ValueError('Language code must be 2 lowercase letters (ISO 639-1)')
        return language
    
    @staticmethod
    def validate_uuid(uuid_str: str) -> str:
        """Validate UUID format"""
        try:
            uuid.UUID(uuid_str)
            return uuid_str
        except ValueError:
            raise ValueError('Invalid UUID format')
    
    @staticmethod
    def validate_decimal_range(value: Decimal, min_val: Decimal, max_val: Decimal) -> Decimal:
        """Validate decimal value is within range"""
        if value < min_val or value > max_val:
            raise ValueError(f'Value must be between {min_val} and {max_val}')
        return value
    
    @staticmethod
    def validate_percentage(value: Decimal) -> Decimal:
        """Validate percentage value (0-100)"""
        return ValidationMixin.validate_decimal_range(value, Decimal('0.00'), Decimal('100.00'))
    
    @staticmethod
    def validate_score(value: Decimal) -> Decimal:
        """Validate score value (0-1)"""
        return ValidationMixin.validate_decimal_range(value, Decimal('0.00'), Decimal('1.00'))
    
    @staticmethod
    def validate_positive_decimal(value: Decimal) -> Decimal:
        """Validate positive decimal value"""
        if value < 0:
            raise ValueError('Value must be positive')
        return value
    
    @staticmethod
    def validate_non_empty_string(value: str, field_name: str = "field") -> str:
        """Validate non-empty string"""
        if not value or not value.strip():
            raise ValueError(f'{field_name} cannot be empty')
        return value.strip()
    
    @staticmethod
    def validate_max_length(value: str, max_length: int, field_name: str = "field") -> str:
        """Validate string length"""
        if len(value) > max_length:
            raise ValueError(f'{field_name} cannot exceed {max_length} characters')
        return value
    
    @staticmethod
    def validate_list_length(value: List[Any], max_length: int, field_name: str = "field") -> List[Any]:
        """Validate list length"""
        if len(value) > max_length:
            raise ValueError(f'{field_name} cannot exceed {max_length} items')
        return value
    
    @staticmethod
    def validate_enum_value(value: str, enum_class: type, field_name: str = "field") -> str:
        """Validate enum value"""
        try:
            enum_class(value)
            return value
        except ValueError:
            valid_values = [e.value for e in enum_class]
            raise ValueError(f'{field_name} must be one of: {", ".join(valid_values)}')
    
    @staticmethod
    def validate_date_range(start_date: date, end_date: date, field_name: str = "date range") -> tuple[date, date]:
        """Validate date range"""
        if start_date > end_date:
            raise ValueError(f'{field_name} start date must be before end date')
        return start_date, end_date
    
    @staticmethod
    def validate_datetime_range(start_datetime: datetime, end_datetime: datetime, field_name: str = "datetime range") -> tuple[datetime, datetime]:
        """Validate datetime range"""
        if start_datetime > end_datetime:
            raise ValueError(f'{field_name} start datetime must be before end datetime')
        return start_datetime, end_datetime
