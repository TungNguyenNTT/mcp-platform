"""
Market Intelligence LangGraph Agent Integration Tests

Tests the integration between Market Intelligence MCP server and LangGraph agent.
"""

import asyncio
import os
import pytest
import time
from unittest.mock import Mock, patch

from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI

# Add project root to path
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from components.mcp.market_intelligence_langgraph.core import (
    MarketIntelligenceAgent,
    MarketIntelligenceState,
    create_market_intelligence_agent
)


class TestMarketIntelligenceAgent:
    """Test cases for Market Intelligence LangGraph agent."""
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM for testing."""
        return Mock(spec=ChatOpenAI)
    
    @pytest.fixture
    def mock_tools(self):
        """Mock MCP tools for testing."""
        return [
            Mock(name="analyze_market_trends"),
            Mock(name="track_competitors"),
            Mock(name="identify_market_niches"),
            Mock(name="assess_market_potential"),
            Mock(name="analyze_market_sentiment")
        ]
    
    @pytest.fixture
    def agent(self, mock_llm, mock_tools):
        """Create Market Intelligence agent for testing."""
        return MarketIntelligenceAgent(llm=mock_llm, tools=mock_tools)
    
    def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent.llm is not None
        assert len(agent.tools) == 5
        assert agent.tool_node is not None
        assert agent.graph is not None
    
    def test_classify_request_type(self, agent):
        """Test request type classification."""
        # Test trend analysis
        assert agent._classify_request_type("analyze market trends") == "trend_analysis"
        assert agent._classify_request_type("forecast market growth") == "trend_analysis"
        
        # Test competitor tracking
        assert agent._classify_request_type("track competitors") == "competitor_tracking"
        assert agent._classify_request_type("monitor competitor pricing") == "competitor_tracking"
        
        # Test niche identification
        assert agent._classify_request_type("identify market niches") == "niche_identification"
        assert agent._classify_request_type("find opportunities") == "niche_identification"
        
        # Test market sizing
        assert agent._classify_request_type("assess market potential") == "market_sizing"
        assert agent._classify_request_type("market size analysis") == "market_sizing"
        
        # Test sentiment analysis
        assert agent._classify_request_type("analyze market sentiment") == "sentiment_analysis"
        assert agent._classify_request_type("consumer perception") == "sentiment_analysis"
    
    def test_extract_categories(self, agent):
        """Test category extraction."""
        # Test technology
        categories = agent._extract_categories("analyze tech trends in AI and software")
        assert "technology" in categories
        
        # Test sustainability
        categories = agent._extract_categories("eco-friendly products and green technology")
        assert "sustainability" in categories
        
        # Test fashion
        categories = agent._extract_categories("fashion trends and clothing market")
        assert "fashion" in categories
        
        # Test multiple categories
        categories = agent._extract_categories("tech and fashion trends")
        assert "technology" in categories
        assert "fashion" in categories
    
    def test_extract_time_periods(self, agent):
        """Test time period extraction."""
        # Test 7 days
        periods = agent._extract_time_periods("analyze trends for the last 7 days")
        assert "7d" in periods
        
        # Test 30 days
        periods = agent._extract_time_periods("past month analysis")
        assert "30d" in periods
        
        # Test 90 days
        periods = agent._extract_time_periods("quarterly trends")
        assert "90d" in periods
        
        # Test 1 year
        periods = agent._extract_time_periods("yearly analysis")
        assert "1y" in periods
    
    def test_extract_geographic_scope(self, agent):
        """Test geographic scope extraction."""
        # Test global
        scope = agent._extract_geographic_scope("global market analysis")
        assert scope == "global"
        
        # Test US
        scope = agent._extract_geographic_scope("US market trends")
        assert scope == "us"
        
        # Test Europe
        scope = agent._extract_geographic_scope("European market analysis")
        assert scope == "europe"
        
        # Test Asia
        scope = agent._extract_geographic_scope("Asian market trends")
        assert scope == "asia"
    
    def test_determine_analysis_depth(self, agent):
        """Test analysis depth determination."""
        # Test deep analysis
        depth = agent._determine_analysis_depth("detailed comprehensive analysis")
        assert depth == "deep"
        
        # Test shallow analysis
        depth = agent._determine_analysis_depth("quick brief summary")
        assert depth == "shallow"
        
        # Test medium analysis
        depth = agent._determine_analysis_depth("market analysis")
        assert depth == "medium"
    
    def test_recommend_tools(self, agent):
        """Test tool recommendation."""
        # Test trend analysis
        context = {"request_type": "trend_analysis", "analysis_depth": "medium"}
        tools = agent._recommend_tools(context)
        assert "analyze_market_trends" in tools
        
        # Test competitor tracking
        context = {"request_type": "competitor_tracking", "analysis_depth": "medium"}
        tools = agent._recommend_tools(context)
        assert "track_competitors" in tools
        
        # Test deep analysis
        context = {"request_type": "general_analysis", "analysis_depth": "deep"}
        tools = agent._recommend_tools(context)
        assert "analyze_market_trends" in tools
        assert "assess_market_potential" in tools
        assert "analyze_market_sentiment" in tools
    
    def test_create_tool_message(self, agent):
        """Test tool message creation."""
        context = {
            "categories": ["technology"],
            "time_periods": ["30d"],
            "geographic_scope": "global"
        }
        
        # Test trend analysis message
        message = agent._create_tool_message("analyze_market_trends", context)
        assert "technology" in message.content
        assert "30d" in message.content
        
        # Test competitor tracking message
        message = agent._create_tool_message("track_competitors", context)
        assert "competitors" in message.content.lower()
        
        # Test niche identification message
        message = agent._create_tool_message("identify_market_niches", context)
        assert "niches" in message.content.lower()
    
    def test_create_synthesis_prompt(self, agent):
        """Test synthesis prompt creation."""
        context = {
            "request_type": "trend_analysis",
            "categories": ["technology"]
        }
        
        tool_results = [
            {
                "tool": "analyze_market_trends",
                "result": {"trends": ["AI growth", "Cloud adoption"]},
                "status": "success"
            }
        ]
        
        prompt = agent._create_synthesis_prompt(context, tool_results)
        assert "trend_analysis" in prompt
        assert "technology" in prompt
        assert "analyze_market_trends" in prompt
        assert "Executive Summary" in prompt
    
    def test_create_basic_synthesis(self, agent):
        """Test basic synthesis creation."""
        tool_results = [
            {
                "tool": "analyze_market_trends",
                "result": {"trends": ["AI growth"]},
                "status": "success"
            }
        ]
        
        synthesis = agent._create_basic_synthesis(tool_results)
        assert "Market Intelligence Analysis" in synthesis
        assert "analyze_market_trends" in synthesis
        assert "Summary" in synthesis
    
    @pytest.mark.asyncio
    async def test_analyze_request(self, agent):
        """Test request analysis."""
        state = MarketIntelligenceState(
            messages=[HumanMessage(content="Analyze market trends in technology")],
            market_context={},
            analysis_results={},
            current_tool=None,
            error_count=0,
            max_retries=3,
            analysis_context={}
        )
        
        result = await agent._analyze_request(state)
        
        assert "market_context" in result
        assert result["market_context"]["request_type"] == "trend_analysis"
        assert "technology" in result["market_context"]["categories"]
        assert "analysis_context" in result
    
    @pytest.mark.asyncio
    async def test_execute_tools(self, agent):
        """Test tool execution."""
        state = MarketIntelligenceState(
            messages=[HumanMessage(content="Analyze market trends")],
            market_context={
                "request_type": "trend_analysis",
                "categories": ["technology"]
            },
            analysis_results={},
            current_tool=None,
            error_count=0,
            max_retries=3,
            analysis_context={
                "recommended_tools": ["analyze_market_trends"]
            }
        )
        
        result = await agent._execute_tools(state)
        
        assert len(result["messages"]) > 1  # Should have added tool messages
        assert result["error_count"] == 0
    
    @pytest.mark.asyncio
    async def test_synthesize_results(self, agent):
        """Test result synthesis."""
        # Mock LLM response
        mock_response = Mock()
        mock_response.content = "## Market Analysis\n\nKey findings: AI growth is accelerating..."
        agent.llm.ainvoke = Mock(return_value=mock_response)
        
        state = MarketIntelligenceState(
            messages=[
                HumanMessage(content="Analyze market trends"),
                AIMessage(content="Tool execution completed")
            ],
            market_context={
                "request_type": "trend_analysis",
                "categories": ["technology"]
            },
            analysis_results={},
            current_tool=None,
            error_count=0,
            max_retries=3,
            analysis_context={
                "recommended_tools": ["analyze_market_trends"]
            }
        )
        
        result = await agent._synthesize_results(state)
        
        assert "analysis_results" in result
        assert "synthesis" in result["analysis_results"]
        assert "Market Analysis" in result["analysis_results"]["synthesis"]
        assert len(result["messages"]) > 2  # Should have added synthesis message
    
    @pytest.mark.asyncio
    async def test_handle_error(self, agent):
        """Test error handling."""
        state = MarketIntelligenceState(
            messages=[HumanMessage(content="Test message")],
            market_context={},
            analysis_results={},
            current_tool=None,
            error_count=2,
            max_retries=3,
            analysis_context={}
        )
        
        result = await agent._handle_error(state)
        
        assert result["error_count"] == 2  # Should not increment
        assert len(result["messages"]) > 0  # Should have error message
    
    @pytest.mark.asyncio
    async def test_agent_invocation(self, agent):
        """Test full agent invocation."""
        # Mock LLM response
        mock_response = Mock()
        mock_response.content = "## Market Analysis\n\nBased on the analysis..."
        agent.llm.ainvoke = Mock(return_value=mock_response)
        
        input_data = {
            "messages": [HumanMessage(content="Analyze market trends in technology")]
        }
        
        result = await agent.ainvoke(input_data)
        
        assert "messages" in result
        assert len(result["messages"]) > 1
        assert any("Market Analysis" in msg.content for msg in result["messages"] if hasattr(msg, 'content'))


class TestMarketIntelligenceAgentIntegration:
    """Integration tests for Market Intelligence agent."""
    
    @pytest.mark.asyncio
    async def test_create_agent_with_mcp_tools(self):
        """Test creating agent with MCP tools."""
        # Mock MCP tools loading
        with patch('components.mcp.market_intelligence_langgraph.core.get_mcp_tools') as mock_get_tools:
            mock_tools = [Mock(name=f"tool_{i}") for i in range(5)]
            mock_get_tools.return_value = mock_tools
            
            agent = await create_market_intelligence_agent()
            
            assert agent is not None
            assert len(agent.tools) == 5
            mock_get_tools.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_agent_without_mcp_tools(self):
        """Test creating agent when MCP tools fail to load."""
        # Mock MCP tools loading failure
        with patch('components.mcp.market_intelligence_langgraph.core.get_mcp_tools') as mock_get_tools:
            mock_get_tools.side_effect = Exception("MCP tools failed")
            
            agent = await create_market_intelligence_agent()
            
            assert agent is not None
            assert len(agent.tools) == 0  # Should have no tools on failure
    
    @pytest.mark.asyncio
    async def test_agent_error_handling(self, agent):
        """Test agent error handling."""
        # Mock tool execution failure
        agent.tool_node = None  # Simulate no tools available
        
        input_data = {
            "messages": [HumanMessage(content="Analyze market trends")]
        }
        
        result = await agent.ainvoke(input_data)
        
        assert "messages" in result
        assert len(result["messages"]) > 0
        # Should handle error gracefully


class TestMarketIntelligenceAgentScenarios:
    """Test scenarios for Market Intelligence agent."""
    
    @pytest.fixture
    def agent_with_mock_llm(self):
        """Create agent with mocked LLM for scenario testing."""
        mock_llm = Mock(spec=ChatOpenAI)
        mock_response = Mock()
        mock_response.content = "## Market Analysis\n\nComprehensive analysis results..."
        mock_llm.ainvoke = Mock(return_value=mock_response)
        
        mock_tools = [Mock(name=f"tool_{i}") for i in range(5)]
        return MarketIntelligenceAgent(llm=mock_llm, tools=mock_tools)
    
    @pytest.mark.asyncio
    async def test_trend_analysis_scenario(self, agent_with_mock_llm):
        """Test trend analysis scenario."""
        input_data = {
            "messages": [HumanMessage(content="Analyze market trends in AI and technology for the last 30 days")]
        }
        
        result = await agent_with_mock_llm.ainvoke(input_data)
        
        assert "messages" in result
        assert len(result["messages"]) > 1
        assert any("Market Analysis" in msg.content for msg in result["messages"] if hasattr(msg, 'content'))
    
    @pytest.mark.asyncio
    async def test_competitor_tracking_scenario(self, agent_with_mock_llm):
        """Test competitor tracking scenario."""
        input_data = {
            "messages": [HumanMessage(content="Track competitors in the electronics industry and identify pricing changes")]
        }
        
        result = await agent_with_mock_llm.ainvoke(input_data)
        
        assert "messages" in result
        assert len(result["messages"]) > 1
    
    @pytest.mark.asyncio
    async def test_niche_identification_scenario(self, agent_with_mock_llm):
        """Test niche identification scenario."""
        input_data = {
            "messages": [HumanMessage(content="Identify high-potential market niches in sustainable products")]
        }
        
        result = await agent_with_mock_llm.ainvoke(input_data)
        
        assert "messages" in result
        assert len(result["messages"]) > 1
    
    @pytest.mark.asyncio
    async def test_market_sizing_scenario(self, agent_with_mock_llm):
        """Test market sizing scenario."""
        input_data = {
            "messages": [HumanMessage(content="Assess the market potential for smart home automation globally")]
        }
        
        result = await agent_with_mock_llm.ainvoke(input_data)
        
        assert "messages" in result
        assert len(result["messages"]) > 1
    
    @pytest.mark.asyncio
    async def test_sentiment_analysis_scenario(self, agent_with_mock_llm):
        """Test sentiment analysis scenario."""
        input_data = {
            "messages": [HumanMessage(content="Analyze market sentiment for electric vehicles across social media")]
        }
        
        result = await agent_with_mock_llm.ainvoke(input_data)
        
        assert "messages" in result
        assert len(result["messages"]) > 1


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
