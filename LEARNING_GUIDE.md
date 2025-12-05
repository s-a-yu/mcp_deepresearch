# Building Your Own Deep Research Agent - Complete Guide

This guide walks you through building a deep research agent from scratch, learning MCP concepts along the way.

## What You've Built

I've created two files for you:

1. **[my_research_server.py](my_research_server.py)** - Your MCP server with 5 tools
2. **[my_research_client.py](my_research_client.py)** - A tutorial client with 4 lessons

## How to Run It

Since this project uses `uv` for dependency management, run:

```bash
# Make sure you're in the project directory
cd /Users/steph/fastmacp-tasks/fastmcp-tasks

# Run the tutorial (this will use the project's dependencies)
python3 my_research_client.py
```

If you get import errors, you may need to activate the virtual environment first. The existing project already has fastmcp installed.

## Understanding the Code

### Part 1: The Server ([my_research_server.py](my_research_server.py))

**Key Concepts:**

1. **Enable Experimental Settings** (Lines 29-30)
   ```python
   fastmcp_settings.experimental.enable_docket = True
   fastmcp_settings.experimental.enable_tasks = True
   ```
   **CRITICAL**: Without these, background tasks won't work!

2. **Create the Server** (Lines 32-36)
   ```python
   mcp = FastMCP(
       name="my-research-server",
       instructions="A simple research server for learning MCP",
   )
   ```

3. **Simple Tool - No Background Task** (Lines 44-56)
   ```python
   @mcp.tool()  # No task=True
   async def simple_greeting(name: str) -> str:
       return f"Hello, {name}!"
   ```
   Use this for **fast operations** (< 1 second)

4. **Background Task Tool** (Lines 63-92)
   ```python
   @mcp.tool(task=True)  # The magic happens here!
   async def long_operation(duration: int, operation_name: str) -> dict:
       await asyncio.sleep(duration)
       return {"status": "completed"}
   ```
   Use this for **long operations** (seconds to hours)

5. **Research Tools** (Lines 99-174)
   - `plan_my_research()` - Creates research plan (mock)
   - `search_web()` - Performs searches (mock, with task=True)
   - `analyze_results()` - Synthesizes findings (mock, with task=True)

### Part 2: The Client ([my_research_client.py](my_research_client.py))

**Lesson 1: Basic Tool Calling** (Lines 25-51)
- How to create a client
- How to call tools
- How to access results

**Lesson 2: Background Tasks** (Lines 58-99)
- Using `task=True`
- Polling task status
- Understanding task lifecycle

**Lesson 3: Parallel Tasks** (Lines 106-150)
- Launching multiple tasks
- Using `asyncio.gather()`
- Understanding parallelism speedup

**Lesson 4: Full Research Pipeline** (Lines 157-224)
- Multi-step workflow
- Task composition pattern
- Orchestrating complex operations

## The MCP Architecture

```
┌─────────────────────┐
│   Client (you)      │
│  my_research_client │
│                     │
│  - Calls tools      │
│  - Polls status     │
│  - Gets results     │
└──────────┬──────────┘
           │
           │ MCP Protocol
           │ (call_tool, get_status, etc.)
           │
┌──────────▼──────────┐
│   Server            │
│  my_research_server │
│                     │
│  - Exposes tools    │
│  - Runs tasks       │
│  - Returns results  │
└─────────────────────┘
```

## Key MCP Concepts Explained

### 1. Tools vs Background Tasks

**Regular Tool** (`@mcp.tool()`):
- Returns immediately
- Client must stay connected
- Result returned once
- Good for: Quick operations (< 1 second)

**Background Task** (`@mcp.tool(task=True)`):
- Returns task handle immediately
- Work continues on server
- Client can disconnect/reconnect
- Can poll status
- Result can be retrieved multiple times
- Good for: Long operations (seconds to hours)

### 2. The Task Lifecycle

```
submitted → working → completed
                   ↘ failed
                   ↘ cancelled
```

### 3. Client Patterns

**Pattern A: Direct Await**
```python
task = await client.call_tool("my_tool", {...}, task=True)
result = await task  # Wait for completion
```

