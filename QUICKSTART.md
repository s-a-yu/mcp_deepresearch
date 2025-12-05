# Quick Start - Build Your Deep Research Agent

## 🎯 What You Have

I've created a complete learning system for you:

### 1. Tutorial Files (Start Here!)

- **[my_research_server.py](my_research_server.py)** - MCP server with 5 mock tools
- **[my_research_client.py](my_research_client.py)** - Interactive tutorial with 4 lessons
- **[LEARNING_GUIDE.md](LEARNING_GUIDE.md)** - Complete documentation

### 2. Real AI Version (When Ready)

- **[my_research_server_with_ai.py](my_research_server_with_ai.py)** - Server with Claude + Gemini

### 3. Reference Examples

- **[deep_research_orchestrated_client.py](deep_research_orchestrated_client.py)** - Production example
- **[deep_research_server.py](deep_research_server.py)** - Real-world server

## 🚀 Run the Tutorial

```bash
# Navigate to the project
cd /Users/steph/fastmacp-tasks/fastmcp-tasks

# Run the tutorial
python3 my_research_client.py
```

You'll see 4 lessons:
1. **Lesson 1** - Basic tool calling
2. **Lesson 2** - Background tasks with status polling
3. **Lesson 3** - Parallel task execution
4. **Lesson 4** - Full research pipeline

## 📚 Learning Path

### Step 1: Understand the Basics (30 minutes)

1. Read the output from running `my_research_client.py`
2. Open [my_research_server.py](my_research_server.py) and read the comments
3. Open [my_research_client.py](my_research_client.py) and study each lesson

**Key concepts to understand:**
- What is an MCP server vs client
- What is `@mcp.tool()` vs `@mcp.tool(task=True)`
- How to call tools from a client
- How background tasks work

### Step 2: Experiment (30 minutes)

**Try these modifications:**

1. **Add a new tool to the server:**
   ```python
   @mcp.tool()
   async def my_custom_tool(param: str) -> str:
       return f"You said: {param}"
   ```

2. **Call it from the client:**
   ```python
   result = await client.call_tool("my_custom_tool", {"param": "hello"})
   print(result.data)
   ```

3. **Make it a background task:**
   ```python
   @mcp.tool(task=True)
   async def my_slow_tool(duration: int) -> dict:
       await asyncio.sleep(duration)
       return {"status": "done"}
   ```

4. **Run multiple in parallel:**
   ```python
   tasks = [
       await client.call_tool("my_slow_tool", {"duration": i}, task=True)
       for i in [3, 2, 1]
   ]
   results = await asyncio.gather(*tasks)
   ```

### Step 3: Add Real AI (1 hour)

