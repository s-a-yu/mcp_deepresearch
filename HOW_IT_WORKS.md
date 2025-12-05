# How Deep Research Works - Visual Guide

This document explains the deep research system visually, step by step.

## The Big Picture

```
You ask a question
        ↓
   [AI Plans]
        ↓
 [AI Searches] × N (parallel!)
        ↓
  [AI Analyzes]
        ↓
  You get a report
```

**Total time:** 2-6 minutes (not 10-30 minutes, thanks to parallelism!)

## Step-by-Step Flow

### Step 0: You Ask a Question

```
User: "What are the latest developments in MCP?"
  ↓
Client launches research workflow
```

### Step 1: Planning (5-10 seconds)

```
Client                          Server                    AI (Claude)
  │                               │                            │
  ├─ call_tool("plan_research")──→│                            │
  │                               ├─ planning_agent.run() ────→│
  │                               │                            │
  │                               │  "Analyze query and        │
  │                               │   create search plan"      │
  │                               │                            │
  │                               │←───── ResearchPlan ────────┤
  │                               │  {                          │
  │                               │    summary: "...",          │
  │                               │    search_steps: [          │
  │                               │      "MCP protocol",        │
  │                               │      "MCP servers",         │
  │                               │      "MCP use cases"        │
  │                               │    ]                        │
  │                               │  }                          │
  │←──── Plan ────────────────────┤                            │
  │                               │                            │
```

**Result:** 3 search steps to perform

### Step 2: Parallel Search (30-60 seconds total)

This is where the magic happens - all searches run **at the same time**!

```
Client                          Server                         AI (Gemini)
  │                               │                                 │
  ├─ call_tool("search", step1, task=True) ──→│                    │
  ├─ call_tool("search", step2, task=True) ──→│                    │
  ├─ call_tool("search", step3, task=True) ──→│                    │
  │                               │                                 │
  │  All 3 tasks launched!        ├─ Task 1: search_agent.run() ───→│
  │  Now wait with gather()       ├─ Task 2: search_agent.run() ───→│
  │                               ├─ Task 3: search_agent.run() ───→│
  │                               │                                 │
  │                               │  Gemini uses WebSearchTool      │
  │                               │  to find information            │
  │                               │                                 │
  │                               │←─ Task 1 result ─────────────────┤
  │                               │←─ Task 2 result ─────────────────┤
  │                               │←─ Task 3 result ─────────────────┤
  │                               │                                 │
  │←──── All results ─────────────┤                                 │
  │                               │                                 │
```

**Key insight:** 3 searches at 60s each = **60s total** (not 180s!)

### Step 3: Analysis (1-5 minutes)

```
Client                          Server                    AI (Claude)
  │                               │                            │
  ├─ call_tool("analyze",─────────→│                            │
  │    results=all_searches,      │                            │
  │    task=True)                 │                            │
  │                               ├─ analysis_agent.run() ────→│
  │                               │                            │
  │                               │  Input: Question +         │
  │                               │         All search results │
  │                               │                            │
  │                               │  Claude synthesizes:       │
  │                               │  - Key findings            │
  │                               │  - Patterns                │
  │                               │  - Insights                │
  │                               │  - Conclusions             │
  │                               │                            │
  │                               │←───── Report ──────────────┤
  │                               │  (2000+ word analysis)     │
  │←──── Final report ────────────┤                            │
  │                               │                            │
```

**Result:** Comprehensive research report

### Step 4: Display Results

```
Client displays report to user:

RESEARCH REPORT
===============

Question: What are the latest developments in MCP?

Executive Summary:
[AI-generated summary...]

Key Findings:
1. [Finding from searches...]
2. [Finding from searches...]

Technical Details:
[Detailed analysis...]

Conclusion:
[AI-generated conclusion...]
```

## Timing Breakdown

### Sequential Approach (OLD WAY)
```
Plan:     10s
Search 1: 60s ─┐
Search 2: 60s  ├─ Sequential = 180s
Search 3: 60s ─┘
Analyze: 120s
────────────
Total:   370s (6+ minutes)
```

### Parallel Approach (MCP WAY)
```
Plan:     10s
         ┌─ Search 1: 60s ─┐
         ├─ Search 2: 60s  ├─ Parallel = 60s
         └─ Search 3: 60s ─┘
Analyze: 120s
────────────
Total:   190s (~3 minutes)

Speedup: 1.95x faster!
```

## Task Lifecycle Visualization

### Background Task States

```
               call_tool(..., task=True)
                         │
                         ↓
                   ┌──────────┐
                   │submitted │
                   └──────────┘
                         │
                    starts executing
                         │
                         ↓
                   ┌──────────┐
                   │ working  │←──┐
                   └──────────┘   │
                         │        │
                    can poll status
                         │        │
                         ↓        │
                   still working?─┘
                         │
                    completes
                         │
                         ↓
                   ┌──────────┐
                   │completed │
                   └──────────┘
                         │
                    get result
                         │
                         ↓
                   result.data
```

