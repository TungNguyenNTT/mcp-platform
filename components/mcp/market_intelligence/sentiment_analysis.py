"""
Market Sentiment Analysis Component

Implements sentiment analysis and insights for market intelligence.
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
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from .models import MarketSentiment, SentimentAnalysisRequest, SentimentAnalysisResponse
from .database import AnalyticsDataAccess

logger = structlog.get_logger(__name__)


class SentimentAnalysisService:
    """Service for market sentiment analysis and insights."""
    
    def __init__(self, analytics_data_access: AnalyticsDataAccess):
        self.analytics_data_access = analytics_data_access
        self.logger = logger.bind(component="sentiment_analysis")
        self.vader_analyzer = SentimentIntensityAnalyzer()
    
    async def analyze_sentiment(self, request: SentimentAnalysisRequest) -> SentimentAnalysisResponse:
        """Analyze market sentiment based on the request."""
        try:
            self.logger.info("Starting sentiment analysis", category=request.category, 
                           time_period=request.time_period)
            
            # Collect sentiment data from various sources
            sentiment_data = await self._collect_sentiment_data(request)
            
            # Calculate overall sentiment
            overall_sentiment = await self._calculate_overall_sentiment(sentiment_data)
            
            # Analyze sentiment trends
            trend_analysis = await self._analyze_sentiment_trends(sentiment_data, request)
            
            # Generate key insights
            key_insights = await self._generate_sentiment_insights(sentiment_data, overall_sentiment)
            
            # Analyze data sources
            data_sources = await self._analyze_data_sources(sentiment_data)
            
            response = SentimentAnalysisResponse(
                sentiment_data=sentiment_data,
                overall_sentiment=overall_sentiment,
                trend_analysis=trend_analysis,
                key_insights=key_insights,
                data_sources=data_sources
            )
            
            self.logger.info("Sentiment analysis completed", data_points=len(sentiment_data))
            return response
            
        except Exception as e:
            self.logger.error("Failed to analyze sentiment", error=str(e))
            raise
    
    async def _collect_sentiment_data(self, request: SentimentAnalysisRequest) -> List[MarketSentiment]:
        """Collect sentiment data from various sources."""
        try:
            sentiment_data = []
            
            # Calculate date range
            end_date = date.today()
            start_date = self._calculate_start_date(end_date, request.time_period)
            
            # Collect data from each source
            for source in request.data_sources:
                source_data = await self._collect_source_sentiment_data(
                    source, request.category, start_date, end_date, request.geographic_filter
                )
                sentiment_data.extend(source_data)
            
            return sentiment_data
            
        except Exception as e:
            self.logger.error("Failed to collect sentiment data", error=str(e))
            return []
    
    def _calculate_start_date(self, end_date: date, time_period: str) -> date:
        """Calculate start date based on time period."""
        period_mapping = {
            "1d": timedelta(days=1),
            "7d": timedelta(days=7),
            "30d": timedelta(days=30),
            "90d": timedelta(days=90),
            "1y": timedelta(days=365)
        }
        
        delta = period_mapping.get(time_period, timedelta(days=7))
        return end_date - delta
    
    async def _collect_source_sentiment_data(
        self, 
        source: str, 
        category: str, 
        start_date: date, 
        end_date: date, 
        geographic_filter: Optional[str]
    ) -> List[MarketSentiment]:
        """Collect sentiment data from a specific source."""
        try:
            sentiment_data = []
            
            # Generate mock sentiment data based on source
            if source == "social_media":
                sentiment_data = await self._generate_social_media_sentiment(category, start_date, end_date, geographic_filter)
            elif source == "news":
                sentiment_data = await self._generate_news_sentiment(category, start_date, end_date, geographic_filter)
            elif source == "reviews":
                sentiment_data = await self._generate_review_sentiment(category, start_date, end_date, geographic_filter)
            elif source == "forums":
                sentiment_data = await self._generate_forum_sentiment(category, start_date, end_date, geographic_filter)
            
            return sentiment_data
            
        except Exception as e:
            self.logger.error("Failed to collect source sentiment data", source=source, error=str(e))
            return []
    
    async def _generate_social_media_sentiment(
        self, 
        category: str, 
        start_date: date, 
        end_date: date, 
        geographic_filter: Optional[str]
    ) -> List[MarketSentiment]:
        """Generate mock social media sentiment data."""
        try:
            sentiment_data = []
            current_date = start_date
            
            while current_date <= end_date:
                # Generate daily sentiment data
                mentions = np.random.randint(100, 1000)
                sentiment_score = np.random.uniform(-0.5, 0.5)
                
                # Calculate sentiment distribution
                positive_mentions = int(mentions * (0.3 + sentiment_score * 0.3))
                negative_mentions = int(mentions * (0.3 - sentiment_score * 0.3))
                neutral_mentions = mentions - positive_mentions - negative_mentions
                
                sentiment_label = self._classify_sentiment(sentiment_score)
                
                sentiment = MarketSentiment(
                    category=category,
                    sentiment_score=Decimal(str(sentiment_score)),
                    sentiment_label=sentiment_label,
                    mention_count=mentions,
                    positive_mentions=positive_mentions,
                    negative_mentions=negative_mentions,
                    neutral_mentions=neutral_mentions,
                    country=geographic_filter,
                    date=current_date
                )
                
                sentiment_data.append(sentiment)
                current_date += timedelta(days=1)
            
            return sentiment_data
            
        except Exception as e:
            self.logger.error("Failed to generate social media sentiment", error=str(e))
            return []
    
    async def _generate_news_sentiment(
        self, 
        category: str, 
        start_date: date, 
        end_date: date, 
        geographic_filter: Optional[str]
    ) -> List[MarketSentiment]:
        """Generate mock news sentiment data."""
        try:
            sentiment_data = []
            current_date = start_date
            
            while current_date <= end_date:
                # Generate daily news sentiment data
                mentions = np.random.randint(20, 200)
                sentiment_score = np.random.uniform(-0.3, 0.3)  # News tends to be more neutral
                
                positive_mentions = int(mentions * (0.4 + sentiment_score * 0.2))
                negative_mentions = int(mentions * (0.4 - sentiment_score * 0.2))
                neutral_mentions = mentions - positive_mentions - negative_mentions
                
                sentiment_label = self._classify_sentiment(sentiment_score)
                
                sentiment = MarketSentiment(
                    category=category,
                    sentiment_score=Decimal(str(sentiment_score)),
                    sentiment_label=sentiment_label,
                    mention_count=mentions,
                    positive_mentions=positive_mentions,
                    negative_mentions=negative_mentions,
                    neutral_mentions=neutral_mentions,
                    country=geographic_filter,
                    date=current_date
                )
                
                sentiment_data.append(sentiment)
                current_date += timedelta(days=1)
            
            return sentiment_data
            
        except Exception as e:
            self.logger.error("Failed to generate news sentiment", error=str(e))
            return []
    
    async def _generate_review_sentiment(
        self, 
        category: str, 
        start_date: date, 
        end_date: date, 
        geographic_filter: Optional[str]
    ) -> List[MarketSentiment]:
        """Generate mock review sentiment data."""
        try:
            sentiment_data = []
            current_date = start_date
            
            while current_date <= end_date:
                # Generate daily review sentiment data
                mentions = np.random.randint(50, 500)
                sentiment_score = np.random.uniform(-0.2, 0.4)  # Reviews tend to be more positive
                
                positive_mentions = int(mentions * (0.5 + sentiment_score * 0.2))
                negative_mentions = int(mentions * (0.3 - sentiment_score * 0.2))
                neutral_mentions = mentions - positive_mentions - negative_mentions
                
                sentiment_label = self._classify_sentiment(sentiment_score)
                
                sentiment = MarketSentiment(
                    category=category,
                    sentiment_score=Decimal(str(sentiment_score)),
                    sentiment_label=sentiment_label,
                    mention_count=mentions,
                    positive_mentions=positive_mentions,
                    negative_mentions=negative_mentions,
                    neutral_mentions=neutral_mentions,
                    country=geographic_filter,
                    date=current_date
                )
                
                sentiment_data.append(sentiment)
                current_date += timedelta(days=1)
            
            return sentiment_data
            
        except Exception as e:
            self.logger.error("Failed to generate review sentiment", error=str(e))
            return []
    
    async def _generate_forum_sentiment(
        self, 
        category: str, 
        start_date: date, 
        end_date: date, 
        geographic_filter: Optional[str]
    ) -> List[MarketSentiment]:
        """Generate mock forum sentiment data."""
        try:
            sentiment_data = []
            current_date = start_date
            
            while current_date <= end_date:
                # Generate daily forum sentiment data
                mentions = np.random.randint(30, 300)
                sentiment_score = np.random.uniform(-0.4, 0.2)  # Forums can be more critical
                
                positive_mentions = int(mentions * (0.35 + sentiment_score * 0.3))
                negative_mentions = int(mentions * (0.35 - sentiment_score * 0.3))
                neutral_mentions = mentions - positive_mentions - negative_mentions
                
                sentiment_label = self._classify_sentiment(sentiment_score)
                
                sentiment = MarketSentiment(
                    category=category,
                    sentiment_score=Decimal(str(sentiment_score)),
                    sentiment_label=sentiment_label,
                    mention_count=mentions,
                    positive_mentions=positive_mentions,
                    negative_mentions=negative_mentions,
                    neutral_mentions=neutral_mentions,
                    country=geographic_filter,
                    date=current_date
                )
                
                sentiment_data.append(sentiment)
                current_date += timedelta(days=1)
            
            return sentiment_data
            
        except Exception as e:
            self.logger.error("Failed to generate forum sentiment", error=str(e))
            return []
    
    def _classify_sentiment(self, sentiment_score: float) -> str:
        """Classify sentiment score into label."""
        if sentiment_score >= 0.1:
            return "positive"
        elif sentiment_score <= -0.1:
            return "negative"
        else:
            return "neutral"
    
    async def _calculate_overall_sentiment(self, sentiment_data: List[MarketSentiment]) -> Dict[str, Any]:
        """Calculate overall sentiment from all data points."""
        try:
            if not sentiment_data:
                return {
                    "overall_score": 0.0,
                    "overall_label": "neutral",
                    "confidence": 0.0,
                    "total_mentions": 0
                }
            
            # Calculate weighted average sentiment score
            total_mentions = sum(sentiment.mention_count for sentiment in sentiment_data)
            weighted_score = sum(
                float(sentiment.sentiment_score) * sentiment.mention_count 
                for sentiment in sentiment_data
            ) / total_mentions if total_mentions > 0 else 0.0
            
            # Calculate sentiment distribution
            total_positive = sum(sentiment.positive_mentions for sentiment in sentiment_data)
            total_negative = sum(sentiment.negative_mentions for sentiment in sentiment_data)
            total_neutral = sum(sentiment.neutral_mentions for sentiment in sentiment_data)
            
            # Calculate confidence based on data volume and consistency
            confidence = min(1.0, total_mentions / 1000)  # Higher confidence with more data
            
            return {
                "overall_score": weighted_score,
                "overall_label": self._classify_sentiment(weighted_score),
                "confidence": confidence,
                "total_mentions": total_mentions,
                "sentiment_distribution": {
                    "positive_percent": (total_positive / total_mentions) * 100 if total_mentions > 0 else 0,
                    "negative_percent": (total_negative / total_mentions) * 100 if total_mentions > 0 else 0,
                    "neutral_percent": (total_neutral / total_mentions) * 100 if total_mentions > 0 else 0
                }
            }
            
        except Exception as e:
            self.logger.error("Failed to calculate overall sentiment", error=str(e))
            return {"overall_score": 0.0, "overall_label": "neutral", "confidence": 0.0, "total_mentions": 0}
    
    async def _analyze_sentiment_trends(
        self, 
        sentiment_data: List[MarketSentiment], 
        request: SentimentAnalysisRequest
    ) -> Dict[str, Any]:
        """Analyze sentiment trends over time."""
        try:
            if not sentiment_data:
                return {"trend_direction": "stable", "volatility": "low", "key_events": []}
            
            # Sort data by date
            sorted_data = sorted(sentiment_data, key=lambda x: x.date)
            
            # Calculate trend direction
            if len(sorted_data) >= 2:
                first_half = sorted_data[:len(sorted_data)//2]
                second_half = sorted_data[len(sorted_data)//2:]
                
                first_avg = np.mean([float(s.sentiment_score) for s in first_half])
                second_avg = np.mean([float(s.sentiment_score) for s in second_half])
                
                if second_avg > first_avg + 0.1:
                    trend_direction = "improving"
                elif second_avg < first_avg - 0.1:
                    trend_direction = "declining"
                else:
                    trend_direction = "stable"
            else:
                trend_direction = "stable"
            
            # Calculate volatility
            scores = [float(s.sentiment_score) for s in sorted_data]
            volatility = np.std(scores) if len(scores) > 1 else 0
            
            volatility_level = "high" if volatility > 0.3 else "medium" if volatility > 0.15 else "low"
            
            # Identify key events (significant sentiment changes)
            key_events = await self._identify_sentiment_events(sorted_data)
            
            return {
                "trend_direction": trend_direction,
                "volatility": volatility_level,
                "volatility_score": volatility,
                "key_events": key_events,
                "trend_strength": abs(second_avg - first_avg) if len(sorted_data) >= 2 else 0
            }
            
        except Exception as e:
            self.logger.error("Failed to analyze sentiment trends", error=str(e))
            return {"trend_direction": "stable", "volatility": "low", "key_events": []}
    
    async def _identify_sentiment_events(self, sorted_data: List[MarketSentiment]) -> List[Dict[str, Any]]:
        """Identify significant sentiment events."""
        try:
            events = []
            
            if len(sorted_data) < 2:
                return events
            
            for i in range(1, len(sorted_data)):
                current = sorted_data[i]
                previous = sorted_data[i-1]
                
                score_change = float(current.sentiment_score) - float(previous.sentiment_score)
                
                # Identify significant changes
                if abs(score_change) > 0.3:  # Significant sentiment change
                    events.append({
                        "date": current.date.isoformat(),
                        "change_type": "positive" if score_change > 0 else "negative",
                        "magnitude": abs(score_change),
                        "description": f"Significant {'positive' if score_change > 0 else 'negative'} sentiment shift"
                    })
            
            return events
            
        except Exception as e:
            self.logger.error("Failed to identify sentiment events", error=str(e))
            return []
    
    async def _generate_sentiment_insights(
        self, 
        sentiment_data: List[MarketSentiment], 
        overall_sentiment: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate key insights from sentiment analysis."""
        try:
            insights = []
            
            if not sentiment_data:
                return insights
            
            # Overall sentiment insight
            overall_label = overall_sentiment.get("overall_label", "neutral")
            overall_score = overall_sentiment.get("overall_score", 0)
            
            if overall_label == "positive":
                insights.append({
                    "type": "overall_sentiment",
                    "title": "Positive Market Sentiment",
                    "description": f"Overall sentiment is positive with score {overall_score:.2f}",
                    "priority": "high"
                })
            elif overall_label == "negative":
                insights.append({
                    "type": "overall_sentiment",
                    "title": "Negative Market Sentiment",
                    "description": f"Overall sentiment is negative with score {overall_score:.2f}",
                    "priority": "high"
                })
            
            # Data volume insight
            total_mentions = overall_sentiment.get("total_mentions", 0)
            if total_mentions > 5000:
                insights.append({
                    "type": "data_volume",
                    "title": "High Data Volume",
                    "description": f"Analysis based on {total_mentions} mentions - high confidence",
                    "priority": "medium"
                })
            elif total_mentions < 1000:
                insights.append({
                    "type": "data_volume",
                    "title": "Limited Data Volume",
                    "description": f"Analysis based on {total_mentions} mentions - consider more data sources",
                    "priority": "medium"
                })
            
            # Sentiment distribution insight
            distribution = overall_sentiment.get("sentiment_distribution", {})
            positive_pct = distribution.get("positive_percent", 0)
            negative_pct = distribution.get("negative_percent", 0)
            
            if positive_pct > 60:
                insights.append({
                    "type": "sentiment_distribution",
                    "title": "Strong Positive Sentiment",
                    "description": f"{positive_pct:.1f}% of mentions are positive",
                    "priority": "high"
                })
            elif negative_pct > 60:
                insights.append({
                    "type": "sentiment_distribution",
                    "title": "Strong Negative Sentiment",
                    "description": f"{negative_pct:.1f}% of mentions are negative",
                    "priority": "high"
                })
            
            return insights
            
        except Exception as e:
            self.logger.error("Failed to generate sentiment insights", error=str(e))
            return []
    
    async def _analyze_data_sources(self, sentiment_data: List[MarketSentiment]) -> Dict[str, int]:
        """Analyze data sources and their contribution."""
        try:
            # In a real implementation, this would track the source of each sentiment data point
            # For now, we'll generate mock data source analysis
            sources = {
                "social_media": len([s for s in sentiment_data if s.mention_count > 200]),
                "news": len([s for s in sentiment_data if 50 <= s.mention_count <= 200]),
                "reviews": len([s for s in sentiment_data if 20 <= s.mention_count <= 100]),
                "forums": len([s for s in sentiment_data if s.mention_count < 50])
            }
            
            return sources
            
        except Exception as e:
            self.logger.error("Failed to analyze data sources", error=str(e))
            return {}
