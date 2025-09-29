"""
LangGraph Agent Integration Tests for DS Product Research MCP Server
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from langchain_mcp_adapters import MultiServerMCPClient
from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
from langchain_core.messages import HumanMessage, AIMessage


class AgentState(TypedDict):
    """Agent state for DS Product Research operations."""
    messages: Annotated[list, "List of messages"]
    research_data: Annotated[dict, "Research data and insights"]
    market_analysis: Annotated[dict, "Market analysis results"]
    trend_insights: Annotated[dict, "Trend analysis insights"]
    competitor_data: Annotated[dict, "Competitor analysis data"]
    recommendations: Annotated[list, "Actionable recommendations"]


class DSProductResearchAgent:
    """LangGraph agent for DS Product Research operations."""
    
    def __init__(self, mcp_client: MultiServerMCPClient):
        self.mcp_client = mcp_client
        self.tools = {}
        self._load_tools()
        self._build_graph()
    
    def _load_tools(self):
        """Load MCP tools for DS Product Research."""
        try:
            # Load all available tools from the MCP client
            available_tools = self.mcp_client.get_available_tools()
            
            # Filter for DS Product Research tools
            research_tools = [
                tool for tool in available_tools 
                if any(keyword in tool.name.lower() for keyword in [
                    'market', 'product', 'trend', 'competitor', 'supplier', 
                    'analysis', 'research', 'discovery', 'tracking'
                ])
            ]
            
            self.tools = {tool.name: tool for tool in research_tools}
            print(f"Loaded {len(self.tools)} DS Product Research tools")
            
        except Exception as e:
            print(f"Error loading tools: {e}")
            self.tools = {}
    
    def _build_graph(self):
        """Build the LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze_request", self._analyze_request)
        workflow.add_node("research_markets", self._research_markets)
        workflow.add_node("analyze_products", self._analyze_products)
        workflow.add_node("analyze_trends", self._analyze_trends)
        workflow.add_node("analyze_competitors", self._analyze_competitors)
        workflow.add_node("generate_insights", self._generate_insights)
        workflow.add_node("provide_recommendations", self._provide_recommendations)
        
        # Add edges
        workflow.set_entry_point("analyze_request")
        workflow.add_edge("analyze_request", "research_markets")
        workflow.add_edge("research_markets", "analyze_products")
        workflow.add_edge("analyze_products", "analyze_trends")
        workflow.add_edge("analyze_trends", "analyze_competitors")
        workflow.add_edge("analyze_competitors", "generate_insights")
        workflow.add_edge("generate_insights", "provide_recommendations")
        workflow.add_edge("provide_recommendations", END)
        
        self.graph = workflow.compile()
    
    async def _analyze_request(self, state: AgentState) -> AgentState:
        """Analyze the user request and determine research focus."""
        messages = state["messages"]
        last_message = messages[-1] if messages else HumanMessage(content="")
        
        # Extract key information from the request
        request_text = last_message.content.lower()
        
        research_focus = {
            "markets": "market" in request_text or "industry" in request_text,
            "products": "product" in request_text or "item" in request_text,
            "trends": "trend" in request_text or "forecast" in request_text,
            "competitors": "competitor" in request_text or "competition" in request_text,
            "suppliers": "supplier" in request_text or "vendor" in request_text
        }
        
        state["research_data"] = {
            "request": last_message.content,
            "focus_areas": research_focus,
            "timestamp": "2024-01-01T00:00:00Z"
        }
        
        return state
    
    async def _research_markets(self, state: AgentState) -> AgentState:
        """Research market information."""
        try:
            # Use list_markets tool
            if "list_markets" in self.tools:
                result = await self.tools["list_markets"].invoke({
                    "filters": {"category": "Electronics", "region": "US"},
                    "pagination": {"page": 1, "page_size": 10}
                })
                
                state["market_analysis"] = {
                    "markets": result.get("markets", []),
                    "total_count": result.get("pagination", {}).get("total_count", 0),
                    "analysis_timestamp": "2024-01-01T00:00:00Z"
                }
            else:
                state["market_analysis"] = {"error": "list_markets tool not available"}
                
        except Exception as e:
            state["market_analysis"] = {"error": str(e)}
        
        return state
    
    async def _analyze_products(self, state: AgentState) -> AgentState:
        """Analyze product information."""
        try:
            # Use get_product_detail tool
            if "get_product_detail" in self.tools:
                result = await self.tools["get_product_detail"].invoke({
                    "product_id": "product_123",
                    "detail_config": {"include_competitors": True}
                })
                
                state["research_data"]["product_analysis"] = {
                    "product_details": result,
                    "analysis_timestamp": "2024-01-01T00:00:00Z"
                }
            else:
                state["research_data"]["product_analysis"] = {"error": "get_product_detail tool not available"}
                
        except Exception as e:
            state["research_data"]["product_analysis"] = {"error": str(e)}
        
        return state
    
    async def _analyze_trends(self, state: AgentState) -> AgentState:
        """Analyze trend information."""
        try:
            # Use analyze_sales_volume tool
            if "analyze_sales_volume" in self.tools:
                result = await self.tools["analyze_sales_volume"].invoke({
                    "product_id": "product_123",
                    "time_period": "30d",
                    "analysis_config": {"include_forecast": True}
                })
                
                state["trend_insights"] = {
                    "sales_volume_analysis": result,
                    "trend_direction": result.get("sales_volume_trends", {}).get("trend_direction", "stable"),
                    "growth_rate": result.get("sales_volume_trends", {}).get("growth_rate", 0),
                    "analysis_timestamp": "2024-01-01T00:00:00Z"
                }
            else:
                state["trend_insights"] = {"error": "analyze_sales_volume tool not available"}
                
        except Exception as e:
            state["trend_insights"] = {"error": str(e)}
        
        return state
    
    async def _analyze_competitors(self, state: AgentState) -> AgentState:
        """Analyze competitor information."""
        try:
            # Use analyze_competitors tool
            if "analyze_competitors" in self.tools:
                result = await self.tools["analyze_competitors"].invoke({
                    "product_id": "product_123",
                    "competitor_config": {"include_pricing": True}
                })
                
                state["competitor_data"] = {
                    "competitor_analysis": result,
                    "competitor_count": result.get("competitor_count", 0),
                    "market_position": result.get("competitive_positioning", {}).get("overall_position", "unknown"),
                    "analysis_timestamp": "2024-01-01T00:00:00Z"
                }
            else:
                state["competitor_data"] = {"error": "analyze_competitors tool not available"}
                
        except Exception as e:
            state["competitor_data"] = {"error": str(e)}
        
        return state
    
    async def _generate_insights(self, state: AgentState) -> AgentState:
        """Generate insights from all research data."""
        insights = {
            "market_opportunities": [],
            "risk_factors": [],
            "key_metrics": {},
            "insights_timestamp": "2024-01-01T00:00:00Z"
        }
        
        # Analyze market data
        market_analysis = state.get("market_analysis", {})
        if "markets" in market_analysis:
            insights["market_opportunities"].append("Strong market growth potential identified")
            insights["key_metrics"]["market_count"] = len(market_analysis["markets"])
        
        # Analyze trend data
        trend_insights = state.get("trend_insights", {})
        if "trend_direction" in trend_insights:
            if trend_insights["trend_direction"] == "up":
                insights["market_opportunities"].append("Positive sales trend detected")
            insights["key_metrics"]["growth_rate"] = trend_insights.get("growth_rate", 0)
        
        # Analyze competitor data
        competitor_data = state.get("competitor_data", {})
        if "competitor_count" in competitor_data:
            insights["key_metrics"]["competitor_count"] = competitor_data["competitor_count"]
            if competitor_data["competitor_count"] > 10:
                insights["risk_factors"].append("High competition level")
        
        state["research_data"]["insights"] = insights
        return state
    
    async def _provide_recommendations(self, state: AgentState) -> AgentState:
        """Provide actionable recommendations."""
        recommendations = []
        
        # Generate recommendations based on insights
        insights = state.get("research_data", {}).get("insights", {})
        
        if insights.get("market_opportunities"):
            recommendations.append("Consider entering identified high-potential markets")
        
        if insights.get("key_metrics", {}).get("growth_rate", 0) > 0.2:
            recommendations.append("Leverage positive growth trends for market expansion")
        
        if insights.get("risk_factors"):
            recommendations.append("Develop strategies to mitigate identified risks")
        
        # Add default recommendations
        recommendations.extend([
            "Conduct regular market research to stay competitive",
            "Monitor competitor activities and pricing strategies",
            "Track social media sentiment for brand awareness"
        ])
        
        state["recommendations"] = recommendations
        
        # Generate final response
        response = self._generate_response(state)
        state["messages"].append(AIMessage(content=response))
        
        return state
    
    def _generate_response(self, state: AgentState) -> str:
        """Generate a comprehensive response based on research data."""
        response_parts = ["# DS Product Research Analysis Report\n"]
        
        # Market Analysis
        market_analysis = state.get("market_analysis", {})
        if "markets" in market_analysis:
            response_parts.append(f"## Market Analysis\n")
            response_parts.append(f"Found {len(market_analysis['markets'])} relevant markets for analysis.\n")
        
        # Trend Insights
        trend_insights = state.get("trend_insights", {})
        if "trend_direction" in trend_insights:
            response_parts.append(f"## Trend Analysis\n")
            response_parts.append(f"Sales trend direction: {trend_insights['trend_direction']}\n")
            response_parts.append(f"Growth rate: {trend_insights.get('growth_rate', 0):.1%}\n")
        
        # Competitor Analysis
        competitor_data = state.get("competitor_data", {})
        if "competitor_count" in competitor_data:
            response_parts.append(f"## Competitor Analysis\n")
            response_parts.append(f"Identified {competitor_data['competitor_count']} competitors in the market.\n")
        
        # Recommendations
        recommendations = state.get("recommendations", [])
        if recommendations:
            response_parts.append(f"## Recommendations\n")
            for i, rec in enumerate(recommendations, 1):
                response_parts.append(f"{i}. {rec}\n")
        
        return "\n".join(response_parts)
    
    async def run(self, message: str) -> str:
        """Run the agent with a given message."""
        initial_state = AgentState(
            messages=[HumanMessage(content=message)],
            research_data={},
            market_analysis={},
            trend_insights={},
            competitor_data={},
            recommendations=[]
        )
        
        result = await self.graph.ainvoke(initial_state)
        return result["messages"][-1].content


