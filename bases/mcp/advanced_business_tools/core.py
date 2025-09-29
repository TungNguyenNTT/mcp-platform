"""
Advanced Business Tools MCP Server
Provides sophisticated analytics, cross-domain insights, and intelligent automation capabilities.
"""

import asyncio
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from contextlib import asynccontextmanager

from fastmcp import FastMCP
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import structlog

# Import business logic components
from components.mcp.advanced_business_tools.core import AdvancedBusinessToolsService
from components.mcp.advanced_business_tools.database import DatabaseManager, DatabaseConfig
from components.mcp.advanced_business_tools.cache import CacheManager, CacheConfig
from components.mcp.advanced_business_tools.models import (
    CrossDomainInsightRequest,
    CrossDomainInsightResponse,
    PredictiveAnalyticsRequest,
    PredictiveAnalyticsResponse,
    BusinessProcessAutomationRequest,
    BusinessProcessAutomationResponse,
    AdvancedReportRequest,
    AdvancedReportResponse,
    DataIntegrationRequest,
    DataIntegrationResponse,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


class AdvancedBusinessToolsMCPServer:
    """Advanced Business Tools MCP Server with business and technical tools."""
    
    def __init__(self, name: str = "Advanced Business Tools MCP Server", db_manager: Optional[DatabaseManager] = None, cache_manager: Optional[CacheManager] = None):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        self.service = AdvancedBusinessToolsService(db_manager, cache_manager)
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for advanced business tools."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def analyze_cross_domain_insights(
            domains: List[str] = Field(..., description="List of intelligence domains to analyze (e.g., ['product_intelligence', 'market_intelligence', 'customer_intelligence'])"),
            analysis_type: str = Field("correlation", description="Type of analysis: correlation, trend, pattern, anomaly"),
            time_period: str = Field("30d", description="Time period for analysis (7d, 30d, 90d, 1y)"),
            confidence_threshold: float = Field(0.7, description="Minimum confidence threshold for insights"),
            include_forecast: bool = Field(False, description="Include predictive forecasting")
        ) -> Dict[str, Any]:
            """
            Analyze data across multiple intelligence domains to identify cross-domain insights and correlations.
            
            Returns comprehensive cross-domain analysis including:
            - Cross-domain correlations and patterns
            - Trend analysis across domains
            - Anomaly detection and insights
            - Predictive forecasting (if requested)
            - Actionable recommendations
            """
            try:
                logger.info("Analyzing cross-domain insights", domains=domains, analysis_type=analysis_type)
                
                request = CrossDomainInsightRequest(
                    domains=domains,
                    analysis_type=analysis_type,
                    time_period=time_period,
                    confidence_threshold=confidence_threshold,
                    include_forecast=include_forecast
                )
                
                result = await self.service.analyze_cross_domain_insights(request)
                logger.info("Cross-domain insights analyzed successfully", insight_count=len(result.insights))
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to analyze cross-domain insights", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to analyze cross-domain insights: {str(e)}")
        
        @self.mcp.tool()
        async def generate_predictive_analytics(
            target_variable: str = Field(..., description="Target variable to predict (e.g., 'sales', 'customer_churn', 'market_demand')"),
            prediction_horizon: str = Field("30d", description="Prediction horizon (7d, 30d, 90d, 1y)"),
            model_type: str = Field("ensemble", description="ML model type: linear, tree, ensemble, neural_network"),
            include_confidence_intervals: bool = Field(True, description="Include confidence intervals in predictions"),
            feature_importance: bool = Field(True, description="Include feature importance analysis")
        ) -> Dict[str, Any]:
            """
            Generate ML-powered predictive analysis and forecasting for business metrics.
            
            Returns predictive analytics including:
            - Predictions with confidence intervals
            - Model performance metrics
            - Feature importance analysis
            - Prediction accuracy assessment
            - Optimization recommendations
            """
            try:
                logger.info("Generating predictive analytics", target_variable=target_variable, model_type=model_type)
                
                request = PredictiveAnalyticsRequest(
                    target_variable=target_variable,
                    prediction_horizon=prediction_horizon,
                    model_type=model_type,
                    include_confidence_intervals=include_confidence_intervals,
                    feature_importance=feature_importance
                )
                
                result = await self.service.generate_predictive_analytics(request)
                logger.info("Predictive analytics generated successfully")
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to generate predictive analytics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to generate predictive analytics: {str(e)}")
        
        @self.mcp.tool()
        async def automate_business_processes(
            process_type: str = Field(..., description="Type of business process to automate (e.g., 'inventory_management', 'customer_onboarding', 'order_fulfillment')"),
            automation_level: str = Field("semi_automated", description="Automation level: manual, semi_automated, fully_automated"),
            trigger_conditions: Dict[str, Any] = Field(..., description="Conditions that trigger the automation"),
            workflow_steps: List[Dict[str, Any]] = Field(..., description="Steps in the automated workflow"),
            include_monitoring: bool = Field(True, description="Include process monitoring and alerting")
        ) -> Dict[str, Any]:
            """
            Automate complex business workflows with intelligent process management.
            
            Returns automation results including:
            - Workflow configuration and status
            - Automation performance metrics
            - Process monitoring setup
            - Success/failure tracking
            - Optimization recommendations
            """
            try:
                logger.info("Automating business processes", process_type=process_type, automation_level=automation_level)
                
                request = BusinessProcessAutomationRequest(
                    process_type=process_type,
                    automation_level=automation_level,
                    trigger_conditions=trigger_conditions,
                    workflow_steps=workflow_steps,
                    include_monitoring=include_monitoring
                )
                
                result = await self.service.automate_business_processes(request)
                logger.info("Business processes automated successfully", workflow_id=result.workflow_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to automate business processes", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to automate business processes: {str(e)}")
        
        @self.mcp.tool()
        async def create_advanced_reports(
            report_type: str = Field(..., description="Type of advanced report (e.g., 'executive_dashboard', 'operational_metrics', 'predictive_insights')"),
            data_sources: List[str] = Field(..., description="Data sources to include in the report"),
            visualization_types: List[str] = Field(["charts", "tables", "metrics"], description="Types of visualizations to include"),
            include_ai_insights: bool = Field(True, description="Include AI-generated insights and recommendations"),
            format: str = Field("interactive", description="Report format: interactive, pdf, excel, json")
        ) -> Dict[str, Any]:
            """
            Create sophisticated reporting and visualization with AI-powered insights.
            
            Returns advanced report including:
            - Comprehensive data analysis and visualizations
            - AI-generated insights and recommendations
            - Interactive dashboards and charts
            - Export options in multiple formats
            - Real-time data updates
            """
            try:
                logger.info("Creating advanced reports", report_type=report_type, data_sources=data_sources)
                
                request = AdvancedReportRequest(
                    report_type=report_type,
                    data_sources=data_sources,
                    visualization_types=visualization_types,
                    include_ai_insights=include_ai_insights,
                    format=format
                )
                
                result = await self.service.create_advanced_reports(request)
                logger.info("Advanced reports created successfully", report_id=result.report_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to create advanced reports", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to create advanced reports: {str(e)}")
        
        @self.mcp.tool()
        async def integrate_multi_source_data(
            source_systems: List[str] = Field(..., description="List of source systems to integrate (e.g., ['postgresql', 'clickhouse', 'elasticsearch'])"),
            integration_type: str = Field("real_time", description="Integration type: real_time, batch, hybrid"),
            data_transformation: Dict[str, Any] = Field(..., description="Data transformation rules and mappings"),
            quality_checks: List[str] = Field(["completeness", "accuracy", "consistency"], description="Data quality checks to perform"),
            include_monitoring: bool = Field(True, description="Include integration monitoring and alerting")
        ) -> Dict[str, Any]:
            """
            Integrate data from multiple sources with ETL processing and quality assurance.
            
            Returns integration results including:
            - Data integration status and statistics
            - Data quality assessment and validation
            - Transformation and mapping results
            - Performance metrics and monitoring
            - Error handling and resolution
            """
            try:
                logger.info("Integrating multi-source data", source_systems=source_systems, integration_type=integration_type)
                
                request = DataIntegrationRequest(
                    source_systems=source_systems,
                    integration_type=integration_type,
                    data_transformation=data_transformation,
                    quality_checks=quality_checks,
                    include_monitoring=include_monitoring
                )
                
                result = await self.service.integrate_multi_source_data(request)
                logger.info("Multi-source data integrated successfully", integration_id=result.integration_id)
                return result.model_dump()
                
            except Exception as e:
                logger.error("Failed to integrate multi-source data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to integrate multi-source data: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_cross_domain_data(
            query: str = Field(..., description="Cross-domain query to execute"),
            domains: List[str] = Field(..., description="Domains to query across"),
            limit: int = Field(100, description="Maximum number of results to return")
        ) -> Dict[str, Any]:
            """
            Execute cross-domain queries across multiple intelligence domains.
            
            Returns query results with:
            - Cross-domain data correlation
            - Query execution metadata
            - Performance metrics
            - Data quality indicators
            """
            try:
                logger.info("Executing cross-domain query", query=query[:100], domains=domains)
                result = await self.service.query_cross_domain_data(query, domains, limit)
                logger.info("Cross-domain query executed successfully", result_count=len(result.get('results', [])))
                return result
                
            except Exception as e:
                logger.error("Failed to execute cross-domain query", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute cross-domain query: {str(e)}")
        
        @self.mcp.tool()
        async def update_predictive_models(
            model_id: str = Field(..., description="ID of the predictive model to update"),
            training_data: Dict[str, Any] = Field(..., description="New training data for the model"),
            model_parameters: Dict[str, Any] = Field(..., description="Updated model parameters"),
            validation_split: float = Field(0.2, description="Validation data split ratio")
        ) -> Dict[str, Any]:
            """
            Update and retrain predictive models with new data and parameters.
            
            Returns model update results with:
            - Model performance metrics
            - Training and validation results
            - Model version information
            - Deployment status
            """
            try:
                logger.info("Updating predictive model", model_id=model_id)
                result = await self.service.update_predictive_models(model_id, training_data, model_parameters, validation_split)
                logger.info("Predictive model updated successfully", model_id=model_id)
                return result
                
            except Exception as e:
                logger.error("Failed to update predictive model", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update predictive model: {str(e)}")
        
        @self.mcp.tool()
        async def sync_workflow_data(
            workflow_id: str = Field(..., description="ID of the workflow to sync data for"),
            sync_type: str = Field("incremental", description="Type of sync: full, incremental"),
            target_systems: List[str] = Field(..., description="Target systems to sync to")
        ) -> Dict[str, Any]:
            """
            Synchronize workflow data across different systems and platforms.
            
            Returns sync results with:
            - Sync status and progress
            - Data transfer statistics
            - Error handling information
            - Validation results
            """
            try:
                logger.info("Syncing workflow data", workflow_id=workflow_id, sync_type=sync_type)
                result = await self.service.sync_workflow_data(workflow_id, sync_type, target_systems)
                logger.info("Workflow data synced successfully", workflow_id=workflow_id)
                return result
                
            except Exception as e:
                logger.error("Failed to sync workflow data", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync workflow data: {str(e)}")
        
        @self.mcp.tool()
        async def process_advanced_analytics(
            analytics_type: str = Field(..., description="Type of advanced analytics to process"),
            data_input: Dict[str, Any] = Field(..., description="Input data for analytics processing"),
            processing_options: Dict[str, Any] = Field(..., description="Processing options and parameters")
        ) -> Dict[str, Any]:
            """
            Process advanced analytics data with sophisticated algorithms and ML models.
            
            Returns processing results with:
            - Analytics results and insights
            - Processing performance metrics
            - Data quality assessment
            - Recommendations and next steps
            """
            try:
                logger.info("Processing advanced analytics", analytics_type=analytics_type)
                result = await self.service.process_advanced_analytics(analytics_type, data_input, processing_options)
                logger.info("Advanced analytics processed successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to process advanced analytics", error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to process advanced analytics: {str(e)}")
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and observability tools."""
        
        @self.mcp.tool()
        async def get_metrics_summary(duration_minutes: int = 60) -> Dict[str, Any]:
            """
            Get comprehensive metrics summary for monitoring and observability.
            
            Args:
                duration_minutes: Time period for metrics summary (default: 60 minutes)
                
            Returns:
                Metrics summary including response times, error rates, and business metrics
            """
            try:
                logger.info("Getting metrics summary", duration_minutes=duration_minutes)
                result = await self.service.get_metrics_summary(duration_minutes)
                logger.info("Metrics summary retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get metrics summary", error=str(e))
                return {"error": f"Failed to get metrics summary: {str(e)}"}
        
        @self.mcp.tool()
        async def get_health_status() -> Dict[str, Any]:
            """
            Get current health status of all system components.
            
            Returns:
                Health status including database, cache, and service health
            """
            try:
                logger.info("Getting health status")
                result = await self.service.get_health_status()
                logger.info("Health status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get health status", error=str(e))
                return {"error": f"Failed to get health status: {str(e)}"}
        
        @self.mcp.tool()
        async def get_performance_recommendations() -> Dict[str, Any]:
            """
            Get performance optimization recommendations based on current metrics.
            
            Returns:
                Performance recommendations for database, caching, and response time optimization
            """
            try:
                logger.info("Getting performance recommendations")
                result = await self.service.get_performance_recommendations()
                logger.info("Performance recommendations retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get performance recommendations", error=str(e))
                return {"error": f"Failed to get performance recommendations: {str(e)}"}
        
        @self.mcp.tool()
        async def get_system_status() -> Dict[str, Any]:
            """
            Get comprehensive system status including metrics, health, and alerts.
            
            Returns:
                Complete system status for monitoring dashboards
            """
            try:
                logger.info("Getting system status")
                result = await self.service.get_system_status()
                logger.info("System status retrieved successfully")
                return result
                
            except Exception as e:
                logger.error("Failed to get system status", error=str(e))
                return {"error": f"Failed to get system status: {str(e)}"}


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Initialize database manager (optional - can be None for mock mode)
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    # Initialize cache manager (optional - can be None for mock mode)
    cache_config = CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    server = AdvancedBusinessToolsMCPServer(db_manager=db_manager, cache_manager=cache_manager)
    # FastMCP creates its own FastAPI app
    return server.mcp.http_app()


def main():
    """Main entry point for the MCP server."""
    import uvicorn
    
    app = create_app()
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )


if __name__ == "__main__":
    main()
