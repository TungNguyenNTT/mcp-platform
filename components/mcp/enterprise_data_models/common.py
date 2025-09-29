"""
Common field types and data structures for Enterprise Data Models

Reusable data structures used across multiple models.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, validator
from decimal import Decimal
from datetime import datetime


# Vector embedding type (1536 dimensions for OpenAI)
VectorEmbedding = List[float]


class ImageData(BaseModel):
    """Image data structure"""
    url: str = Field(..., description="Image URL")
    alt_text: Optional[str] = Field(None, description="Alternative text")
    width: Optional[int] = Field(None, ge=1, description="Image width in pixels")
    height: Optional[int] = Field(None, ge=1, description="Image height in pixels")
    format: Optional[str] = Field(None, description="Image format")
    size_bytes: Optional[int] = Field(None, ge=0, description="Image size in bytes")


class VideoData(BaseModel):
    """Video data structure"""
    url: str = Field(..., description="Video URL")
    thumbnail_url: Optional[str] = Field(None, description="Thumbnail URL")
    duration_seconds: Optional[int] = Field(None, ge=0, description="Video duration")
    format: Optional[str] = Field(None, description="Video format")
    size_bytes: Optional[int] = Field(None, ge=0, description="Video size in bytes")


class Dimensions(BaseModel):
    """Product dimensions"""
    length: Optional[Decimal] = Field(None, ge=0, description="Length in cm")
    width: Optional[Decimal] = Field(None, ge=0, description="Width in cm")
    height: Optional[Decimal] = Field(None, ge=0, description="Height in cm")
    unit: str = Field(default="cm", description="Unit of measurement")


class Address(BaseModel):
    """Address information"""
    street: Optional[str] = Field(None, description="Street address")
    city: Optional[str] = Field(None, description="City")
    state: Optional[str] = Field(None, description="State/Province")
    postal_code: Optional[str] = Field(None, description="Postal code")
    country: Optional[str] = Field(None, description="Country code")
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90, description="Latitude")
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180, description="Longitude")


class PriceRange(BaseModel):
    """Price range information"""
    min_price: Decimal = Field(..., ge=0, description="Minimum price")
    max_price: Decimal = Field(..., ge=0, description="Maximum price")
    currency: str = Field(default="USD", max_length=3, description="Currency code")
    
    @validator('max_price')
    def max_price_greater_than_min(cls, v, values):
        if 'min_price' in values and v < values['min_price']:
            raise ValueError('max_price must be greater than or equal to min_price')
        return v


class PerformanceMetrics(BaseModel):
    """Performance metrics structure"""
    score: Decimal = Field(..., ge=0, le=100, description="Performance score")
    percentile: Optional[Decimal] = Field(None, ge=0, le=100, description="Percentile ranking")
    trend: Optional[str] = Field(None, description="Trend direction")
    benchmark: Optional[Decimal] = Field(None, ge=0, le=100, description="Benchmark score")
    last_updated: Optional[datetime] = Field(None, description="Last update timestamp")
