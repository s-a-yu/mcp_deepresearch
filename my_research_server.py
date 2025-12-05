"""
My Research Server - Learning MCP from Scratch

This is a simplified research server to learn MCP concepts.
We'll start with mock tools and gradually add real AI.
"""

import asyncio
import logging
from fastmcp import FastMCP

# Configure logging so we can see what's happening
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(name)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("my-research-server")

# NOTE: In this version of FastMCP, background tasks are enabled by default
# The experimental settings (enable_docket, enable_tasks) have been removed
# Background tasks now work automatically when you use task=True

# Create the MCP server
# This object will expose tools that clients can call
mcp = FastMCP(
    name="my-research-server",
    instructions="A simple research server for learning MCP",
)


# ============================================================================
# STEP 1: Simple Synchronous Tool (No Background Task)
# ============================================================================

@mcp.tool()
async def simple_greeting(name: str) -> str:
    """
    A simple tool that returns immediately.

    Args:
        name: The name to greet

    Returns:
        str: A greeting message
    """
    logger.info(f"simple_greeting called with name='{name}'")
    return f"Hello, {name}! Welcome to MCP."


# ============================================================================
# STEP 2: Long-Running Tool (Background Task)
# ============================================================================

@mcp.tool(task=True)  # The task=True makes this a background task
async def long_operation(duration: int, operation_name: str) -> dict:
    """
    A long-running operation that demonstrates background tasks.

    This shows why task=True is important:
    - Client can disconnect and reconnect
    - Can poll status while running
    - Result persists after completion

    Args:
        duration: How long to run (seconds)
        operation_name: Name of the operation for logging

    Returns:
        dict: Result with timing information
    """
    logger.info(f"long_operation started: '{operation_name}' for {duration}s")

    # Simulate work being done
    await asyncio.sleep(duration)

    result = {
        "operation": operation_name,
        "duration": duration,
        "status": "completed",
        "message": f"Operation '{operation_name}' completed successfully"
    }

    logger.info(f"long_operation completed: '{operation_name}'")
    return result


# ============================================================================
# STEP 3: Research Planning (Mock - No AI Yet)
# ============================================================================

@mcp.tool()
async def plan_my_research(question: str) -> dict:
    """
    Create a research plan for a question.

    This is a MOCK version - just returns a simple plan.
    Later we'll replace this with real AI (Claude).

    Args:
        question: The research question

    Returns:
        dict: Research plan with search steps
    """
    logger.info(f"Planning research for: '{question}'")

    # Mock plan - in real version, Claude will generate this
    plan = {
        "question": question,
        "search_steps": [
            f"Search for: {question} overview",
            f"Search for: {question} latest developments",
            f"Search for: {question} use cases",
        ],
        "summary": f"This is a mock plan for: {question}",
        "analysis_instructions": "Synthesize the search results into a comprehensive report.",
    }

    logger.info(f"Plan created with {len(plan['search_steps'])} steps")
    return plan


# ============================================================================
# STEP 4: Web Search (Mock - No Real Search Yet)
# ============================================================================

@mcp.tool(task=True)  # Background task because searches can take time
async def search_web(search_query: str) -> str:
    """
    Perform a web search.

    This is a MOCK version - simulates search with delay.
    Later we'll add real web search (using pydantic_ai or other tools).

    Args:
        search_query: What to search for

    Returns:
        str: Search results
    """
    logger.info(f"Starting web search: '{search_query}'")

    # Simulate search taking time (2-4 seconds)
    await asyncio.sleep(3)

    # Mock results
    result = f"""
    Search Results for: "{search_query}"
    =====================================

    Result 1: Overview of {search_query}
    - This is a mock search result
    - In real version, this would come from actual web search
    - Using Gemini with WebSearchTool or similar

    Result 2: Latest developments in {search_query}
    - Mock data point A
    - Mock data point B
    - Mock data point C

    Result 3: Use cases for {search_query}
    - Example use case 1
    - Example use case 2
    """

    logger.info(f"Web search completed: '{search_query}'")
    return result


# ============================================================================
# STEP 5: Analysis (Mock - No AI Yet)
# ============================================================================

@mcp.tool(task=True)  # Background task because analysis can take time
async def analyze_results(question: str, search_results: list[str]) -> str:
    """
    Analyze search results and generate a report.

    This is a MOCK version - just combines results.
    Later we'll replace with real AI analysis (Claude).

    Args:
        question: Original research question
        search_results: List of search result strings

    Returns:
        str: Final research report
    """
    logger.info(f"Starting analysis for: '{question}'")
    logger.info(f"Analyzing {len(search_results)} search results")

    # Simulate analysis taking time
    await asyncio.sleep(2)

    # Mock analysis - just combine results
    report = f"""
    RESEARCH REPORT
    ===============

    Question: {question}

    Summary:
    This is a mock analysis combining {len(search_results)} search results.
    In the real version, Claude will synthesize insights from all searches.

    Search Results:
    """

    for i, result in enumerate(search_results, 1):
        report += f"\n\n--- Source {i} ---\n{result[:200]}..."

    report += """

    Conclusion:
    This mock report shows the structure. Real version will have:
    - Deep insights synthesized by Claude
    - Key findings extracted from searches
    - Actionable recommendations
    """

    logger.info("Analysis completed")
    return report


# ============================================================================
# Run the Server
# ============================================================================

if __name__ == "__main__":
    logger.info("Starting My Research Server...")
    logger.info("Tools available:")
    logger.info("  - simple_greeting: Test basic tool calling")
    logger.info("  - long_operation: Test background tasks")
    logger.info("  - plan_my_research: Create research plan (mock)")
    logger.info("  - search_web: Perform web search (mock)")
    logger.info("  - analyze_results: Analyze and synthesize (mock)")

    # Run the server with stdio transport
    # This means it communicates via standard input/output
    mcp.run(transport="stdio")
