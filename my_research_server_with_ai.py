"""
My Research Server - WITH REAL AI

This is the upgraded version with real AI agents.
Compare this with my_research_server.py to see what changed.

SETUP REQUIRED:
1. Create .env file with your API keys:
   ANTHROPIC_API_KEY=your-anthropic-key
   GEMINI_API_KEY=your-gemini-key

2. Install dependencies:
   uv add pydantic-ai python-dotenv
   # or: pip install pydantic-ai python-dotenv
"""

import asyncio
import logging
import os
from typing import Optional

from dotenv import load_dotenv
from fastmcp import FastMCP
from pydantic import BaseModel, Field
from pydantic_ai import Agent, WebSearchTool
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load environment variables from .env
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(name)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("my-research-server-ai")


# ============================================================================
# Configuration
# ============================================================================

class Settings(BaseSettings):
    """Load settings from .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    anthropic_api_key: str = Field(
        ...,
        description="Anthropic API key for Claude",
    )
    gemini_api_key: str = Field(
        ...,
        description="Gemini API key for search",
    )


# Try to load settings
try:
    settings = Settings()
    logger.info("✓ API keys loaded from .env")
except Exception as e:
    logger.error("❌ Failed to load API keys from .env")
    logger.error(f"   Error: {e}")
    logger.error("")
    logger.error("Setup instructions:")
    logger.error("  1. Create .env file")
    logger.error("  2. Add API keys:")
    logger.error("     ANTHROPIC_API_KEY=your-key")
    logger.error("     GEMINI_API_KEY=your-key")
    logger.error("  3. Install: uv add pydantic-ai python-dotenv")
    logger.error("")
    logger.error("Or use my_research_server.py (no API keys needed)")
    exit(1)


# ============================================================================
# MCP Background Tasks
# ============================================================================

# NOTE: In this version of FastMCP, background tasks are enabled by default
# The experimental settings have been removed - tasks work automatically with task=True

# Create the MCP server
mcp = FastMCP(
    name="my-research-server-ai",
    instructions="Research server with real AI agents (Claude + Gemini)",
)


# ============================================================================
# Data Models for Structured Outputs
# ============================================================================

class SearchStep(BaseModel):
    """A single search step in the research plan."""
    search_terms: str


class ResearchPlan(BaseModel):
    """Structured research plan from Claude."""

    summary: str = Field(
        description="Brief summary of the research plan"
    )

    search_steps: list[SearchStep] = Field(
        description="List of search steps to perform (max 5)",
        max_length=5
    )

    analysis_instructions: str = Field(
        description="Instructions for analyzing the search results"
    )


# ============================================================================
# AI Agents with Pydantic AI
# ============================================================================

# Planning Agent - Uses Claude Sonnet for strategic planning
planning_agent = Agent(
    "anthropic:claude-sonnet-4-5",
    instructions="""
    You are a research planning expert. Analyze the user's question and create
    a comprehensive research plan.

    Your plan should:
    - Break down the question into 3-5 focused search queries
    - Cover different aspects of the topic
    - Be specific and actionable
    - Provide clear analysis instructions

    Keep search terms concise and focused.
    """,
    output_type=ResearchPlan,
    name="planning_agent",
)

# Search Agent - Uses Gemini with web search capability
search_agent = Agent(
    "google-gla:gemini-2.5-flash",
    instructions="""
    You are a web research expert. Perform thorough web searches and provide
    detailed, accurate summaries of your findings.

    For each search:
    - Find the most relevant and recent information
    - Summarize key points clearly
    - Include specific facts and data when available
    - Note the sources of information
    """,
    builtin_tools=[WebSearchTool()],
    name="search_agent",
)

# Analysis Agent - Uses Claude Sonnet for synthesis
analysis_agent = Agent(
    "anthropic:claude-sonnet-4-5",
    instructions="""
    You are a research analyst. Synthesize information from multiple search
    results into a comprehensive, well-organized report.

    Your report should:
    - Provide a clear executive summary
    - Organize findings logically
    - Highlight key insights and patterns
    - Note any conflicting information
    - Provide actionable conclusions

    Be thorough but concise. Focus on answering the original question.
    """,
    name="analysis_agent",
)


# ============================================================================
# MCP Tools - Now with Real AI!
# ============================================================================

@mcp.tool()
async def simple_greeting(name: str) -> str:
    """
    A simple greeting tool (no AI needed).

    Args:
        name: Name to greet

    Returns:
        str: Greeting message
    """
    logger.info(f"Greeting: {name}")
    return f"Hello, {name}! I'm your AI research assistant."


@mcp.tool()
async def plan_my_research(question: str) -> dict:
    """
    Create a research plan using Claude Sonnet.

    This replaces the mock version with REAL AI planning.

    Args:
        question: The research question

    Returns:
        dict: Structured research plan with search steps
    """
    logger.info(f"Planning research with Claude: '{question}'")

    # Call Claude to generate the plan
    result = await planning_agent.run(question)
    plan = result.output

    logger.info(f"✓ Plan created with {len(plan.search_steps)} search steps")
    for i, step in enumerate(plan.search_steps, 1):
        logger.info(f"  Step {i}: {step.search_terms}")

    return {
        "question": question,
        "summary": plan.summary,
        "search_steps": [step.search_terms for step in plan.search_steps],
        "analysis_instructions": plan.analysis_instructions,
    }


@mcp.tool(task=True)
async def search_web(search_query: str) -> str:
    """
    Perform REAL web search using Gemini + WebSearchTool.

    This is a background task because searches can take 10-60 seconds.

    Args:
        search_query: What to search for

    Returns:
        str: Detailed search results and analysis
    """
    logger.info(f"Starting web search with Gemini: '{search_query}'")

    # Call Gemini to perform the search
    # It will automatically use WebSearchTool to find information
    result = await search_agent.run(search_query)

    logger.info(f"✓ Search completed: '{search_query}' ({len(result.output)} chars)")
    return result.output


@mcp.tool(task=True)
async def analyze_results(question: str, search_results: list[str]) -> str:
    """
    Analyze search results using Claude Sonnet.

    This is a background task because analysis can take 1-5 minutes.

    Args:
        question: Original research question
        search_results: List of search result strings

    Returns:
        str: Comprehensive research report
    """
    logger.info(f"Starting analysis with Claude: '{question}'")
    logger.info(f"Analyzing {len(search_results)} search results")

    # Format the results for Claude
    formatted_input = f"""
    Research Question: {question}

    Search Results:
    """

    for i, result in enumerate(search_results, 1):
        formatted_input += f"\n\n--- Search Result {i} ---\n{result}"

    formatted_input += "\n\nPlease analyze these results and generate a comprehensive report."

    # Call Claude to analyze
    result = await analysis_agent.run(formatted_input)

    logger.info(f"✓ Analysis completed ({len(result.output)} chars)")
    return result.output


@mcp.tool(task=True)
async def long_operation(duration: int, operation_name: str) -> dict:
    """
    Demo tool for testing background tasks (no AI).

    Args:
        duration: How long to run (seconds)
        operation_name: Name for logging

    Returns:
        dict: Operation result
    """
    logger.info(f"Starting operation: '{operation_name}' for {duration}s")
    await asyncio.sleep(duration)
    logger.info(f"✓ Operation completed: '{operation_name}'")

    return {
        "operation": operation_name,
        "duration": duration,
        "status": "completed",
        "message": f"Operation '{operation_name}' completed successfully"
    }


# ============================================================================
# Run the Server
# ============================================================================

if __name__ == "__main__":
    logger.info("=" * 80)
    logger.info("My Research Server - WITH REAL AI")
    logger.info("=" * 80)
    logger.info("Tools available:")
    logger.info("  ✓ simple_greeting - Basic greeting")
    logger.info("  ✓ plan_my_research - AI planning with Claude Sonnet")
    logger.info("  ✓ search_web - Real web search with Gemini + WebSearchTool")
    logger.info("  ✓ analyze_results - AI synthesis with Claude Sonnet")
    logger.info("  ✓ long_operation - Background task demo")
    logger.info("=" * 80)

    # Run the server
    mcp.run(transport="stdio")