**Pattern B: Status Polling**
```python
task = await client.call_tool("my_tool", {...}, task=True)
while True:
    status = await task.status()
    if status.status == "completed":
        break
    await asyncio.sleep(1)
result = await task.result()
```

**Pattern C: Fire and Forget**
```python
task = await client.call_tool("my_tool", {...}, task=True)
# Do other work...
# Come back later
result = await task.result()  # Will wait if not done yet
```

**Pattern D: Parallel Execution**
```python
task1 = await client.call_tool("tool1", {...}, task=True)
task2 = await client.call_tool("tool2", {...}, task=True)
task3 = await client.call_tool("tool3", {...}, task=True)

# All run in parallel!
results = await asyncio.gather(task1, task2, task3)
```

## The Research Pipeline Pattern

This is the core pattern from [deep_research_orchestrated_client.py](deep_research_orchestrated_client.py):

```python
# Step 1: Plan (fast, sync)
plan = await client.call_tool("plan_research", {"query": query})

# Step 2: Search in parallel (slow, background tasks)
searches = [
    await client.call_tool("search_web", {"terms": step}, task=True)
    for step in plan['search_steps']
]
results = await asyncio.gather(*searches)  # Parallel!

# Step 3: Analyze (slow, background task)
report = await client.call_tool("analyze_results", {
    "query": query,
    "results": results
}, task=True)
```

**Why this pattern works:**
- Planning is fast (sync tool is fine)
- Searches run in parallel (task=True + asyncio.gather)
- Analysis uses all results (task=True for long operation)
- Total time = plan + max(searches) + analysis
- Without parallelism: plan + sum(searches) + analysis

## Next Steps: Adding Real AI

Your current code has **mock tools**. To make it a real research agent, you need to:

### Step 1: Add API Keys

Create a `.env` file:
```bash
ANTHROPIC_API_KEY=your-anthropic-key-here
GEMINI_API_KEY=your-gemini-key-here
```

### Step 2: Install AI Dependencies

Add to your project:
```bash
# If using uv
uv add pydantic-ai pydantic-ai-slim[google-vertex] python-dotenv

# Or with pip
pip install pydantic-ai python-dotenv
```

### Step 3: Replace Mock Tools with Real AI

I've created [my_research_server_with_ai.py](my_research_server_with_ai.py) that shows how to:

1. **Replace `plan_my_research()`** with Claude Sonnet:
   ```python
   plan_agent = Agent("anthropic:claude-sonnet-4-5")
   result = await plan_agent.run(question)
   ```

2. **Replace `search_web()`** with Gemini + WebSearchTool:
   ```python
   search_agent = Agent(
       "google-gla:gemini-2.5-flash",
       builtin_tools=[WebSearchTool()]
   )
   result = await search_agent.run(search_query)
   ```

3. **Replace `analyze_results()`** with Claude Sonnet:
   ```python
   analysis_agent = Agent("anthropic:claude-sonnet-4-5")
   result = await analysis_agent.run(formatted_results)
   ```

See the upgrade guide below for full details!

## Upgrade Guide: From Mock to Real AI

### Option 1: Start Simple (Recommended)

Replace ONE tool at a time with real AI:

1. **Start with planning** - Replace `plan_my_research()` with Claude
2. **Test it** - Make sure planning works
3. **Add search** - Replace `search_web()` with real web search
4. **Test again** - Verify searches work
5. **Add analysis** - Replace `analyze_results()` with Claude
6. **Test complete** - Run full pipeline

### Option 2: Use the Full AI Version

I've created a complete version with real AI:

```bash
# Copy the example
cp my_research_server_with_ai.py my_research_server.py

# Add your API keys to .env
echo "ANTHROPIC_API_KEY=your-key" > .env
echo "GEMINI_API_KEY=your-key" >> .env

# Install dependencies
uv add pydantic-ai python-dotenv

# Run it
python3 my_research_client.py
```

### Option 3: Mix Mock and Real

Keep mock tools for development/testing:

```python
# Use real AI in production
USE_REAL_AI = os.getenv("USE_REAL_AI", "false") == "true"

@mcp.tool()
async def plan_my_research(question: str) -> dict:
    if USE_REAL_AI:
        return await plan_with_claude(question)
    else:
        return mock_plan(question)
```