### Polling Pattern

```python
# Client code
task = await client.call_tool("search", {...}, task=True)

# Task immediately returns (not waiting for completion)
print(f"Task started: {task.task_id}")

# Poll status while it runs
while True:
    status = await task.status()
    print(f"Status: {status.status}")  # "submitted" → "working" → "completed"

    if status.status == "completed":
        break

    await asyncio.sleep(1)  # Check every second

# Get the result
result = await task.result()
print(result.data)
```

## Parallel Execution Visualization

### How asyncio.gather() Works

```
# Code
task1 = await client.call_tool("search", {"terms": "A"}, task=True)  # Returns immediately
task2 = await client.call_tool("search", {"terms": "B"}, task=True)  # Returns immediately
task3 = await client.call_tool("search", {"terms": "C"}, task=True)  # Returns immediately

results = await asyncio.gather(task1, task2, task3)  # Waits for all

# Timeline
Time →
0s   ├─ Task1 starts ──────────────────────────────→ Task1 done (60s)
0s   ├─ Task2 starts ──────────────────────→ Task2 done (60s)
0s   ├─ Task3 starts ────────→ Task3 done (60s)
     │
60s  └─ All done! gather() returns

Total: 60s (max of all tasks)
Not:   180s (sum of all tasks)
```

## MCP Protocol Layer

### What Happens Under the Hood

```
Your Code                     FastMCP                      MCP Protocol
    │                            │                              │
    │ call_tool()                │                              │
    ├───────────────────────────→│                              │
    │                            │ tools/call                   │
    │                            ├─────────────────────────────→│
    │                            │                              │
    │                            │ {                            │
    │                            │   method: "tools/call",      │
    │                            │   params: {                  │
    │                            │     name: "search_web",      │
    │                            │     arguments: {...}         │
    │                            │   }                          │
    │                            │ }                            │
    │                            │                              │
    │                            │ task created                 │
    │                            │←─────────────────────────────┤
    │                            │ {                            │
    │                            │   task_id: "abc123",         │
    │                            │   status: "submitted"        │
    │                            │ }                            │
    │  Task object               │                              │
    │←───────────────────────────┤                              │
    │                            │                              │
    │ task.status()              │                              │
    ├───────────────────────────→│                              │
    │                            │ tasks/status                 │
    │                            ├─────────────────────────────→│
    │                            │ { task_id: "abc123" }        │
    │                            │                              │
    │                            │ status update                │
    │                            │←─────────────────────────────┤
    │  "working"                 │ { status: "working" }        │
    │←───────────────────────────┤                              │
    │                            │                              │
    │ task.result()              │                              │
    ├───────────────────────────→│                              │
    │                            │ tasks/result                 │
    │                            ├─────────────────────────────→│
    │                            │                              │
    │                            │ result data                  │
    │                            │←─────────────────────────────┤
    │  result.data               │                              │
    │←───────────────────────────┤                              │
    │                            │                              │
```

## Server Architecture

### FastMCP Server Internals

```
┌─────────────────────────────────────────────────────┐
│  FastMCP Server (my_research_server.py)             │
│                                                     │
│  ┌───────────────────────────────────────────────┐ │
│  │  Experimental Features (must enable!)         │ │
│  │  • enable_docket = True                       │ │
│  │  • enable_tasks = True                        │ │
│  └───────────────────────────────────────────────┘ │
│                       │                             │
│                       ↓                             │
│  ┌───────────────────────────────────────────────┐ │
│  │  Docket (Task Queue)                          │ │
│  │  • Manages task lifecycle                     │ │
│  │  • Executes tasks concurrently                │ │
│  │  • Stores results                             │ │
│  └───────────────────────────────────────────────┘ │
│                       │                             │
│                       ↓                             │
│  ┌───────────────────────────────────────────────┐ │
│  │  Tools                                        │ │
│  │                                               │ │
│  │  @mcp.tool()                                  │ │
│  │  async def quick_tool():                      │ │
│  │      return "instant"  ──→ Direct return      │ │
│  │                                               │ │
│  │  @mcp.tool(task=True)                         │ │
│  │  async def slow_tool():                       │ │
│  │      await sleep(60)   ──→ Via Docket         │ │
│  │      return "done"                            │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## AI Agent Integration

### Pydantic AI Agent Flow

```
Your MCP Tool                 Pydantic AI Agent            AI API
    │                               │                        │
    │ agent.run(query)              │                        │
    ├──────────────────────────────→│                        │
    │                               │                        │
    │                               │ Format prompt          │
    │                               │ + instructions         │
    │                               │                        │
    │                               │ API call               │
    │                               ├───────────────────────→│
    │                               │                        │
    │                               │  {                     │
    │                               │    model: "claude",    │
    │                               │    messages: [...]     │
    │                               │  }                     │
    │                               │                        │
    │                               │  AI processes          │
    │                               │                        │
    │                               │ Response               │
    │                               │←───────────────────────┤
    │                               │                        │
    │                               │ Parse response         │
    │                               │ Validate with Pydantic │
    │                               │                        │
    │  result.output                │                        │
    │←──────────────────────────────┤                        │
    │                               │                        │
