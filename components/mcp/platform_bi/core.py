"""
Platform BI Core Service

This module contains the main business logic for the Platform BI MCP server,
including sales analytics, revenue optimization, customer analytics, and business intelligence.
"""

import asyncio
import logging
from datetime import datetime, date, timezone, timedelta
from decimal import Decimal
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from .models import (
    SalesTransaction,
    RevenueMetrics,
    CustomerAnalytics,
    BusinessPerformance,
    ROIAnalysis,
    MarketAnalysis,
    BusinessReport,
    SalesDashboardRequest,
    SalesDashboardResponse,
    RevenueAnalysisRequest,
    RevenueAnalysisResponse,
    CustomerAnalyticsRequest,
    CustomerAnalyticsResponse,
    ROIAnalysisRequest,
    ROIAnalysisResponse,
    BusinessReportRequest,
    BusinessReportResponse,
)

logger = logging.getLogger(__name__)


class PlatformBIService:
    """Platform BI Service for business intelligence and analytics."""
    
    def __init__(self):
        """Initialize the Platform BI service."""
        self.logger = logging.getLogger(__name__)
        self.ml_models = {}
        self.cache = {}
        self._initialize_ml_models()
    
    def _initialize_ml_models(self):
        """Initialize machine learning models."""
        try:
            # Revenue forecasting model
            self.ml_models['revenue_forecast'] = RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                max_depth=10
            )
            
            # Customer segmentation model
            self.ml_models['customer_segmentation'] = KMeans(
                n_clusters=5,
                random_state=42,
                n_init=10
            )
            
            # Churn prediction model
            self.ml_models['churn_prediction'] = RandomForestRegressor(
                n_estimators=50,
                random_state=42,
                max_depth=8
            )
            
            self.logger.info("ML models initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize ML models: {e}")
    
    # Sales Analytics Methods
    async def get_sales_dashboard(self, request: SalesDashboardRequest) -> SalesDashboardResponse:
        """Get comprehensive sales dashboard data."""
        try:
            self.logger.info(f"Generating sales dashboard for period {request.start_date} to {request.end_date}")
            
            # Mock data for demonstration - replace with actual database queries
            mock_data = self._generate_mock_sales_data(request)
            
            # Calculate metrics
            total_revenue = sum(t['revenue'] for t in mock_data['transactions'])
            total_transactions = len(mock_data['transactions'])
            average_transaction_value = total_revenue / total_transactions if total_transactions > 0 else Decimal('0')
            unique_customers = len(set(t['customer_id'] for t in mock_data['transactions']))
            unique_products = len(set(t['product_id'] for t in mock_data['transactions']))
            
            # Generate revenue trend
            revenue_trend = self._calculate_revenue_trend(mock_data['transactions'])
            
            # Get top products
            top_products = self._get_top_products(mock_data['transactions'])
            
            # Get customer segments
            customer_segments = self._get_customer_segments(mock_data['transactions'])
            
            return SalesDashboardResponse(
                total_revenue=total_revenue,
                total_transactions=total_transactions,
                average_transaction_value=average_transaction_value,
                unique_customers=unique_customers,
                unique_products=unique_products,
                revenue_trend=revenue_trend,
                top_products=top_products,
                customer_segments=customer_segments
            )
            
        except Exception as e:
            self.logger.error(f"Error generating sales dashboard: {e}")
            raise
    
    async def analyze_revenue_trends(self, request: RevenueAnalysisRequest) -> RevenueAnalysisResponse:
        """Analyze revenue trends and provide forecasting."""
        try:
            self.logger.info(f"Analyzing revenue trends for {request.analysis_type} analysis")
            
            # Mock data for demonstration
            mock_data = self._generate_mock_revenue_data(request)
            
            # Calculate current vs previous period
            current_revenue = mock_data['current_revenue']
            previous_revenue = mock_data['previous_revenue']
            growth_rate = ((current_revenue - previous_revenue) / previous_revenue * 100) if previous_revenue > 0 else Decimal('0')
            
            # Determine trend direction
            trend_direction = "up" if growth_rate > 0 else "down" if growth_rate < 0 else "stable"
            
            # Generate forecast if requested
            forecast_data = None
            if request.include_forecast:
                forecast_data = await self._generate_revenue_forecast(mock_data['historical_data'], request.forecast_periods)
            
            # Generate insights and recommendations
            insights = self._generate_revenue_insights(current_revenue, previous_revenue, growth_rate)
            recommendations = self._generate_revenue_recommendations(growth_rate, trend_direction)
            
            return RevenueAnalysisResponse(
                current_revenue=current_revenue,
                previous_period_revenue=previous_revenue,
                growth_rate=growth_rate,
                trend_direction=trend_direction,
                forecast_data=forecast_data,
                key_insights=insights,
                recommendations=recommendations
            )
            
        except Exception as e:
            self.logger.error(f"Error analyzing revenue trends: {e}")
            raise
    
    async def get_customer_analytics(self, request: CustomerAnalyticsRequest) -> CustomerAnalyticsResponse:
        """Get comprehensive customer analytics and insights."""
        try:
            self.logger.info(f"Generating customer analytics for {request.analysis_type} analysis")
            
            # Mock data for demonstration
            mock_data = self._generate_mock_customer_data(request)
            
            # Calculate metrics
            customer_count = len(mock_data['customers'])
            total_lifetime_value = sum(c['lifetime_value'] for c in mock_data['customers'])
            average_lifetime_value = total_lifetime_value / customer_count if customer_count > 0 else Decimal('0')
            
            # Calculate churn and retention rates
            churn_rate = self._calculate_churn_rate(mock_data['customers'])
            retention_rate = 1 - churn_rate
            
            # Get segment breakdown
            segment_breakdown = self._get_customer_segment_breakdown(mock_data['customers'])
            
            # Generate predictions if requested
            predictions = None
            if request.include_predictions:
                predictions = await self._generate_customer_predictions(mock_data['customers'])
            
            # Generate insights
            insights = self._generate_customer_insights(mock_data['customers'], churn_rate, retention_rate)
            
            return CustomerAnalyticsResponse(
                customer_count=customer_count,
                total_lifetime_value=total_lifetime_value,
                average_lifetime_value=average_lifetime_value,
                churn_rate=churn_rate,
                retention_rate=retention_rate,
                segment_breakdown=segment_breakdown,
                predictions=predictions,
                insights=insights
            )
            
        except Exception as e:
            self.logger.error(f"Error generating customer analytics: {e}")
            raise
    
    async def calculate_roi(self, request: ROIAnalysisRequest) -> ROIAnalysisResponse:
        """Calculate ROI analysis for campaigns and investments."""
        try:
            self.logger.info(f"Calculating ROI analysis for period {request.start_date} to {request.end_date}")
            
            # Mock data for demonstration
            mock_data = self._generate_mock_roi_data(request)
            
            # Calculate ROI metrics
            total_investment = mock_data['total_investment']
            total_return = mock_data['total_return']
            roi_percentage = ((total_return - total_investment) / total_investment * 100) if total_investment > 0 else Decimal('0')
            
            # Calculate payback period
            payback_period = self._calculate_payback_period(mock_data['monthly_returns'], total_investment)
            
            # Get campaign performance
            campaign_performance = mock_data['campaign_performance']
            
            # Generate comparison data if requested
            comparison_data = None
            if request.include_comparison:
                comparison_data = self._generate_roi_comparison(mock_data['historical_roi'])
            
            # Generate recommendations
            recommendations = self._generate_roi_recommendations(roi_percentage, payback_period)
            
            return ROIAnalysisResponse(
                total_investment=total_investment,
                total_return=total_return,
                roi_percentage=roi_percentage,
                payback_period=payback_period,
                campaign_performance=campaign_performance,
                comparison_data=comparison_data,
                recommendations=recommendations
            )
            
        except Exception as e:
            self.logger.error(f"Error calculating ROI: {e}")
            raise
    
    async def generate_business_report(self, request: BusinessReportRequest) -> BusinessReportResponse:
        """Generate comprehensive business reports."""
        try:
            self.logger.info(f"Generating {request.report_type} business report")
            
            # Generate report data based on type
            report_data = await self._generate_report_data(request)
            
            # Create report
            report_id = UUID('12345678-1234-5678-9012-123456789012')  # Mock UUID
            report_name = f"{request.report_type.title()} Report - {request.start_date} to {request.end_date}"
            
            # Generate charts if requested
            charts = None
            if request.include_charts:
                charts = await self._generate_report_charts(report_data)
            
            # Create summary
            summary = self._create_report_summary(report_data)
            
            return BusinessReportResponse(
                report_id=report_id,
                report_name=report_name,
                report_url=None,  # Would be generated in real implementation
                generated_at=datetime.now(timezone.utc),
                status="completed",
                summary=summary,
                charts=charts
            )
            
        except Exception as e:
            self.logger.error(f"Error generating business report: {e}")
            raise
    
    # Helper Methods
    def _generate_mock_sales_data(self, request: SalesDashboardRequest) -> Dict[str, Any]:
        """Generate mock sales data for demonstration."""
        transactions = []
        for i in range(100):  # Mock 100 transactions
            transactions.append({
                'customer_id': f"customer_{i % 20}",
                'product_id': f"product_{i % 10}",
                'revenue': Decimal(str(50 + (i * 10) % 500)),
                'quantity': (i % 5) + 1,
                'date': request.start_date + timedelta(days=i % 30)
            })
        
        return {
            'transactions': transactions,
            'period': f"{request.start_date} to {request.end_date}"
        }
    
    def _generate_mock_revenue_data(self, request: RevenueAnalysisRequest) -> Dict[str, Any]:
        """Generate mock revenue data for demonstration."""
        current_revenue = Decimal('50000')
        previous_revenue = Decimal('45000')
        
        # Generate historical data
        historical_data = []
        for i in range(30):
            historical_data.append({
                'date': date.today() - timedelta(days=30-i),
                'revenue': Decimal(str(40000 + (i * 500) + (i % 7) * 1000))
            })
        
        return {
            'current_revenue': current_revenue,
            'previous_revenue': previous_revenue,
            'historical_data': historical_data
        }
    
    def _generate_mock_customer_data(self, request: CustomerAnalyticsRequest) -> Dict[str, Any]:
        """Generate mock customer data for demonstration."""
        customers = []
        for i in range(50):
            customers.append({
                'customer_id': f"customer_{i}",
                'lifetime_value': Decimal(str(1000 + (i * 100) % 5000)),
                'segment': ['high_value', 'medium_value', 'low_value'][i % 3],
                'last_order': date.today() - timedelta(days=i % 90),
                'total_orders': (i % 20) + 1
            })
        
        return {'customers': customers}
    
    def _generate_mock_roi_data(self, request: ROIAnalysisRequest) -> Dict[str, Any]:
        """Generate mock ROI data for demonstration."""
        return {
            'total_investment': Decimal('10000'),
            'total_return': Decimal('15000'),
            'monthly_returns': [Decimal('1000'), Decimal('1200'), Decimal('1500'), Decimal('1800')],
            'campaign_performance': [
                {'campaign': 'Email Marketing', 'roi': 150.0},
                {'campaign': 'Social Media', 'roi': 120.0},
                {'campaign': 'Google Ads', 'roi': 200.0}
            ],
            'historical_roi': [120.0, 135.0, 150.0, 145.0, 160.0]
        }
    
    def _calculate_revenue_trend(self, transactions: List[Dict]) -> List[Dict[str, Any]]:
        """Calculate revenue trend from transactions."""
        # Group by date and sum revenue
        daily_revenue = {}
        for t in transactions:
            date_key = t['date'].strftime('%Y-%m-%d')
            if date_key not in daily_revenue:
                daily_revenue[date_key] = Decimal('0')
            daily_revenue[date_key] += t['revenue']
        
        # Convert to list sorted by date
        trend = []
        for date_str in sorted(daily_revenue.keys()):
            trend.append({
                'date': date_str,
                'revenue': float(daily_revenue[date_str])
            })
        
        return trend
    
    def _get_top_products(self, transactions: List[Dict]) -> List[Dict[str, Any]]:
        """Get top performing products."""
        product_revenue = {}
        for t in transactions:
            product_id = t['product_id']
            if product_id not in product_revenue:
                product_revenue[product_id] = {'revenue': Decimal('0'), 'quantity': 0}
            product_revenue[product_id]['revenue'] += t['revenue']
            product_revenue[product_id]['quantity'] += t['quantity']
        
        # Sort by revenue and return top 5
        sorted_products = sorted(product_revenue.items(), key=lambda x: x[1]['revenue'], reverse=True)
        return [
            {
                'product_id': product_id,
                'revenue': float(data['revenue']),
                'quantity': data['quantity']
            }
            for product_id, data in sorted_products[:5]
        ]
    
    def _get_customer_segments(self, transactions: List[Dict]) -> List[Dict[str, Any]]:
        """Get customer segment breakdown."""
        customer_data = {}
        for t in transactions:
            customer_id = t['customer_id']
            if customer_id not in customer_data:
                customer_data[customer_id] = {'revenue': Decimal('0'), 'orders': 0}
            customer_data[customer_id]['revenue'] += t['revenue']
            customer_data[customer_id]['orders'] += 1
        
        # Categorize customers
        segments = {'high_value': 0, 'medium_value': 0, 'low_value': 0}
        for customer_id, data in customer_data.items():
            if data['revenue'] > Decimal('1000'):
                segments['high_value'] += 1
            elif data['revenue'] > Decimal('500'):
                segments['medium_value'] += 1
            else:
                segments['low_value'] += 1
        
        return [
            {'segment': segment, 'count': count}
            for segment, count in segments.items()
        ]
    
    async def _generate_revenue_forecast(self, historical_data: List[Dict], periods: int) -> List[Dict[str, Any]]:
        """Generate revenue forecast using ML model."""
        try:
            # Prepare data for ML model
            df = pd.DataFrame(historical_data)
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            # Create features
            df['day_of_week'] = df['date'].dt.dayofweek
            df['month'] = df['date'].dt.month
            df['day_of_month'] = df['date'].dt.day
            df['revenue_lag1'] = df['revenue'].shift(1)
            df['revenue_lag7'] = df['revenue'].shift(7)
            
            # Remove NaN values
            df = df.dropna()
            
            if len(df) < 10:  # Need minimum data for forecasting
                return []
            
            # Prepare features and target
            feature_cols = ['day_of_week', 'month', 'day_of_month', 'revenue_lag1', 'revenue_lag7']
            X = df[feature_cols].values
            y = df['revenue'].values
            
            # Train model
            model = self.ml_models['revenue_forecast']
            model.fit(X, y)
            
            # Generate forecast
            forecast = []
            last_date = df['date'].max()
            last_revenue = df['revenue'].iloc[-1]
            last_revenue_lag7 = df['revenue'].iloc[-7] if len(df) >= 7 else last_revenue
            
            for i in range(periods):
                forecast_date = last_date + timedelta(days=i+1)
                features = np.array([[
                    forecast_date.dayofweek,
                    forecast_date.month,
                    forecast_date.day,
                    last_revenue,
                    last_revenue_lag7
                ]])
                
                predicted_revenue = model.predict(features)[0]
                forecast.append({
                    'date': forecast_date.strftime('%Y-%m-%d'),
                    'revenue': float(predicted_revenue)
                })
                
                # Update for next iteration
                last_revenue = predicted_revenue
                last_revenue_lag7 = last_revenue
            
            return forecast
            
        except Exception as e:
            self.logger.error(f"Error generating revenue forecast: {e}")
            return []
    
    def _generate_revenue_insights(self, current: Decimal, previous: Decimal, growth_rate: Decimal) -> List[str]:
        """Generate revenue insights."""
        insights = []
        
        if growth_rate > 10:
            insights.append("Strong revenue growth detected - consider scaling operations")
        elif growth_rate > 0:
            insights.append("Positive revenue growth - maintain current strategies")
        elif growth_rate > -10:
            insights.append("Slight revenue decline - review marketing strategies")
        else:
            insights.append("Significant revenue decline - immediate action required")
        
        if current > previous * Decimal('1.2'):
            insights.append("Revenue exceeded expectations - great performance!")
        
        return insights
    
    def _generate_revenue_recommendations(self, growth_rate: Decimal, trend_direction: str) -> List[str]:
        """Generate revenue recommendations."""
        recommendations = []
        
        if trend_direction == "up":
            recommendations.append("Continue current growth strategies")
            recommendations.append("Consider expanding to new markets")
            recommendations.append("Invest in customer acquisition")
        elif trend_direction == "down":
            recommendations.append("Review pricing strategy")
            recommendations.append("Improve product offerings")
            recommendations.append("Enhance customer retention programs")
        else:
            recommendations.append("Focus on operational efficiency")
            recommendations.append("Explore new revenue streams")
        
        return recommendations
    
    def _calculate_churn_rate(self, customers: List[Dict]) -> float:
        """Calculate customer churn rate."""
        total_customers = len(customers)
        if total_customers == 0:
            return 0.0
        
        # Consider customers who haven't ordered in 30+ days as churned
        churned_customers = sum(1 for c in customers if (date.today() - c['last_order']).days > 30)
        return churned_customers / total_customers
    
    def _get_customer_segment_breakdown(self, customers: List[Dict]) -> List[Dict[str, Any]]:
        """Get customer segment breakdown."""
        segments = {}
        for customer in customers:
            segment = customer['segment']
            if segment not in segments:
                segments[segment] = {'count': 0, 'total_value': Decimal('0')}
            segments[segment]['count'] += 1
            segments[segment]['total_value'] += customer['lifetime_value']
        
        return [
            {
                'segment': segment,
                'count': data['count'],
                'total_value': float(data['total_value']),
                'average_value': float(data['total_value'] / data['count'])
            }
            for segment, data in segments.items()
        ]
    
    async def _generate_customer_predictions(self, customers: List[Dict]) -> Dict[str, Any]:
        """Generate customer predictions using ML."""
        try:
            # Prepare data for ML
            df = pd.DataFrame(customers)
            df['days_since_last_order'] = [(date.today() - c['last_order']).days for c in customers]
            
            # Features for prediction
            feature_cols = ['lifetime_value', 'total_orders', 'days_since_last_order']
            X = df[feature_cols].values
            
            # Predict churn probability
            churn_model = self.ml_models['churn_prediction']
            # Mock training for demonstration
            y_churn = np.random.random(len(customers))  # Mock target
            churn_model.fit(X, y_churn)
            churn_probabilities = churn_model.predict(X)
            
            return {
                'churn_probabilities': churn_probabilities.tolist(),
                'high_risk_customers': [i for i, prob in enumerate(churn_probabilities) if prob > 0.7],
                'recommended_actions': ['Retention campaign', 'Special offers', 'Personal outreach']
            }
            
        except Exception as e:
            self.logger.error(f"Error generating customer predictions: {e}")
            return {}
    
    def _generate_customer_insights(self, customers: List[Dict], churn_rate: float, retention_rate: float) -> List[str]:
        """Generate customer insights."""
        insights = []
        
        if churn_rate < 0.1:
            insights.append("Excellent customer retention - keep up the great work!")
        elif churn_rate < 0.2:
            insights.append("Good customer retention - monitor for improvements")
        else:
            insights.append("High churn rate detected - implement retention strategies")
        
        # Analyze customer value distribution
        high_value_customers = sum(1 for c in customers if c['lifetime_value'] > Decimal('2000'))
        if high_value_customers > len(customers) * 0.3:
            insights.append("Strong high-value customer base")
        
        return insights
    
    def _calculate_payback_period(self, monthly_returns: List[Decimal], total_investment: Decimal) -> Optional[int]:
        """Calculate payback period in months."""
        cumulative_return = Decimal('0')
        for i, monthly_return in enumerate(monthly_returns):
            cumulative_return += monthly_return
            if cumulative_return >= total_investment:
                return i + 1
        return None
    
    def _generate_roi_comparison(self, historical_roi: List[float]) -> Dict[str, Any]:
        """Generate ROI comparison data."""
        if not historical_roi:
            return {}
        
        return {
            'average_historical_roi': sum(historical_roi) / len(historical_roi),
            'best_performance': max(historical_roi),
            'worst_performance': min(historical_roi),
            'trend': 'improving' if historical_roi[-1] > historical_roi[0] else 'declining'
        }
    
    def _generate_roi_recommendations(self, roi_percentage: Decimal, payback_period: Optional[int]) -> List[str]:
        """Generate ROI recommendations."""
        recommendations = []
        
        if roi_percentage > 200:
            recommendations.append("Excellent ROI - consider increasing investment")
        elif roi_percentage > 100:
            recommendations.append("Good ROI - maintain current investment level")
        elif roi_percentage > 50:
            recommendations.append("Moderate ROI - review and optimize campaigns")
        else:
            recommendations.append("Low ROI - consider reducing investment or changing strategy")
        
        if payback_period and payback_period > 12:
            recommendations.append("Long payback period - consider shorter-term investments")
        
        return recommendations
    
    async def _generate_report_data(self, request: BusinessReportRequest) -> Dict[str, Any]:
        """Generate report data based on type."""
        # Mock implementation - would query actual data in production
        return {
            'report_type': request.report_type,
            'period': f"{request.start_date} to {request.end_date}",
            'metrics': {
                'total_revenue': 50000,
                'total_customers': 1000,
                'growth_rate': 15.5,
                'top_products': ['Product A', 'Product B', 'Product C']
            },
            'charts_data': {
                'revenue_trend': [1000, 1200, 1500, 1800, 2000],
                'customer_segments': {'high': 200, 'medium': 500, 'low': 300}
            }
        }
    
    async def _generate_report_charts(self, report_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate charts for the report."""
        charts = []
        
        # Revenue trend chart
        charts.append({
            'type': 'line',
            'title': 'Revenue Trend',
            'data': report_data['charts_data']['revenue_trend'],
            'x_axis': 'Month',
            'y_axis': 'Revenue ($)'
        })
        
        # Customer segments pie chart
        charts.append({
            'type': 'pie',
            'title': 'Customer Segments',
            'data': report_data['charts_data']['customer_segments'],
            'labels': list(report_data['charts_data']['customer_segments'].keys())
        })
        
        return charts
    
    def _create_report_summary(self, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create report summary."""
        return {
            'executive_summary': f"Business performance report for {report_data['period']}",
            'key_metrics': report_data['metrics'],
            'recommendations': [
                "Continue current growth strategies",
                "Focus on high-value customer segments",
                "Optimize top-performing products"
            ],
            'next_steps': [
                "Review detailed metrics in full report",
                "Implement recommended actions",
                "Schedule follow-up review"
            ]
        }
