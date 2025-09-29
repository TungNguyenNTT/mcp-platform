"""
Customer Intelligence Components
Provides customer profiling, sentiment analysis, and behavioral analysis capabilities.
"""

from .core import CustomerIntelligenceService
from .models import (
    CustomerProfile,
    Customer360View,
    SentimentAnalysis,
    CustomerSegment,
    BehaviorPrediction,
    SupportTicket,
    CustomerQuery,
    CustomerUpdate,
    CustomerSync,
)

__all__ = [
    "CustomerIntelligenceService",
    "CustomerProfile",
    "Customer360View", 
    "SentimentAnalysis",
    "CustomerSegment",
    "BehaviorPrediction",
    "SupportTicket",
    "CustomerQuery",
    "CustomerUpdate",
    "CustomerSync",
]