## Common Issues & Solutions

### Issue 1: "Module not found: fastmcp"

**Solution:** This project uses uv. Make sure fastmcp is installed:
```bash
# Check if it's installed
python3 -c "import fastmcp; print(fastmcp.__version__)"

# If not, the project might need setup
cd /Users/steph/fastmacp-tasks/fastmcp-tasks
```

### Issue 2: "Tasks not running in background"

**Solution:** Check experimental settings are enabled:
```python
fastmcp_settings.experimental.enable_docket = True
fastmcp_settings.experimental.enable_tasks = True
```

### Issue 3: "Task stays in 'submitted' state"

**Solution:** The task might not be truly async. Make sure you use `await`:
```python
# Good
await asyncio.sleep(1)

# Bad (blocks!)
time.sleep(1)
```

### Issue 4: "Results not as expected"

**Solution:** Remember to access `.data`:
```python
result = await client.call_tool("my_tool", {...})
print(result.data)  # Not just 'result'
```

## Learning Resources

1. **Your Code:**
   - [my_research_server.py](my_research_server.py) - Commented server implementation
   - [my_research_client.py](my_research_client.py) - Tutorial with 4 lessons
   - [my_research_server_with_ai.py](my_research_server_with_ai.py) - Real AI version

2. **Reference Code:**
   - [deep_research_orchestrated_client.py](deep_research_orchestrated_client.py) - Real-world example
   - [deep_research_server.py](deep_research_server.py) - Production server

3. **Documentation:**
   - [README.md](README.md) - Background tasks explained
   - FastMCP GitHub: https://github.com/jlowin/fastmcp
   - MCP Specification: https://modelcontextprotocol.io

## Quick Reference

### Server Side

```python
from fastmcp import FastMCP, settings

# 1. Enable experimental features
settings.experimental.enable_docket = True
settings.experimental.enable_tasks = True

# 2. Create server
mcp = FastMCP(name="my-server")

# 3. Add tools
@mcp.tool()  # Fast operations
async def quick_tool(param: str) -> str:
    return "result"

@mcp.tool(task=True)  # Long operations
async def slow_tool(param: str) -> dict:
    await asyncio.sleep(10)
    return {"status": "done"}

# 4. Run server
mcp.run(transport="stdio")
```

### Client Side

```python
from fastmcp import Client

async with Client(server) as client:
    # Regular tool
    result = await client.call_tool("quick_tool", {"param": "value"})
    print(result.data)

    # Background task
    task = await client.call_tool("slow_tool", {"param": "value"}, task=True)
    result = await task
    print(result.data)

    # Parallel tasks
    tasks = [
        await client.call_tool("slow_tool", {"param": f"val{i}"}, task=True)
        for i in range(3)
    ]
    results = await asyncio.gather(*tasks)
```

## What Makes This Different from Regular Code?

**Regular Python Function:**
```python
def my_function(param):
    return do_work(param)

result = my_function("value")
```

**MCP Tool:**
```python
@mcp.tool()
async def my_function(param: str) -> str:
    return do_work(param)

# Can be called by ANY MCP client
# Can be called by Claude
# Can be used in multi-agent systems
# Can persist across connections
```

**The Power:**
- Your tools become **reusable AI components**
- Can be called by AI assistants
- Can be composed into larger workflows
- Support long-running operations
- Enable multi-agent coordination

## Summary

You now have:

1. ✅ **Working MCP server** with 5 tools (mock)
2. ✅ **Tutorial client** with 4 lessons
3. ✅ **Complete documentation** on how it works
4. ✅ **Upgrade path** to real AI
5. ✅ **Reference examples** from the original deep_research

**Next Steps:**
1. Run the tutorial: `python3 my_research_client.py`
2. Study each lesson to understand the concepts
3. Experiment with the code
4. Upgrade one tool at a time to use real AI
5. Build your own research workflow!

**Key Takeaway:**
> MCP lets you turn Python functions into reusable AI tools that support long-running operations, can be called by AI assistants, and enable complex multi-agent workflows.

Happy building! 🚀