class TestDSProductResearchAgent:
    """Test cases for DS Product Research LangGraph Agent."""
    
    @pytest.fixture
    async def mock_mcp_client(self):
        """Mock MCP client with DS Product Research tools."""
        client = MagicMock(spec=MultiServerMCPClient)
        
        # Mock available tools
        mock_tools = [
            MagicMock(name="list_markets"),
            MagicMock(name="search_markets"),
            MagicMock(name="get_product_detail"),
            MagicMock(name="analyze_sales_volume"),
            MagicMock(name="analyze_competitors"),
            MagicMock(name="get_supplier_products"),
            MagicMock(name="analyze_social_media"),
        ]
        
        client.get_available_tools.return_value = mock_tools
        
        # Mock tool invocations
        for tool in mock_tools:
            tool.invoke = AsyncMock()
        
        return client
    
    @pytest.fixture
    async def agent(self, mock_mcp_client):
        """Create agent instance with mocked MCP client."""
        return DSProductResearchAgent(mock_mcp_client)
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent.mcp_client is not None
        assert len(agent.tools) > 0
        assert agent.graph is not None
    
    @pytest.mark.asyncio
    async def test_analyze_request(self, agent):
        """Test request analysis."""
        state = AgentState(
            messages=[HumanMessage(content="Research the wireless earbuds market")],
            research_data={},
            market_analysis={},
            trend_insights={},
            competitor_data={},
            recommendations=[]
        )
        
        result = await agent._analyze_request(state)
        
        assert "research_data" in result
        assert "focus_areas" in result["research_data"]
        assert result["research_data"]["focus_areas"]["markets"] is True
    
    @pytest.mark.asyncio
    async def test_research_markets(self, agent):
        """Test market research."""
        # Mock the list_markets tool response
        agent.tools["list_markets"].invoke.return_value = {
            "markets": [
                {"id": "market_1", "name": "Electronics Market", "category": "Electronics"},
                {"id": "market_2", "name": "Audio Market", "category": "Electronics"}
            ],
            "pagination": {"total_count": 2}
        }
        
        state = AgentState(
            messages=[],
            research_data={},
            market_analysis={},
            trend_insights={},
            competitor_data={},
            recommendations=[]
        )
        
        result = await agent._research_markets(state)
        
        assert "market_analysis" in result
        assert len(result["market_analysis"]["markets"]) == 2
        assert result["market_analysis"]["total_count"] == 2
    
    @pytest.mark.asyncio
    async def test_analyze_products(self, agent):
        """Test product analysis."""
        # Mock the get_product_detail tool response
        agent.tools["get_product_detail"].invoke.return_value = {
            "product_id": "product_123",
            "title": "Wireless Earbuds",
            "price": 29.99,
            "category": "Electronics"
        }
        
        state = AgentState(
            messages=[],
            research_data={},
            market_analysis={},
            trend_insights={},
            competitor_data={},
            recommendations=[]
        )
        
        result = await agent._analyze_products(state)
        
        assert "research_data" in result
        assert "product_analysis" in result["research_data"]
        assert result["research_data"]["product_analysis"]["product_details"]["title"] == "Wireless Earbuds"
    
    @pytest.mark.asyncio
    async def test_analyze_trends(self, agent):
        """Test trend analysis."""
        # Mock the analyze_sales_volume tool response
        agent.tools["analyze_sales_volume"].invoke.return_value = {
            "product_id": "product_123",
            "sales_volume_trends": {
                "trend_direction": "up",
                "growth_rate": 0.25
            }
        }
        
        state = AgentState(
            messages=[],
            research_data={},
            market_analysis={},
            trend_insights={},
            competitor_data={},
            recommendations=[]
        )
        
        result = await agent._analyze_trends(state)
        
        assert "trend_insights" in result
        assert result["trend_insights"]["trend_direction"] == "up"
        assert result["trend_insights"]["growth_rate"] == 0.25
    
    @pytest.mark.asyncio
    async def test_analyze_competitors(self, agent):
        """Test competitor analysis."""
        # Mock the analyze_competitors tool response
        agent.tools["analyze_competitors"].invoke.return_value = {
            "product_id": "product_123",
            "competitor_count": 12,
            "competitive_positioning": {
                "overall_position": "strong"
            }
        }
        
        state = AgentState(
            messages=[],
            research_data={},
            market_analysis={},
            trend_insights={},
            competitor_data={},
            recommendations=[]
        )
        
        result = await agent._analyze_competitors(state)
        
        assert "competitor_data" in result
        assert result["competitor_data"]["competitor_count"] == 12
        assert result["competitor_data"]["market_position"] == "strong"
    
    @pytest.mark.asyncio
    async def test_generate_insights(self, agent):
        """Test insight generation."""
        state = AgentState(
            messages=[],
            research_data={},
            market_analysis={
                "markets": [{"id": "market_1"}, {"id": "market_2"}]
            },
            trend_insights={
                "trend_direction": "up",
                "growth_rate": 0.3
            },
            competitor_data={
                "competitor_count": 15
            },
            recommendations=[]
        )
        
        result = await agent._generate_insights(state)
        
        assert "research_data" in result
        assert "insights" in result["research_data"]
        assert "market_opportunities" in result["research_data"]["insights"]
        assert "risk_factors" in result["research_data"]["insights"]
        assert "key_metrics" in result["research_data"]["insights"]
    
    @pytest.mark.asyncio
    async def test_provide_recommendations(self, agent):
        """Test recommendation generation."""
        state = AgentState(
            messages=[HumanMessage(content="Research request")],
            research_data={
                "insights": {
                    "market_opportunities": ["High growth potential"],
                    "key_metrics": {"growth_rate": 0.25}
                }
            },
            market_analysis={},
            trend_insights={},
            competitor_data={},
            recommendations=[]
        )
        
        result = await agent._provide_recommendations(state)
        
        assert "recommendations" in result
        assert len(result["recommendations"]) > 0
        assert "messages" in result
        assert len(result["messages"]) == 2  # Original + AI response
    
    @pytest.mark.asyncio
    async def test_full_workflow(self, agent):
        """Test the complete agent workflow."""
        # Mock all tool responses
        agent.tools["list_markets"].invoke.return_value = {
            "markets": [{"id": "market_1", "name": "Electronics Market"}],
            "pagination": {"total_count": 1}
        }
        
        agent.tools["get_product_detail"].invoke.return_value = {
            "product_id": "product_123",
            "title": "Test Product"
        }
        
        agent.tools["analyze_sales_volume"].invoke.return_value = {
            "sales_volume_trends": {"trend_direction": "up", "growth_rate": 0.2}
        }
        
        agent.tools["analyze_competitors"].invoke.return_value = {
            "competitor_count": 10,
            "competitive_positioning": {"overall_position": "medium"}
        }
        
        # Run the agent
        response = await agent.run("Research the wireless earbuds market for dropshipping opportunities")
        
        # Verify response
        assert isinstance(response, str)
        assert "DS Product Research Analysis Report" in response
        assert "Market Analysis" in response
        assert "Trend Analysis" in response
        assert "Competitor Analysis" in response
        assert "Recommendations" in response
    
    @pytest.mark.asyncio
    async def test_error_handling(self, agent):
        """Test error handling in agent workflow."""
        # Mock tool failure
        agent.tools["list_markets"].invoke.side_effect = Exception("Tool error")
        
        state = AgentState(
            messages=[],
            research_data={},
            market_analysis={},
            trend_insights={},
            competitor_data={},
            recommendations=[]
        )
        
        result = await agent._research_markets(state)
        
        assert "market_analysis" in result
        assert "error" in result["market_analysis"]
        assert "Tool error" in result["market_analysis"]["error"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