**Prerequisites:**
- Get API keys: [Anthropic](https://console.anthropic.com/) and [Google AI](https://ai.google.dev/)
- Install dependencies: `uv add pydantic-ai python-dotenv`

**Steps:**

1. **Create .env file:**
   ```bash
   ANTHROPIC_API_KEY=your-anthropic-key
   GEMINI_API_KEY=your-gemini-key
   ```

2. **Use the AI version:**
   ```bash
   cp my_research_server_with_ai.py my_research_server.py
   python3 my_research_client.py
   ```

3. **Watch it work with real AI!**

### Step 4: Customize (Ongoing)

Now build your own research agent:

- Change the prompts in the AI agents
- Add new search sources
- Customize the analysis format
- Add new tools (PDF reading, code search, etc.)
- Build your own workflow

## 🧠 Core Concepts

### MCP = Model Context Protocol

**The big idea:**
Turn Python functions into reusable AI tools that:
- Can be called by AI assistants
- Support long-running operations
- Enable multi-agent workflows
- Persist across connections

### Two Types of Tools

**1. Regular Tool (`@mcp.tool()`)**
```python
@mcp.tool()
async def quick_operation(param: str) -> str:
    return "fast result"
```
- Fast operations (< 1 second)
- Client must stay connected
- Returns result immediately

**2. Background Task (`@mcp.tool(task=True)`)**
```python
@mcp.tool(task=True)
async def slow_operation(param: str) -> str:
    await asyncio.sleep(10)
    return "slow result"
```
- Long operations (seconds to hours)
- Client can disconnect/reconnect
- Can poll status while running
- Result persists

### The Research Pattern

```python
# 1. Plan (fast)
plan = await client.call_tool("plan_research", {"query": query})

# 2. Search in parallel (slow, background)
searches = [
    await client.call_tool("search", {"terms": s}, task=True)
    for s in plan['search_steps']
]
results = await asyncio.gather(*searches)  # All run in parallel!

# 3. Analyze (slow, background)
report = await client.call_tool("analyze", {
    "query": query,
    "results": results
}, task=True)
```

**Why this is powerful:**
- Searches run in parallel (much faster!)
- Can monitor progress in real-time
- Survives disconnections
- Can be called by AI assistants

## 🔍 How the Original Works

The [deep_research_orchestrated_client.py](deep_research_orchestrated_client.py) does this:

1. **Planning** (5-10 seconds)
   - Calls `plan_research` tool
   - Claude Sonnet creates 3-5 search steps

2. **Searching** (30-60 seconds)
   - Launches N parallel search tasks
   - Each uses Gemini + WebSearchTool
   - All run simultaneously (like `asyncio.TaskGroup`)

3. **Analysis** (1-5 minutes)
   - Calls `analyze_research` tool
   - Claude Sonnet synthesizes all results
   - Can request extra searches if needed

**Total time:** ~2-6 minutes (would be 10-30 minutes without parallelism!)

## 📖 Key Files Explained

### Your Tutorial Files

| File | Purpose | Start Here |
|------|---------|-----------|
| [my_research_server.py](my_research_server.py) | Mock server for learning | ✅ Yes |
| [my_research_client.py](my_research_client.py) | Interactive tutorial | ✅ Yes |
| [LEARNING_GUIDE.md](LEARNING_GUIDE.md) | Full documentation | ✅ Yes |
| [my_research_server_with_ai.py](my_research_server_with_ai.py) | Real AI version | Later |

### Reference Files

| File | Purpose | Read When |
|------|---------|-----------|
| [deep_research_server.py](deep_research_server.py) | Production server | After tutorial |
| [deep_research_orchestrated_client.py](deep_research_orchestrated_client.py) | Real workflow | After tutorial |
| [README.md](README.md) | Background tasks guide | After basics |

## 🎓 Learning Checklist

- [ ] Run `my_research_client.py` and read all output
- [ ] Understand what `@mcp.tool()` does
- [ ] Understand what `task=True` enables
- [ ] Can explain the difference between regular tools and background tasks
- [ ] Know when to use `task=True` vs regular tools
- [ ] Understand the research pattern (plan → search → analyze)
- [ ] Know how `asyncio.gather()` enables parallelism
- [ ] Can modify the server to add new tools
- [ ] Can modify the client to call tools differently
- [ ] Have run the tutorial with real AI
- [ ] Have customized prompts or workflow

## 🚨 Common Questions

### Q: Why use MCP instead of just calling AI APIs directly?

**A:** MCP provides:
- **Reusability** - Your tools can be called by any MCP client (including Claude!)
- **Background tasks** - Long operations that survive disconnections
- **Composability** - Tools can call other tools
- **Standardization** - Works across different AI platforms

### Q: When should I use `task=True`?

**A:** Use background tasks when:
- Operation takes > 1 second
- Client might disconnect (mobile, laptop sleep)
- You want to poll progress
- Multiple clients need visibility
- You need to retrieve results multiple times

### Q: How is this different from the original deep_research?

**A:**
- **Original:** Production-ready with real AI (requires API keys)
- **Your version:** Learning-focused with mock tools (no keys needed)
- **Upgrade path:** Replace mock tools with real AI one at a time

### Q: Can I use different AI models?

**A:** Yes! Pydantic AI supports:
- Claude (all versions)
- Gemini (all versions)
- OpenAI (GPT-3.5, GPT-4, etc.)
- Groq (fast inference)
- Any OpenAI-compatible API

Just change the model string:
```python
agent = Agent("openai:gpt-4")  # OpenAI
agent = Agent("anthropic:claude-3-5-sonnet-20241022")  # Claude
agent = Agent("groq:llama-3.1-70b-versatile")  # Groq
```

## 🎯 Next Steps

1. **Today:** Run the tutorial and understand the basics
2. **This week:** Experiment with modifications
3. **Next week:** Add real AI and customize for your use case
4. **Future:** Build your own research workflows!

## 📚 Additional Resources

- **FastMCP Docs:** https://github.com/jlowin/fastmcp
- **Pydantic AI Docs:** https://ai.pydantic.dev/
- **MCP Spec:** https://modelcontextprotocol.io
- **Your Learning Guide:** [LEARNING_GUIDE.md](LEARNING_GUIDE.md)

---

**Ready to start?** Run this now:

```bash
python3 my_research_client.py
```

Then open [LEARNING_GUIDE.md](LEARNING_GUIDE.md) for detailed explanations!
