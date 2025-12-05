"""
My Research Client - Learning How to Use MCP

This client demonstrates how to connect to an MCP server
and orchestrate a research workflow.
"""

import asyncio
import logging
from fastmcp import Client

# Import our server
from my_research_server import mcp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(name)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("my-research-client")


# ============================================================================
# LESSON 1: Basic Tool Calling
# ============================================================================

async def lesson_1_basic_tool():
    """
    Learn how to call a simple MCP tool.

    Key concepts:
    - Creating a client
    - Using async context manager (async with)
    - Calling tools with call_tool()
    - Accessing results with .data
    """
    logger.info("=" * 80)
    logger.info("LESSON 1: Basic Tool Calling")
    logger.info("=" * 80)

    # Create a client that connects to our server
    client = Client(mcp)

    # Use async context manager - handles connection lifecycle
    async with client:
        # Call the simple_greeting tool
        result = await client.call_tool("simple_greeting", {"name": "Alice"})

        # The actual return value is in result.data
        greeting = result.data
        logger.info(f"Tool returned: {greeting}")
        print(f"\n✓ {greeting}\n")


# ============================================================================
# LESSON 2: Background Tasks with Status Polling
# ============================================================================

async def lesson_2_background_tasks():
    """
    Learn how background tasks work.

    Key concepts:
    - Using task=True for long-running operations
    - Polling task status while it runs
    - Understanding task lifecycle
    """
    logger.info("=" * 80)
    logger.info("LESSON 2: Background Tasks")
    logger.info("=" * 80)

    client = Client(mcp)

    async with client:
        # Launch a background task
        # Note: task=True tells the server to run this in the background
        logger.info("Launching background task...")
        task = await client.call_tool(
            "long_operation",
            {"duration": 5, "operation_name": "demo-task"},
            task=True  # This is the magic! Makes it a background task
        )

        logger.info(f"Task launched! Task ID: {task.task_id}")
        print(f"\n✓ Task started (will run for 5 seconds)")
        print(f"  Task ID: {task.task_id}")

        # Poll status while it runs
        print("\nPolling status:")
        while True:
            status = await task.status()
            print(f"  Status: {status.status}")

            # Check if task is done
            if status.status in ["completed", "failed", "cancelled"]:
                break

            # Wait before polling again
            await asyncio.sleep(1)

        # Get the final result
        result = await task.result()
        logger.info(f"Task completed: {result.data}")
        print(f"\n✓ Task completed: {result.data['message']}\n")


# ============================================================================
# LESSON 3: Parallel Background Tasks
# ============================================================================

async def lesson_3_parallel_tasks():
    """
    Learn how to run multiple tasks in parallel.

    Key concepts:
    - Launching multiple tasks concurrently
    - Using asyncio.gather() to wait for all
    - Understanding speedup from parallelism
    """
    logger.info("=" * 80)
    logger.info("LESSON 3: Parallel Background Tasks")
    logger.info("=" * 80)

    client = Client(mcp)

    async with client:
        # Launch 3 tasks in parallel
        logger.info("Launching 3 tasks in parallel...")
        print("\n✓ Launching 3 tasks:")
        print("  - Task A: 3 seconds")
        print("  - Task B: 2 seconds")
        print("  - Task C: 1 second")

        task_a = await client.call_tool(
            "long_operation",
            {"duration": 3, "operation_name": "task-A"},
            task=True
        )
        task_b = await client.call_tool(
            "long_operation",
            {"duration": 2, "operation_name": "task-B"},
            task=True
        )
        task_c = await client.call_tool(
            "long_operation",
            {"duration": 1, "operation_name": "task-C"},
            task=True
        )

        print("\n✓ All tasks launched, waiting for completion...")

        # Wait for all tasks to complete
        # This runs in parallel! Total time = max(3, 2, 1) = ~3 seconds
        results = await asyncio.gather(task_a, task_b, task_c)

        print("\n✓ All tasks completed:")
        for i, result in enumerate(results, 1):
            print(f"  Task {i}: {result.data['message']}")

        print("\nNote: Completed in ~3 seconds (not 6) due to parallelism!\n")


# ============================================================================
# LESSON 4: Full Research Pipeline (Mock)
# ============================================================================

async def lesson_4_research_pipeline():
    """
    Learn how to orchestrate a full research workflow.

    This demonstrates the pattern from deep_research_orchestrated_client.py
    but with simpler mock tools for learning.

    Key concepts:
    - Multi-step workflows
    - Combining sync and async tools
    - Task composition pattern
    """
    logger.info("=" * 80)
    logger.info("LESSON 4: Full Research Pipeline")
    logger.info("=" * 80)

    question = "What is FastMCP and how does it work?"
    print(f"\nResearch Question: {question}\n")

    client = Client(mcp)

    async with client:
        # Step 1: Create research plan (fast, synchronous)
        print("Step 1: Creating research plan...")
        plan_result = await client.call_tool("plan_my_research", {"question": question})
        plan = plan_result.data

        print(f"✓ Plan created with {len(plan['search_steps'])} search steps:")
        for i, step in enumerate(plan['search_steps'], 1):
            print(f"  {i}. {step}")

        # Step 2: Launch parallel searches (slow, background tasks)
        print(f"\nStep 2: Launching {len(plan['search_steps'])} searches in parallel...")

        # Create search tasks for each step
        search_tasks = [
            await client.call_tool("search_web", {"search_query": step}, task=True)
            for step in plan['search_steps']
        ]

        print(f"✓ {len(search_tasks)} search tasks launched")

        # Wait for all searches to complete (runs in parallel!)
        print("  Waiting for searches to complete...")
        search_results = await asyncio.gather(*search_tasks)
        search_data = [result.data for result in search_results]

        print(f"✓ All searches completed")

        # Step 3: Analyze results (slow, background task)
        print("\nStep 3: Analyzing results...")
        analysis_task = await client.call_tool(
            "analyze_results",
            {
                "question": question,
                "search_results": search_data,
            },
            task=True
        )

        # Wait for analysis
        analysis_result = await analysis_task
        report = analysis_result.data

        # Display the report
        print("\n" + "=" * 80)
        print(report)
        print("=" * 80)


# ============================================================================
# Main: Run All Lessons
# ============================================================================

async def main():
    """Run all lessons in sequence."""
    print("\n" + "=" * 80)
    print("MY RESEARCH CLIENT - MCP TUTORIAL")
    print("=" * 80)
    print("\nThis tutorial demonstrates how to use MCP for research workflows.")
    print("We'll go through 4 lessons, building up to a full research pipeline.\n")

    # You can uncomment lessons individually to focus on specific concepts
    await lesson_1_basic_tool()
    await lesson_2_background_tasks()
    await lesson_3_parallel_tasks()
    await lesson_4_research_pipeline()

    print("\n" + "=" * 80)
    print("TUTORIAL COMPLETE!")
    print("=" * 80)
    print("\nNext steps:")
    print("  1. Replace mock tools with real AI (add Claude/Gemini)")
    print("  2. Add real web search capabilities")
    print("  3. Enhance analysis with more sophisticated prompts")
    print("  4. Add error handling and retries")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
