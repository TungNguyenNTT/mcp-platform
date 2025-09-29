"""
Enterprise Data Models LangGraph Agent

LangGraph agent for Enterprise Data Models MCP Server integration.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages

from .tools import get_enterprise_data_models_tools, get_enterprise_data_models_mcp_tools

logger = logging.getLogger(__name__)


class EnterpriseDataModelsAgent:
    """LangGraph agent for Enterprise Data Models MCP Server integration."""
    
    def __init__(
        self,
        model_name: str = "gpt-4o-mini",
        temperature: float = 0.1,
        use_mcp_server: bool = True,
        max_iterations: int = 10
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.use_mcp_server = use_mcp_server
        self.max_iterations = max_iterations
        
        # Initialize the agent
        self.agent = self._create_agent()
        
    def _create_agent(self) -> StateGraph:
        """Create the LangGraph agent with Enterprise Data Models tools."""
        
        # Get tools
        if self.use_mcp_server:
            try:
                # Try to get tools from MCP server
                tools = asyncio.run(get_enterprise_data_models_mcp_tools())
                logger.info(f"Using MCP server tools: {len(tools)} tools loaded")
            except Exception as e:
                logger.warning(f"Failed to load MCP tools, using mock tools: {e}")
                tools = get_enterprise_data_models_tools()
        else:
            tools = get_enterprise_data_models_tools()
        
        # Create tool node
        tool_node = ToolNode(tools)
        
        # Create LLM
        llm = ChatOpenAI(
            model=self.model_name,
            temperature=self.temperature,
            tools=tools
        )
        
        # Define the agent state
        def should_continue(state: Dict[str, Any]) -> str:
            """Determine whether to continue or end."""
            messages = state["messages"]
            last_message = messages[-1]
            
            # If the last message is from the AI and has tool calls, continue
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                return "tools"
            
            # Otherwise, end
            return "end"
        
        def call_model(state: Dict[str, Any]) -> Dict[str, Any]:
            """Call the LLM with the current state."""
            messages = state["messages"]
            response = llm.invoke(messages)
            return {"messages": [response]}
        
        # Create the graph
        workflow = StateGraph(
            {
                "messages": add_messages,
            }
        )
        
        # Add nodes
        workflow.add_node("agent", call_model)
        workflow.add_node("tools", tool_node)
        
        # Add edges
        workflow.add_edge("tools", "agent")
        
        # Add conditional edge
        workflow.add_conditional_edges(
            "agent",
            should_continue,
            {
                "tools": "tools",
                "end": END,
            }
        )
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        return workflow.compile()
    
    async def arun(self, message: str, **kwargs) -> str:
        """Run the agent asynchronously."""
        try:
            # Create initial state
            initial_state = {
                "messages": [HumanMessage(content=message)]
            }
            
            # Run the agent
            result = await self.agent.ainvoke(initial_state, **kwargs)
            
            # Extract the final response
            messages = result["messages"]
            if messages:
                last_message = messages[-1]
                if hasattr(last_message, 'content'):
                    return last_message.content
                else:
                    return str(last_message)
            
            return "No response generated"
            
        except Exception as e:
            logger.error(f"Error running Enterprise Data Models agent: {e}")
            return f"Error: {str(e)}"
    
    def run(self, message: str, **kwargs) -> str:
        """Run the agent synchronously."""
        return asyncio.run(self.arun(message, **kwargs))
    
    def get_available_tools(self) -> List[BaseTool]:
        """Get list of available tools."""
        if self.use_mcp_server:
            try:
                return asyncio.run(get_enterprise_data_models_mcp_tools())
            except Exception as e:
                logger.warning(f"Failed to get MCP tools: {e}")
                return get_enterprise_data_models_tools()
        else:
            return get_enterprise_data_models_tools()
    
    def get_tool_names(self) -> List[str]:
        """Get list of available tool names."""
        tools = self.get_available_tools()
        return [tool.name for tool in tools]
    
    def get_tool_descriptions(self) -> Dict[str, str]:
        """Get tool descriptions."""
        tools = self.get_available_tools()
        return {tool.name: tool.description for tool in tools}


# Convenience function for creating the agent
def create_enterprise_data_models_agent(
    model_name: str = "gpt-4o-mini",
    temperature: float = 0.1,
    use_mcp_server: bool = True,
    max_iterations: int = 10
) -> EnterpriseDataModelsAgent:
    """Create an Enterprise Data Models agent."""
    return EnterpriseDataModelsAgent(
        model_name=model_name,
        temperature=temperature,
        use_mcp_server=use_mcp_server,
        max_iterations=max_iterations
    )


# Example usage
if __name__ == "__main__":
    # Create agent
    agent = create_enterprise_data_models_agent()
    
    # Test the agent
    test_message = "Get the Product model schema and create a new product instance"
    response = agent.run(test_message)
    print(f"Agent Response: {response}")
    
    # Show available tools
    print(f"Available Tools: {agent.get_tool_names()}")