```

### With Structured Outputs

```
# Define structure
class ResearchPlan(BaseModel):
    summary: str
    search_steps: list[str]

# Create agent with output type
agent = Agent(
    "anthropic:claude-sonnet-4-5",
    output_type=ResearchPlan  # ← Ensures structured output
)

# Run agent
result = await agent.run("Plan research on MCP")

# Get validated, structured result
plan: ResearchPlan = result.output
# TypeScript-like safety in Python!
```

## Client Patterns Comparison

### Pattern 1: Direct Await (Simplest)

```python
task = await client.call_tool("search", {...}, task=True)
result = await task  # Wait right here
print(result.data)
```

```
Timeline:
├─ call_tool() ──→ returns task immediately
├─ await task ───→ waits for completion (blocks here)
└─ prints result
```

### Pattern 2: Status Polling (Most Visible)

```python
task = await client.call_tool("search", {...}, task=True)

while True:
    status = await task.status()
    print(f"Status: {status.status}")
    if status.status == "completed":
        break
    await asyncio.sleep(1)

result = await task.result()
```

```
Timeline:
├─ call_tool() ──→ returns task
├─ status() ─────→ "submitted"
├─ sleep 1s
├─ status() ─────→ "working"
├─ sleep 1s
├─ status() ─────→ "working"
├─ sleep 1s
├─ status() ─────→ "completed"
└─ result() ─────→ get data
```

### Pattern 3: Fire and Forget (Most Flexible)

```python
task = await client.call_tool("search", {...}, task=True)

# Do other work
await do_something_else()
await do_more_work()

# Come back later
result = await task.result()  # Will wait if not done yet
```

```
Timeline:
├─ call_tool() ──→ returns task
├─ do other work ─────┐
├─ more work          │  Task running in background
├─ even more work     │
└─ result() ───────────┘ rejoin when needed
```

### Pattern 4: Parallel (Most Powerful)

```python
# Launch all
t1 = await client.call_tool("search", {"q": "A"}, task=True)
t2 = await client.call_tool("search", {"q": "B"}, task=True)
t3 = await client.call_tool("search", {"q": "C"}, task=True)

# Wait for all
results = await asyncio.gather(t1, t2, t3)
```

```
Timeline:
├─ Launch t1 ─────────────→│
├─ Launch t2 ─────────→│   │
├─ Launch t3 ─────→│   │   │  All running in parallel
└─ gather() waits  │   │   │
                   ↓   ↓   ↓
                   Done!
```

## Complete Example Flow

Let's trace a real research query through the entire system:

```
User: "What is FastMCP?"

1. Client starts
   └─ Creates Client(mcp)

2. Plan phase
   ├─ call_tool("plan_my_research", {"question": "What is FastMCP?"})
   ├─ Server: planning_agent.run()
   ├─ Claude: Analyzes question
   └─ Returns: {
         search_steps: [
           "FastMCP Python framework overview",
           "FastMCP features and capabilities",
           "FastMCP use cases examples"
         ]
       }

3. Search phase (PARALLEL!)
   ├─ call_tool("search_web", {"query": "FastMCP Python..."}, task=True) → Task A
   ├─ call_tool("search_web", {"query": "FastMCP features..."}, task=True) → Task B
   ├─ call_tool("search_web", {"query": "FastMCP use cases..."}, task=True) → Task C
   │
   ├─ Task A: Gemini searches web, returns results (60s)
   ├─ Task B: Gemini searches web, returns results (60s)
   └─ Task C: Gemini searches web, returns results (60s)
       │
       └─ gather() waits for all → 60s total (not 180s!)

4. Analysis phase
   ├─ call_tool("analyze_results", {
   │    "question": "What is FastMCP?",
   │    "search_results": [resultA, resultB, resultC]
   │  }, task=True)
   │
   ├─ Server: analysis_agent.run()
   ├─ Claude: Synthesizes all results
   └─ Returns: Comprehensive report

5. Display
   └─ User sees final report

Total time: ~3 minutes
Quality: AI-powered insights from multiple sources
```

## Summary

**Key Insights:**

1. **MCP enables task composition** - Small tools combine into powerful workflows
2. **Background tasks survive disconnections** - Work continues on server
3. **Parallelism is automatic** - Just use `asyncio.gather()`
4. **AI agents are composable** - Mix planning, search, and analysis agents
5. **Type safety with Pydantic** - Structured outputs prevent errors

**The Magic Formula:**

```
MCP (protocol)
  + FastMCP (framework)
  + Background Tasks (task=True)
  + Pydantic AI (agents)
  + Parallel Execution (gather)
  ═══════════════════════════
  Powerful research system!
```

Now you understand how it all works! 🎉

Next: Read [QUICKSTART.md](QUICKSTART.md) to start building.
