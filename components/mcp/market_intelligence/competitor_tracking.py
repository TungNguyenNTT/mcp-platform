"""
Competitor Tracking Component

Implements competitor monitoring, analysis, and alerting for market intelligence.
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
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from .models import Competitor, CompetitorTrackingRequest, CompetitorTrackingResponse
from .database import CompetitorDataAccess, AnalyticsDataAccess

logger = structlog.get_logger(__name__)


class CompetitorTrackingService:
    """Service for competitor tracking and analysis."""
    
    def __init__(self, competitor_data_access: CompetitorDataAccess, analytics_data_access: AnalyticsDataAccess):
        self.competitor_data_access = competitor_data_access
        self.analytics_data_access = analytics_data_access
        self.logger = logger.bind(component="competitor_tracking")
        self.ml_models = {}
        self.scalers = {}
        self._initialize_ml_models()
    
    def _initialize_ml_models(self):
        """Initialize ML models for competitor analysis."""
        try:
            # Competitor clustering model
            self.ml_models['competitor_clustering'] = KMeans(
                n_clusters=5,
                random_state=42,
                n_init=10
            )
            
            # Market share prediction model
            self.ml_models['market_share_prediction'] = KMeans(
                n_clusters=3,
                random_state=42,
                n_init=10
            )
            
            # Initialize scalers
            self.scalers['competitor_features'] = StandardScaler()
            self.scalers['market_share_features'] = StandardScaler()
            
            self.logger.info("ML models initialized for competitor tracking")
            
        except Exception as e:
            self.logger.error("Failed to initialize ML models", error=str(e))
    
    async def track_competitors(self, request: CompetitorTrackingRequest) -> CompetitorTrackingResponse:
        """Track competitors based on the request."""
        try:
            self.logger.info("Starting competitor tracking", industry=request.industry, time_period=request.time_period)
            
            # Get competitors to track
            competitors = await self._get_competitors_to_track(request)
            
            # Collect tracking data
            tracking_data = await self._collect_tracking_data(competitors, request)
            
            # Analyze competitor performance
            performance_metrics = await self._analyze_competitor_performance(competitors, tracking_data)
            
            # Generate alerts if requested
            alerts = []
            if request.include_alerts:
                alerts = await self._generate_competitor_alerts(competitors, tracking_data, performance_metrics)
            
            response = CompetitorTrackingResponse(
                competitors=competitors,
                tracking_data=tracking_data,
                alerts=alerts,
                performance_metrics=performance_metrics
            )
            
            self.logger.info("Competitor tracking completed", competitor_count=len(competitors))
            return response
            
        except Exception as e:
            self.logger.error("Failed to track competitors", error=str(e))
            raise
    
    async def _get_competitors_to_track(self, request: CompetitorTrackingRequest) -> List[Competitor]:
        """Get competitors to track based on request criteria."""
        try:
            if request.competitor_ids:
                # Track specific competitors
                competitors = []
                for competitor_id in request.competitor_ids:
                    # In a real implementation, you would fetch by ID
                    # For now, we'll create mock competitors
                    competitor = Competitor(
                        id=UUID(competitor_id),
                        name=f"Competitor {competitor_id}",
                        domain=f"competitor{competitor_id}.com",
                        industry=request.industry or "general",
                        market_share=Decimal(np.random.uniform(1, 20))
                    )
                    competitors.append(competitor)
            elif request.industry:
                # Track competitors in specific industry
                competitors = await self.competitor_data_access.get_competitors_by_industry(request.industry)
            else:
                # Track all competitors
                competitors = await self.competitor_data_access.get_competitors_by_industry("general")
            
            return competitors
            
        except Exception as e:
            self.logger.error("Failed to get competitors to track", error=str(e))
            raise
    
    async def _collect_tracking_data(
        self, 
        competitors: List[Competitor], 
        request: CompetitorTrackingRequest
    ) -> Dict[str, Any]:
        """Collect tracking data for competitors."""
        try:
            tracking_data = {
                "competitors": {},
                "market_overview": {},
                "time_period": request.time_period,
                "tracking_metrics": request.tracking_metrics,
                "collection_timestamp": datetime.utcnow().isoformat()
            }
            
            for competitor in competitors:
                competitor_data = {
                    "id": str(competitor.id),
                    "name": competitor.name,
                    "domain": competitor.domain,
                    "industry": competitor.industry,
                    "market_share": float(competitor.market_share) if competitor.market_share else 0.0,
                    "metrics": {}
                }
                
                # Collect metrics for each competitor
                for metric in request.tracking_metrics:
                    if metric == "price":
                        competitor_data["metrics"]["price"] = await self._collect_price_data(competitor)
                    elif metric == "product_count":
                        competitor_data["metrics"]["product_count"] = await self._collect_product_count_data(competitor)
                    elif metric == "market_share":
                        competitor_data["metrics"]["market_share"] = await self._collect_market_share_data(competitor)
                    elif metric == "revenue":
                        competitor_data["metrics"]["revenue"] = await self._collect_revenue_data(competitor)
                    elif metric == "social_media":
                        competitor_data["metrics"]["social_media"] = await self._collect_social_media_data(competitor)
                
                tracking_data["competitors"][str(competitor.id)] = competitor_data
            
            # Calculate market overview
            tracking_data["market_overview"] = await self._calculate_market_overview(tracking_data["competitors"])
            
            return tracking_data
            
        except Exception as e:
            self.logger.error("Failed to collect tracking data", error=str(e))
            raise
    
    async def _collect_price_data(self, competitor: Competitor) -> Dict[str, Any]:
        """Collect price data for a competitor."""
        try:
            # Mock price data collection
            # In a real implementation, this would scrape competitor websites or use APIs
            base_price = np.random.uniform(10, 1000)
            price_change = np.random.uniform(-0.2, 0.2)
            
            return {
                "current_price": base_price,
                "price_change_percent": price_change * 100,
                "price_trend": "increasing" if price_change > 0 else "decreasing",
                "last_updated": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error("Failed to collect price data", competitor_id=str(competitor.id), error=str(e))
            return {"error": "Failed to collect price data"}
    
    async def _collect_product_count_data(self, competitor: Competitor) -> Dict[str, Any]:
        """Collect product count data for a competitor."""
        try:
            # Mock product count data
            product_count = np.random.randint(50, 5000)
            product_change = np.random.randint(-50, 100)
            
            return {
                "total_products": product_count,
                "product_change": product_change,
                "product_trend": "growing" if product_change > 0 else "declining",
                "last_updated": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error("Failed to collect product count data", competitor_id=str(competitor.id), error=str(e))
            return {"error": "Failed to collect product count data"}
    
    async def _collect_market_share_data(self, competitor: Competitor) -> Dict[str, Any]:
        """Collect market share data for a competitor."""
        try:
            # Mock market share data
            current_share = float(competitor.market_share) if competitor.market_share else np.random.uniform(1, 20)
            share_change = np.random.uniform(-2, 2)
            
            return {
                "current_market_share": current_share,
                "market_share_change": share_change,
                "market_position": self._determine_market_position(current_share),
                "last_updated": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error("Failed to collect market share data", competitor_id=str(competitor.id), error=str(e))
            return {"error": "Failed to collect market share data"}
    
    async def _collect_revenue_data(self, competitor: Competitor) -> Dict[str, Any]:
        """Collect revenue data for a competitor."""
        try:
            # Mock revenue data
            base_revenue = np.random.uniform(1000000, 100000000)
            revenue_growth = np.random.uniform(-0.1, 0.3)
            
            return {
                "estimated_revenue": base_revenue,
                "revenue_growth_percent": revenue_growth * 100,
                "revenue_trend": "growing" if revenue_growth > 0 else "declining",
                "last_updated": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error("Failed to collect revenue data", competitor_id=str(competitor.id), error=str(e))
            return {"error": "Failed to collect revenue data"}
    
    async def _collect_social_media_data(self, competitor: Competitor) -> Dict[str, Any]:
        """Collect social media data for a competitor."""
        try:
            # Mock social media data
            followers = np.random.randint(1000, 1000000)
            engagement_rate = np.random.uniform(0.01, 0.1)
            
            return {
                "total_followers": followers,
                "engagement_rate": engagement_rate,
                "social_media_presence": "strong" if followers > 100000 else "moderate",
                "last_updated": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error("Failed to collect social media data", competitor_id=str(competitor.id), error=str(e))
            return {"error": "Failed to collect social media data"}
    
    def _determine_market_position(self, market_share: float) -> str:
        """Determine market position based on market share."""
        if market_share >= 20:
            return "leader"
        elif market_share >= 10:
            return "strong"
        elif market_share >= 5:
            return "moderate"
        else:
            return "niche"
    
    async def _calculate_market_overview(self, competitors_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate market overview from competitor data."""
        try:
            if not competitors_data:
                return {"total_competitors": 0, "market_insights": []}
            
            total_competitors = len(competitors_data)
            total_market_share = sum(
                comp_data.get("market_share", 0) 
                for comp_data in competitors_data.values()
            )
            
            # Calculate market concentration
            market_shares = [
                comp_data.get("market_share", 0) 
                for comp_data in competitors_data.values()
            ]
            market_concentration = self._calculate_herfindahl_index(market_shares)
            
            # Identify market leaders
            market_leaders = [
                comp_data for comp_data in competitors_data.values()
                if comp_data.get("market_share", 0) >= 10
            ]
            
            return {
                "total_competitors": total_competitors,
                "total_market_share": total_market_share,
                "market_concentration": market_concentration,
                "market_leaders_count": len(market_leaders),
                "average_market_share": total_market_share / total_competitors if total_competitors > 0 else 0,
                "market_insights": [
                    f"Market is {'highly concentrated' if market_concentration > 0.25 else 'moderately concentrated'}",
                    f"{len(market_leaders)} competitors hold significant market share (≥10%)"
                ]
            }
            
        except Exception as e:
            self.logger.error("Failed to calculate market overview", error=str(e))
            return {"total_competitors": 0, "market_insights": []}
    
    def _calculate_herfindahl_index(self, market_shares: List[float]) -> float:
        """Calculate Herfindahl-Hirschman Index for market concentration."""
        try:
            if not market_shares:
                return 0.0
            
            # Convert to proportions
            total_share = sum(market_shares)
            if total_share == 0:
                return 0.0
            
            proportions = [share / total_share for share in market_shares]
            return sum(proportion ** 2 for proportion in proportions)
            
        except Exception as e:
            self.logger.error("Failed to calculate Herfindahl index", error=str(e))
            return 0.0
    
    async def _analyze_competitor_performance(
        self, 
        competitors: List[Competitor], 
        tracking_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze competitor performance and generate insights."""
        try:
            performance_metrics = {
                "analysis_timestamp": datetime.utcnow().isoformat(),
                "competitor_rankings": {},
                "performance_insights": [],
                "market_dynamics": {}
            }
            
            # Rank competitors by market share
            competitor_rankings = []
            for competitor in competitors:
                comp_data = tracking_data["competitors"].get(str(competitor.id), {})
                market_share = comp_data.get("market_share", 0)
                competitor_rankings.append({
                    "competitor_id": str(competitor.id),
                    "name": competitor.name,
                    "market_share": market_share,
                    "market_position": self._determine_market_position(market_share)
                })
            
            # Sort by market share
            competitor_rankings.sort(key=lambda x: x["market_share"], reverse=True)
            performance_metrics["competitor_rankings"] = competitor_rankings
            
            # Generate performance insights
            performance_metrics["performance_insights"] = await self._generate_performance_insights(
                competitors, tracking_data, competitor_rankings
            )
            
            # Analyze market dynamics
            performance_metrics["market_dynamics"] = await self._analyze_market_dynamics(
                tracking_data, competitor_rankings
            )
            
            return performance_metrics
            
        except Exception as e:
            self.logger.error("Failed to analyze competitor performance", error=str(e))
            raise
    
    async def _generate_performance_insights(
        self, 
        competitors: List[Competitor], 
        tracking_data: Dict[str, Any], 
        rankings: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate performance insights from competitor data."""
        insights = []
        
        try:
            if not rankings:
                return insights
            
            # Market leader analysis
            leader = rankings[0]
            insights.append({
                "type": "market_leader",
                "title": "Market Leader Analysis",
                "description": f"'{leader['name']}' leads the market with {leader['market_share']:.1f}% market share",
                "priority": "high"
            })
            
            # Market share distribution
            total_share = sum(ranking["market_share"] for ranking in rankings)
            if total_share > 0:
                leader_share_pct = (leader["market_share"] / total_share) * 100
                insights.append({
                    "type": "market_concentration",
                    "title": "Market Concentration",
                    "description": f"Top competitor holds {leader_share_pct:.1f}% of total tracked market share",
                    "priority": "medium"
                })
            
            # Growth analysis
            growing_competitors = []
            for comp_data in tracking_data["competitors"].values():
                if "revenue" in comp_data.get("metrics", {}):
                    revenue_data = comp_data["metrics"]["revenue"]
                    if revenue_data.get("revenue_trend") == "growing":
                        growing_competitors.append(comp_data["name"])
            
            if growing_competitors:
                insights.append({
                    "type": "growth_analysis",
                    "title": "Growing Competitors",
                    "description": f"{len(growing_competitors)} competitors show positive revenue growth",
                    "priority": "high"
                })
            
            return insights
            
        except Exception as e:
            self.logger.error("Failed to generate performance insights", error=str(e))
            return []
    
    async def _analyze_market_dynamics(
        self, 
        tracking_data: Dict[str, Any], 
        rankings: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze market dynamics and trends."""
        try:
            dynamics = {
                "market_stability": "stable",
                "competitive_intensity": "moderate",
                "key_trends": []
            }
            
            # Analyze price trends
            price_trends = []
            for comp_data in tracking_data["competitors"].values():
                if "price" in comp_data.get("metrics", {}):
                    price_data = comp_data["metrics"]["price"]
                    price_trends.append(price_data.get("price_trend", "stable"))
            
            if price_trends:
                increasing_prices = price_trends.count("increasing")
                decreasing_prices = price_trends.count("decreasing")
                
                if increasing_prices > decreasing_prices:
                    dynamics["key_trends"].append("Overall price increases in the market")
                elif decreasing_prices > increasing_prices:
                    dynamics["key_trends"].append("Overall price decreases in the market")
            
            # Analyze market share changes
            market_share_changes = []
            for comp_data in tracking_data["competitors"].values():
                if "market_share" in comp_data.get("metrics", {}):
                    share_data = comp_data["metrics"]["market_share"]
                    change = share_data.get("market_share_change", 0)
                    market_share_changes.append(change)
            
            if market_share_changes:
                avg_change = sum(market_share_changes) / len(market_share_changes)
                if abs(avg_change) > 1:
                    dynamics["market_stability"] = "volatile"
                    dynamics["key_trends"].append(f"Significant market share changes (avg: {avg_change:.1f}%)")
            
            return dynamics
            
        except Exception as e:
            self.logger.error("Failed to analyze market dynamics", error=str(e))
            return {"market_stability": "unknown", "competitive_intensity": "unknown", "key_trends": []}
    
    async def _generate_competitor_alerts(
        self, 
        competitors: List[Competitor], 
        tracking_data: Dict[str, Any], 
        performance_metrics: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate competitor alerts based on tracking data."""
        alerts = []
        
        try:
            for competitor in competitors:
                comp_data = tracking_data["competitors"].get(str(competitor.id), {})
                metrics = comp_data.get("metrics", {})
                
                # Price change alerts
                if "price" in metrics:
                    price_data = metrics["price"]
                    price_change = price_data.get("price_change_percent", 0)
                    if abs(price_change) > 10:  # Significant price change
                        alerts.append({
                            "competitor_id": str(competitor.id),
                            "competitor_name": competitor.name,
                            "alert_type": "price_change",
                            "severity": "high" if abs(price_change) > 20 else "medium",
                            "message": f"Significant price {'increase' if price_change > 0 else 'decrease'} of {abs(price_change):.1f}%",
                            "timestamp": datetime.utcnow().isoformat()
                        })
                
                # Market share change alerts
                if "market_share" in metrics:
                    share_data = metrics["market_share"]
                    share_change = share_data.get("market_share_change", 0)
                    if abs(share_change) > 2:  # Significant market share change
                        alerts.append({
                            "competitor_id": str(competitor.id),
                            "competitor_name": competitor.name,
                            "alert_type": "market_share_change",
                            "severity": "high" if abs(share_change) > 5 else "medium",
                            "message": f"Significant market share {'gain' if share_change > 0 else 'loss'} of {abs(share_change):.1f}%",
                            "timestamp": datetime.utcnow().isoformat()
                        })
                
                # Revenue growth alerts
                if "revenue" in metrics:
                    revenue_data = metrics["revenue"]
                    growth = revenue_data.get("revenue_growth_percent", 0)
                    if growth > 20:  # High revenue growth
                        alerts.append({
                            "competitor_id": str(competitor.id),
                            "competitor_name": competitor.name,
                            "alert_type": "revenue_growth",
                            "severity": "medium",
                            "message": f"High revenue growth of {growth:.1f}%",
                            "timestamp": datetime.utcnow().isoformat()
                        })
            
            return alerts
            
        except Exception as e:
            self.logger.error("Failed to generate competitor alerts", error=str(e))
            return []
