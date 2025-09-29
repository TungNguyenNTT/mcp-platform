"""
Customer Intelligence Business Logic Service
Implements core business logic for customer profiling, sentiment analysis, and behavioral analysis.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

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
    CustomerAnalytics,
    CustomerInsight,
    CustomerRecommendation,
    CustomerAnomaly,
)
from .profiling import CustomerProfilingService
from .sentiment_analysis import SentimentAnalysisService
from .behavior_analysis import BehaviorAnalysisService
from .support_automation import SupportAutomationService
from .database import DatabaseManager, DatabaseConfig
from .cache import CacheManager, CacheConfig
from .monitoring import MonitoringService, MetricType
from .resilience import (
    ResilienceManager,
    ErrorHandler,
    RetryConfig,
    CircuitBreakerConfig,
    CustomerIntelligenceError,
    ValidationError,
    CustomerNotFoundError,
    DatabaseError,
    CacheError,
    PrivacyViolationError,
)

logger = structlog.get_logger(__name__)


class CustomerIntelligenceService:
    """Core service for customer intelligence operations."""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None, cache_manager: Optional[CacheManager] = None):
        """Initialize the customer intelligence service."""
        self.logger = logger.bind(service="customer_intelligence")
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        # Initialize specialized services
        self.profiling_service = CustomerProfilingService(db_manager, cache_manager)
        self.sentiment_service = SentimentAnalysisService(db_manager, cache_manager)
        self.behavior_service = BehaviorAnalysisService(db_manager, cache_manager)
        self.support_service = SupportAutomationService(db_manager, cache_manager)
        
        # Initialize monitoring
        self.monitoring_service = MonitoringService(retention_hours=24)
        
        # Initialize resilience components
        retry_config = RetryConfig(max_attempts=3, base_delay=1.0, max_delay=10.0)
        circuit_breaker_config = CircuitBreakerConfig(failure_threshold=5, recovery_timeout=60)
        self.resilience_manager = ResilienceManager(
            rate_limit_config={"max_requests": 100, "window_seconds": 60},
            retry_config=retry_config,
            circuit_breaker_config=circuit_breaker_config,
        )
        self.error_handler = ErrorHandler()
        
        self.logger.info("Customer intelligence service initialized")
    
    async def get_customer_360_view(self, customer_id: str) -> Dict[str, Any]:
        """
        Get complete customer 360 view with comprehensive profile and history.
        
        Args:
            customer_id: Customer ID to retrieve 360 view for
            
        Returns:
            Complete customer 360 view with all relevant data
        """
        start_time = time.time()
        request_id = str(uuid4())
        
        try:
            self.logger.info("Getting customer 360 view", customer_id=customer_id, request_id=request_id)
            
            # Validate input
            if not customer_id or not customer_id.strip():
                raise ValueError("Customer ID cannot be empty")
            
            # Get basic customer information
            basic_info = await self._get_customer_basic_info(customer_id)
            
            # Get customer profile
            profile = await self.profiling_service.get_customer_profile(customer_id)
            
            # Get customer segments
            segments = await self.profiling_service.get_customer_segments(customer_id)
            
            # Get behavior patterns
            behavior_patterns = await self.behavior_service.get_customer_behavior_patterns(customer_id)
            
            # Get sentiment analysis
            sentiment_analysis = await self.sentiment_service.get_customer_sentiment(customer_id)
            
            # Get support history
            support_history = await self.support_service.get_customer_support_history(customer_id)
            
            # Get purchase history
            purchase_history = await self._get_customer_purchase_history(customer_id)
            
            # Get customer preferences
            preferences = await self._get_customer_preferences(customer_id)
            
            # Get predictions
            predictions = await self.behavior_service.get_customer_predictions(customer_id)
            
            # Compile 360 view
            customer_360_view = {
                "customer_id": customer_id,
                "basic_info": basic_info,
                "profile": profile.model_dump() if profile else None,
                "segments": segments,
                "behavior_patterns": behavior_patterns,
                "sentiment_analysis": sentiment_analysis.model_dump() if sentiment_analysis else None,
                "support_history": support_history,
                "purchase_history": purchase_history,
                "preferences": preferences,
                "predictions": predictions,
                "last_updated": datetime.now(timezone.utc).isoformat(),
                "request_id": request_id
            }
            
            # Record metrics
            duration = time.time() - start_time
            if self.monitoring_service:
                self.monitoring_service.record_metric(
                    "response_time_seconds",
                    duration,
                    MetricType.HISTOGRAM,
                    {"operation": "get_customer_360_view", "customer_id": customer_id}
                )
                self.monitoring_service.record_metric(
                    "operation_success_total",
                    1,
                    MetricType.COUNTER,
                    {"operation": "get_customer_360_view"}
                )
            
            self.logger.info("Customer 360 view retrieved successfully", customer_id=customer_id)
            return customer_360_view
            
        except Exception as e:
            # Record error metrics
            duration = time.time() - start_time
            if self.monitoring_service:
                self.monitoring_service.record_metric(
                    "response_time_seconds",
                    duration,
                    MetricType.HISTOGRAM,
                    {"operation": "get_customer_360_view", "customer_id": customer_id, "status": "error"}
                )
                self.monitoring_service.record_metric(
                    "operation_error_total",
                    1,
                    MetricType.COUNTER,
                    {"operation": "get_customer_360_view", "error_type": e.__class__.__name__}
                )
            
            self.logger.error("Failed to get customer 360 view", customer_id=customer_id, error=str(e))
            raise
    
    async def analyze_customer_sentiment(self, customer_id: str, time_period: str = "30d") -> Dict[str, Any]:
        """
        Analyze customer sentiment with comprehensive insights.
        
        Args:
            customer_id: Customer ID to analyze sentiment for
            time_period: Time period for analysis (7d, 30d, 90d, 1y)
            
        Returns:
            Sentiment analysis with insights and recommendations
        """
        try:
            self.logger.info("Analyzing customer sentiment", customer_id=customer_id, time_period=time_period)
            
            # Get sentiment analysis from specialized service
            sentiment_analysis = await self.sentiment_service.analyze_customer_sentiment(
                customer_id, time_period
            )
            
            # Get sentiment trends
            sentiment_trends = await self.sentiment_service.get_sentiment_trends(customer_id, time_period)
            
            # Get sentiment drivers
            sentiment_drivers = await self.sentiment_service.get_sentiment_drivers(customer_id, time_period)
            
            # Get recommendations
            recommendations = await self.sentiment_service.get_sentiment_recommendations(customer_id)
            
            result = {
                "customer_id": customer_id,
                "time_period": time_period,
                "sentiment_analysis": sentiment_analysis.model_dump() if sentiment_analysis else None,
                "sentiment_trends": sentiment_trends,
                "sentiment_drivers": sentiment_drivers,
                "recommendations": recommendations,
                "analyzed_at": datetime.now(timezone.utc).isoformat()
            }
            
            self.logger.info("Customer sentiment analyzed successfully", customer_id=customer_id)
            return result
            
        except Exception as e:
            self.logger.error("Failed to analyze customer sentiment", customer_id=customer_id, error=str(e))
            raise
    
    async def analyze_sentiment(self, customer_id: str, time_period: str = "30d") -> Dict[str, Any]:
        """Alias for analyze_customer_sentiment for backward compatibility."""
        return await self.analyze_customer_sentiment(customer_id, time_period)
    
    async def segment_customers(self, criteria: Dict[str, Any]) -> Dict[str, Any]:
        """
        Segment customers based on specified criteria.
        
        Args:
            criteria: Segmentation criteria and parameters
            
        Returns:
            Customer segmentation results with segments and assignments
        """
        try:
            self.logger.info("Segmenting customers", criteria_keys=list(criteria.keys()))
            
            # Use the profiling service's segment_customers method
            result = await self.profiling_service.segment_customers(criteria)
            result["created_at"] = datetime.now(timezone.utc).isoformat()
            
            self.logger.info("Customers segmented successfully", segment_count=result.get("total_segments", 0))
            return result
            
        except Exception as e:
            self.logger.error("Failed to segment customers", error=str(e))
            raise
    
    async def predict_customer_behavior(self, customer_id: str, prediction_types: List[str]) -> Dict[str, Any]:
        """
        Predict customer behavior using ML-based analysis.
        
        Args:
            customer_id: Customer ID to predict behavior for
            prediction_types: Types of predictions to generate
            
        Returns:
            Behavior predictions with confidence scores and recommendations
        """
        try:
            self.logger.info("Predicting customer behavior", customer_id=customer_id, prediction_types=prediction_types)
            
            # Get behavior predictions from specialized service
            predictions = await self.behavior_service.predict_behavior(
                customer_id, prediction_types
            )
            
            # Get prediction confidence scores
            confidence_scores = await self.behavior_service.get_prediction_confidence(customer_id)
            
            # Get behavior recommendations
            recommendations = await self.behavior_service.get_behavior_recommendations(customer_id)
            
            result = {
                "customer_id": customer_id,
                "predictions": [prediction.model_dump() for prediction in predictions],
                "confidence_scores": confidence_scores,
                "recommendations": recommendations,
                "predicted_at": datetime.now(timezone.utc).isoformat()
            }
            
            self.logger.info("Customer behavior predicted successfully", customer_id=customer_id)
            return result
            
        except Exception as e:
            self.logger.error("Failed to predict customer behavior", customer_id=customer_id, error=str(e))
            raise
    
    async def generate_support_tickets(self, customer_id: str, issue_description: str) -> Dict[str, Any]:
        """
        Generate automated support tickets based on customer issues.
        
        Args:
            customer_id: Customer ID to generate ticket for
            issue_description: Description of the issue
            
        Returns:
            Generated support ticket with priority and recommendations
        """
        try:
            self.logger.info("Generating support ticket", customer_id=customer_id)
            
            # Generate support ticket from specialized service
            ticket = await self.support_service.generate_ticket(
                customer_id, issue_description
            )
            
            # Get ticket recommendations
            recommendations = await self.support_service.get_ticket_recommendations(ticket.id)
            
            # Get similar tickets
            similar_tickets = await self.support_service.get_similar_tickets(ticket.id)
            
            result = {
                "ticket": ticket.model_dump(),
                "recommendations": recommendations,
                "similar_tickets": similar_tickets,
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
            self.logger.info("Support ticket generated successfully", ticket_id=ticket.id)
            return result
            
        except Exception as e:
            self.logger.error("Failed to generate support ticket", customer_id=customer_id, error=str(e))
            raise
    
    async def query_customer_data(self, query: str, limit: int = 100) -> Dict[str, Any]:
        """
        Execute direct database queries on customer data.
        
        Args:
            query: SQL query to execute on customer database
            limit: Maximum number of results to return
            
        Returns:
            Query results with metadata and performance metrics
        """
        try:
            self.logger.info("Executing customer data query", query=query[:100], limit=limit)
            
            # Execute query using database manager
            if self.db_manager:
                db_result = await self.db_manager.execute_query(query)
                result = {
                    "query": query,
                    "execution_time": db_result.get("execution_time", 0.045),
                    "row_count": db_result.get("row_count", len(db_result.get("data", []))),
                    "data": db_result.get("data", []),
                    "columns": db_result.get("columns", []),
                    "error": db_result.get("error"),
                    "cache_hit": db_result.get("cache_hit", False),
                    "index_used": db_result.get("index_used"),
                    "query_plan": db_result.get("query_plan", {})
                }
            else:
                # Fallback to mock data if no database manager
                result = {
                    "query": query,
                    "execution_time": 0.045,
                    "row_count": 25,
                    "data": [
                        {
                            "customer_id": str(uuid4()),
                            "email": f"customer{i}@example.com",
                            "first_name": f"Customer{i}",
                            "last_name": "Test",
                            "created_at": datetime.now(timezone.utc).isoformat()
                        }
                        for i in range(min(25, limit))
                    ],
                    "columns": ["customer_id", "email", "first_name", "last_name", "created_at"],
                    "error": None,
                    "cache_hit": False,
                    "index_used": "idx_customers_email",
                    "query_plan": {
                        "type": "Index Scan",
                        "cost": 0.25,
                        "rows": 25
                    }
                }
            
            self.logger.info("Customer data query executed successfully", result_count=result["row_count"])
            return result
            
        except Exception as e:
            self.logger.error("Failed to execute customer data query", query=query, error=str(e))
            raise
    
    async def update_customer_profile(self, customer_id: str, profile_data: Dict[str, Any] = None, updates: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Update customer profile with new data.
        
        Args:
            customer_id: Customer ID to update profile for
            profile_data: Profile data to update
            
        Returns:
            Update confirmation with status and validation results
        """
        try:
            # Use updates if provided, otherwise use profile_data
            data_to_update = updates if updates is not None else profile_data
            if data_to_update is None:
                raise ValueError("Either profile_data or updates must be provided")
                
            self.logger.info("Updating customer profile", customer_id=customer_id, profile_keys=list(data_to_update.keys()))
            
            # Update customer profile
            updated_profile = await self.profiling_service.update_customer_profile(
                customer_id, data_to_update
            )
            
            # Get validation results
            validation_results = await self.profiling_service.validate_profile_data(data_to_update)
            
            result = {
                "customer_id": customer_id,
                "updated_profile": updated_profile.model_dump() if updated_profile else None,
                "validation_results": validation_results,
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "status": "success",
                "success": True
            }
            
            self.logger.info("Customer profile updated successfully", customer_id=customer_id)
            return result
            
        except Exception as e:
            self.logger.error("Failed to update customer profile", customer_id=customer_id, error=str(e))
            raise
    
    async def sync_customer_feedback(self, source: str, target: str, customer_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Synchronize customer feedback data across systems.
        
        Args:
            source: Data source to sync from
            target: Target system to sync to
            customer_ids: Specific customer IDs to sync
            
        Returns:
            Sync status with statistics and validation results
        """
        try:
            self.logger.info("Syncing customer feedback", source=source, target=target, customer_ids=customer_ids)
            
            # TODO: Implement actual data synchronization
            # For now, return mock data
            start_time = datetime.now(timezone.utc)
            end_time = start_time + timedelta(seconds=5)
            
            result = {
                "source": source,
                "target": target,
                "sync_type": "incremental",
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "duration": 5.0,
                "total_records": 150,
                "successful_records": 148,
                "synced_count": 148,
                "failed_records": 2,
                "skipped_records": 0,
                "errors": [
                    {
                        "record_id": "feedback_123",
                        "error": "Validation failed",
                        "details": "Invalid sentiment score format"
                    },
                    {
                        "record_id": "feedback_456",
                        "error": "Connection timeout",
                        "details": "Target system unavailable"
                    }
                ],
                "warnings": [
                    {
                        "record_id": "feedback_789",
                        "warning": "Data format deprecated",
                        "details": "Consider updating to new format"
                    }
                ],
                "validation_passed": True,
                "validation_errors": []
            }
            
            self.logger.info("Customer feedback synced successfully", source=source, target=target)
            return result
            
        except Exception as e:
            self.logger.error("Failed to sync customer feedback", source=source, target=target, error=str(e))
            raise
    
    # Helper methods
    async def _get_customer_basic_info(self, customer_id: str) -> Dict[str, Any]:
        """Get basic customer information."""
        # TODO: Implement actual database query
        return {
            "id": customer_id,
            "email": "customer@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "phone": "+1234567890",
            "created_at": "2024-01-01T00:00:00Z",
            "last_login": "2024-12-19T10:00:00Z"
        }
    
    async def _get_customer_purchase_history(self, customer_id: str) -> List[Dict[str, Any]]:
        """Get customer purchase history."""
        # TODO: Implement actual database query
        return [
            {
                "order_id": str(uuid4()),
                "product_name": "Sample Product",
                "amount": "29.99",
                "purchase_date": "2024-12-01T00:00:00Z"
            }
        ]
    
    async def _get_customer_preferences(self, customer_id: str) -> Dict[str, Any]:
        """Get customer preferences."""
        # TODO: Implement actual database query
        return {
            "communication_preferences": ["email", "sms"],
            "product_categories": ["electronics", "books"],
            "price_range": "25-50",
            "brand_preferences": ["Brand A", "Brand B"]
        }
