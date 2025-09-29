"""
Market Trend Analysis Component

Implements trend identification, analysis, and forecasting for market intelligence.
"""

import asyncio
import logging
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

import structlog
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

from .models import MarketTrend, TrendAnalysisRequest, TrendAnalysisResponse
from .database import MarketTrendDataAccess, AnalyticsDataAccess

logger = structlog.get_logger(__name__)


class TrendAnalysisService:
    """Service for market trend analysis and forecasting."""
    
    def __init__(self, trend_data_access: MarketTrendDataAccess, analytics_data_access: AnalyticsDataAccess):
        self.trend_data_access = trend_data_access
        self.analytics_data_access = analytics_data_access
        self.logger = logger.bind(component="trend_analysis")
        self.ml_models = {}
        self.scalers = {}
        self._initialize_ml_models()
    
    def _initialize_ml_models(self):
        """Initialize ML models for trend forecasting."""
        try:
            # Trend strength prediction model
            self.ml_models['trend_strength'] = RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                max_depth=10
            )
            
            # Market volume prediction model
            self.ml_models['market_volume'] = RandomForestRegressor(
                n_estimators=80,
                random_state=42,
                max_depth=8
            )
            
            # Initialize scalers
            self.scalers['trend_strength'] = StandardScaler()
            self.scalers['market_volume'] = StandardScaler()
            
            self.logger.info("ML models initialized for trend analysis")
            
        except Exception as e:
            self.logger.error("Failed to initialize ML models", error=str(e))
    
    async def analyze_trends(self, request: TrendAnalysisRequest) -> TrendAnalysisResponse:
        """Analyze market trends based on the request."""
        try:
            self.logger.info("Starting trend analysis", category=request.category, time_period=request.time_period)
            
            # Calculate date range
            end_date = date.today()
            start_date = self._calculate_start_date(end_date, request.time_period)
            
            # Get trend data
            trends = await self._get_trends_for_analysis(request.category, start_date, end_date)
            
            # Analyze trends
            trend_analysis = await self._analyze_trend_patterns(trends, request)
            
            # Generate forecast if requested
            forecast = None
            if request.include_forecast:
                forecast = await self._generate_trend_forecast(trends, request.forecast_periods)
            
            # Calculate confidence scores
            confidence_scores = await self._calculate_confidence_scores(trends, trend_analysis)
            
            # Filter trends by confidence threshold
            filtered_trends = [
                trend for trend in trends 
                if confidence_scores.get(str(trend.id), 0) >= request.confidence_threshold
            ]
            
            response = TrendAnalysisResponse(
                trends=filtered_trends,
                summary=trend_analysis,
                forecast=forecast,
                confidence_scores=confidence_scores
            )
            
            self.logger.info("Trend analysis completed", trend_count=len(filtered_trends))
            return response
            
        except Exception as e:
            self.logger.error("Failed to analyze trends", error=str(e))
            raise
    
    def _calculate_start_date(self, end_date: date, time_period: str) -> date:
        """Calculate start date based on time period."""
        period_mapping = {
            "7d": timedelta(days=7),
            "30d": timedelta(days=30),
            "90d": timedelta(days=90),
            "1y": timedelta(days=365)
        }
        
        delta = period_mapping.get(time_period, timedelta(days=30))
        return end_date - delta
    
    async def _get_trends_for_analysis(self, category: Optional[str], start_date: date, end_date: date) -> List[MarketTrend]:
        """Get trends for analysis period."""
        try:
            if category:
                trends = await self.trend_data_access.get_trends_by_category(category)
            else:
                trends = await self.trend_data_access.get_active_trends()
            
            # Filter by date range
            filtered_trends = [
                trend for trend in trends
                if trend.start_date <= end_date and (trend.end_date is None or trend.end_date >= start_date)
            ]
            
            return filtered_trends
            
        except Exception as e:
            self.logger.error("Failed to get trends for analysis", error=str(e))
            raise
    
    async def _analyze_trend_patterns(self, trends: List[MarketTrend], request: TrendAnalysisRequest) -> Dict[str, Any]:
        """Analyze trend patterns and generate insights."""
        try:
            if not trends:
                return {
                    "total_trends": 0,
                    "trend_types": {},
                    "categories": {},
                    "confidence_distribution": {},
                    "key_insights": []
                }
            
            # Analyze trend types
            trend_types = {}
            for trend in trends:
                trend_type = trend.trend_type
                trend_types[trend_type] = trend_types.get(trend_type, 0) + 1
            
            # Analyze categories
            categories = {}
            for trend in trends:
                category = trend.category
                categories[category] = categories.get(category, 0) + 1
            
            # Analyze confidence distribution
            confidence_scores = [float(trend.confidence_score) for trend in trends if trend.confidence_score]
            confidence_distribution = {
                "high": len([c for c in confidence_scores if c >= 0.8]),
                "medium": len([c for c in confidence_scores if 0.5 <= c < 0.8]),
                "low": len([c for c in confidence_scores if c < 0.5])
            }
            
            # Generate key insights
            key_insights = await self._generate_trend_insights(trends, trend_types, categories)
            
            return {
                "total_trends": len(trends),
                "trend_types": trend_types,
                "categories": categories,
                "confidence_distribution": confidence_distribution,
                "key_insights": key_insights,
                "analysis_period": {
                    "start_date": request.time_period,
                    "trends_analyzed": len(trends)
                }
            }
            
        except Exception as e:
            self.logger.error("Failed to analyze trend patterns", error=str(e))
            raise
    
    async def _generate_trend_insights(
        self, 
        trends: List[MarketTrend], 
        trend_types: Dict[str, int], 
        categories: Dict[str, int]
    ) -> List[Dict[str, Any]]:
        """Generate key insights from trend analysis."""
        insights = []
        
        try:
            # Most common trend type
            if trend_types:
                most_common_type = max(trend_types.items(), key=lambda x: x[1])
                insights.append({
                    "type": "trend_type_analysis",
                    "title": "Most Common Trend Type",
                    "description": f"'{most_common_type[0]}' trends are most prevalent with {most_common_type[1]} occurrences",
                    "priority": "high"
                })
            
            # Category analysis
            if categories:
                top_category = max(categories.items(), key=lambda x: x[1])
                insights.append({
                    "type": "category_analysis",
                    "title": "Top Trending Category",
                    "description": f"'{top_category[0]}' category shows the most activity with {top_category[1]} trends",
                    "priority": "medium"
                })
            
            # Confidence analysis
            high_confidence_trends = [t for t in trends if t.confidence_score and float(t.confidence_score) >= 0.8]
            if high_confidence_trends:
                insights.append({
                    "type": "confidence_analysis",
                    "title": "High Confidence Trends",
                    "description": f"{len(high_confidence_trends)} trends have high confidence scores (≥0.8)",
                    "priority": "high"
                })
            
            # Growth trend analysis
            growing_trends = [t for t in trends if t.trend_type == "growing"]
            if growing_trends:
                insights.append({
                    "type": "growth_analysis",
                    "title": "Growing Market Trends",
                    "description": f"{len(growing_trends)} trends show positive growth patterns",
                    "priority": "high"
                })
            
            return insights
            
        except Exception as e:
            self.logger.error("Failed to generate trend insights", error=str(e))
            return []
    
    async def _generate_trend_forecast(self, trends: List[MarketTrend], forecast_periods: int) -> Dict[str, Any]:
        """Generate trend forecast using ML models."""
        try:
            if not trends:
                return {"forecast": [], "model_performance": {}, "confidence": 0.0}
            
            # Prepare training data
            training_data = await self._prepare_forecast_training_data(trends)
            
            if len(training_data) < 10:  # Need minimum data for training
                return {"forecast": [], "model_performance": {}, "confidence": 0.0}
            
            # Train models
            model_performance = await self._train_forecast_models(training_data)
            
            # Generate forecast
            forecast = await self._predict_trend_forecast(trends, forecast_periods, training_data)
            
            return {
                "forecast": forecast,
                "model_performance": model_performance,
                "confidence": min(model_performance.get("trend_strength_r2", 0), model_performance.get("market_volume_r2", 0))
            }
            
        except Exception as e:
            self.logger.error("Failed to generate trend forecast", error=str(e))
            return {"forecast": [], "model_performance": {}, "confidence": 0.0}
    
    async def _prepare_forecast_training_data(self, trends: List[MarketTrend]) -> pd.DataFrame:
        """Prepare training data for forecast models."""
        try:
            data = []
            for trend in trends:
                if trend.confidence_score:
                    data.append({
                        "trend_id": str(trend.id),
                        "confidence_score": float(trend.confidence_score),
                        "trend_type_encoded": 1 if trend.trend_type == "growing" else 0,
                        "category_encoded": hash(trend.category) % 1000,  # Simple encoding
                        "days_active": (date.today() - trend.start_date).days,
                        "has_end_date": 1 if trend.end_date else 0
                    })
            
            return pd.DataFrame(data)
            
        except Exception as e:
            self.logger.error("Failed to prepare forecast training data", error=str(e))
            return pd.DataFrame()
    
    async def _train_forecast_models(self, training_data: pd.DataFrame) -> Dict[str, float]:
        """Train forecast models and return performance metrics."""
        try:
            if len(training_data) < 10:
                return {"trend_strength_r2": 0.0, "market_volume_r2": 0.0}
            
            # Prepare features and targets
            feature_columns = ["confidence_score", "trend_type_encoded", "category_encoded", "days_active", "has_end_date"]
            X = training_data[feature_columns]
            
            # Mock targets for demonstration (in real implementation, these would come from historical data)
            y_trend_strength = np.random.uniform(0.3, 1.0, len(training_data))
            y_market_volume = np.random.uniform(1000, 100000, len(training_data))
            
            # Split data
            X_train, X_test, y_train_strength, y_test_strength = train_test_split(
                X, y_trend_strength, test_size=0.2, random_state=42
            )
            _, _, y_train_volume, y_test_volume = train_test_split(
                X, y_market_volume, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.scalers['trend_strength'].fit_transform(X_train)
            X_test_scaled = self.scalers['trend_strength'].transform(X_test)
            
            # Train trend strength model
            self.ml_models['trend_strength'].fit(X_train_scaled, y_train_strength)
            y_pred_strength = self.ml_models['trend_strength'].predict(X_test_scaled)
            strength_r2 = r2_score(y_test_strength, y_pred_strength)
            
            # Train market volume model
            self.ml_models['market_volume'].fit(X_train_scaled, y_train_volume)
            y_pred_volume = self.ml_models['market_volume'].predict(X_test_scaled)
            volume_r2 = r2_score(y_test_volume, y_pred_volume)
            
            return {
                "trend_strength_r2": max(0, strength_r2),
                "market_volume_r2": max(0, volume_r2)
            }
            
        except Exception as e:
            self.logger.error("Failed to train forecast models", error=str(e))
            return {"trend_strength_r2": 0.0, "market_volume_r2": 0.0}
    
    async def _predict_trend_forecast(
        self, 
        trends: List[MarketTrend], 
        forecast_periods: int, 
        training_data: pd.DataFrame
    ) -> List[Dict[str, Any]]:
        """Generate trend forecast predictions."""
        try:
            forecast = []
            
            for trend in trends:
                if not trend.confidence_score:
                    continue
                
                # Prepare features for prediction
                features = np.array([[
                    float(trend.confidence_score),
                    1 if trend.trend_type == "growing" else 0,
                    hash(trend.category) % 1000,
                    (date.today() - trend.start_date).days,
                    1 if trend.end_date else 0
                ]])
                
                # Scale features
                features_scaled = self.scalers['trend_strength'].transform(features)
                
                # Predict trend strength
                predicted_strength = self.ml_models['trend_strength'].predict(features_scaled)[0]
                predicted_volume = self.ml_models['market_volume'].predict(features_scaled)[0]
                
                forecast.append({
                    "trend_id": str(trend.id),
                    "trend_name": trend.trend_name,
                    "category": trend.category,
                    "predicted_strength": float(predicted_strength),
                    "predicted_volume": float(predicted_volume),
                    "forecast_periods": forecast_periods,
                    "confidence": float(trend.confidence_score)
                })
            
            return forecast
            
        except Exception as e:
            self.logger.error("Failed to predict trend forecast", error=str(e))
            return []
    
    async def _calculate_confidence_scores(
        self, 
        trends: List[MarketTrend], 
        trend_analysis: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate confidence scores for trends."""
        try:
            confidence_scores = {}
            
            for trend in trends:
                if trend.confidence_score:
                    # Use existing confidence score
                    confidence_scores[str(trend.id)] = float(trend.confidence_score)
                else:
                    # Calculate confidence based on trend characteristics
                    base_confidence = 0.5
                    
                    # Adjust based on trend type
                    if trend.trend_type == "growing":
                        base_confidence += 0.2
                    elif trend.trend_type == "declining":
                        base_confidence -= 0.1
                    
                    # Adjust based on category prevalence
                    category_count = trend_analysis.get("categories", {}).get(trend.category, 1)
                    if category_count > 1:
                        base_confidence += 0.1
                    
                    confidence_scores[str(trend.id)] = max(0.1, min(1.0, base_confidence))
            
            return confidence_scores
            
        except Exception as e:
            self.logger.error("Failed to calculate confidence scores", error=str(e))
            return {}
