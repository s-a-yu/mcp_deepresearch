# My Deep Research Agent - Complete Tutorial

**A complete learning system for building MCP-based research agents from scratch.**

## 🎯 What This Is

I've created a simplified, well-documented version of the deep research system for you to learn from. It includes:

1. **Mock server** for learning (no API keys needed)
2. **Real AI server** for production (requires API keys)
3. **Tutorial client** with 4 interactive lessons
4. **Complete documentation** explaining every concept

## 📁 Your Files

### Start Here (Learning)

| File | Purpose |
|------|---------|
| **[QUICKSTART.md](QUICKSTART.md)** | Start here! Quick overview and instructions |
| **[my_research_server.py](my_research_server.py)** | Mock MCP server (learning version) |
| **[my_research_client.py](my_research_client.py)** | Tutorial with 4 lessons |
| **[LEARNING_GUIDE.md](LEARNING_GUIDE.md)** | Complete documentation |

### Advanced (Production)

| File | Purpose |
|------|---------|
| **[my_research_server_with_ai.py](my_research_server_with_ai.py)** | Real AI version (Claude + Gemini) |
| **[COMPARISON.md](COMPARISON.md)** | Mock vs Real AI comparison |

### Reference Examples

| File | Purpose |
|------|---------|
| [deep_research_server.py](deep_research_server.py) | Original production server |
| [deep_research_orchestrated_client.py](deep_research_orchestrated_client.py) | Original workflow |
| [README.md](README.md) | Background tasks documentation |

## 🚀 Quick Start

```bash
# Run the tutorial (no setup required!)
python3 my_research_client.py
```

That's it! The tutorial will guide you through 4 lessons:

1. **Basic tool calling** - Learn MCP fundamentals
2. **Background tasks** - Understand long-running operations
3. **Parallel execution** - Master concurrent tasks
4. **Research pipeline** - Build complete workflows

## 📚 Learning Path

### Phase 1: Basics (30 minutes)
1. Run `python3 my_research_client.py`
2. Read [QUICKSTART.md](QUICKSTART.md)
3. Study the output and understand each lesson

### Phase 2: Deep Dive (1 hour)
1. Read [LEARNING_GUIDE.md](LEARNING_GUIDE.md)
2. Open [my_research_server.py](my_research_server.py)
3. Open [my_research_client.py](my_research_client.py)
4. Understand how they connect

### Phase 3: Experiment (1-2 hours)
1. Modify the server to add new tools
2. Modify the client to call them
3. Try different patterns
4. Break things and fix them

### Phase 4: Upgrade (2-3 hours)
1. Get API keys (Anthropic + Google)
2. Read [COMPARISON.md](COMPARISON.md)
3. Use [my_research_server_with_ai.py](my_research_server_with_ai.py)
4. Test with real AI!

### Phase 5: Build (Ongoing)
1. Customize for your use case
2. Add new capabilities
3. Optimize prompts
4. Deploy your agent

## 🎓 What You'll Learn

### MCP Fundamentals
- ✅ What is MCP and why it matters
- ✅ Servers, clients, and tools
- ✅ How to create an MCP server
- ✅ How to call tools from a client

### Background Tasks
- ✅ Regular tools vs background tasks
- ✅ When to use `task=True`
- ✅ Task lifecycle management
- ✅ Status polling patterns

### Multi-Agent Orchestration
- ✅ Planning → Search → Analysis pattern
- ✅ Parallel task execution
- ✅ Task composition
- ✅ Result synthesis

### AI Integration
- ✅ Using pydantic_ai agents
- ✅ Claude for planning and analysis
- ✅ Gemini for web search
- ✅ Structured outputs with Pydantic

### Production Patterns
- ✅ Error handling
- ✅ Configuration management
- ✅ Logging and debugging
- ✅ Cost optimization

## 🧠 Key Concepts

### The Core Pattern

```python
# 1. Plan with AI
plan = await client.call_tool("plan_research", {"query": query})

# 2. Search in parallel
searches = [
    await client.call_tool("search", {"terms": step}, task=True)
    for step in plan['search_steps']
]
results = await asyncio.gather(*searches)  # Parallel!

# 3. Analyze with AI
report = await client.call_tool("analyze", {
    "query": query,
    "results": results
}, task=True)
```

### Why This Matters

**Traditional approach:**
```
Search 1 → Search 2 → Search 3 → Analyze
  60s       60s        60s        120s
Total: 300s (5 minutes)
```

**With MCP background tasks:**
```
      ┌─ Search 1 (60s) ─┐
Plan ─┼─ Search 2 (60s) ─┼─ Analyze (120s)
      └─ Search 3 (60s) ─┘
Total: 180s (3 minutes)
```

**Speedup: 1.67x faster!**

## 📖 Documentation Guide

### Quick Reference
- **[QUICKSTART.md](QUICKSTART.md)** - Start here, 5-minute overview

### Learning
- **[LEARNING_GUIDE.md](LEARNING_GUIDE.md)** - Complete tutorial with examples

### Comparison
- **[COMPARISON.md](COMPARISON.md)** - Mock vs Real AI side-by-side

### Code Comments
- **[my_research_server.py](my_research_server.py)** - Heavily commented server
- **[my_research_client.py](my_research_client.py)** - Tutorial with explanations

### Background
- **[README.md](README.md)** - Why background tasks matter (SEP-1686)

## 🔧 Architecture

### System Overview

```
┌─────────────────────────────────────────────────┐
│                                                 │
│  Client (my_research_client.py)                 │
│  ┌────────────────────────────────────────┐    │
│  │ Lesson 1: Basic tool calling          │    │
│  │ Lesson 2: Background tasks             │    │
│  │ Lesson 3: Parallel execution           │    │
│  │ Lesson 4: Research pipeline            │    │
│  └────────────────────────────────────────┘    │
│                                                 │
└─────────────┬───────────────────────────────────┘
              │ MCP Protocol
              │ - call_tool()
              │ - task.status()
              │ - task.result()
              │
┌─────────────▼───────────────────────────────────┐
│                                                 │
│  Server (my_research_server.py)                 │
│  ┌────────────────────────────────────────┐    │
│  │ Tool: plan_my_research                 │    │
│  │ Tool: search_web (task=True)           │    │
│  │ Tool: analyze_results (task=True)      │    │
│  └────────────────────────────────────────┘    │
│                                                 │
│  With AI (my_research_server_with_ai.py):      │
│  ┌────────────────────────────────────────┐    │
│  │ planning_agent → Claude Sonnet         │    │
│  │ search_agent → Gemini + WebSearchTool  │    │
│  │ analysis_agent → Claude Sonnet         │    │
│  └────────────────────────────────────────┘    │
│                                                 │
└─────────────────────────────────────────────────┘
```

### Data Flow

```
User Query
    ↓
[Client: Lesson 4]
    ↓
Step 1: Plan Research
    ↓
[Server: plan_my_research]
    ↓
    • Mock: Hardcoded plan
    • AI: Claude generates strategic plan
    ↓
Search Steps (e.g., 3 queries)
    ↓
Step 2: Parallel Search
    ↓
[Server: search_web × 3 (parallel!)]
    ↓
    • Mock: Sleep + fake data
    • AI: Gemini + WebSearchTool → real results
    ↓
Search Results
    ↓
Step 3: Analysis
    ↓
[Server: analyze_results]
    ↓
    • Mock: Concatenate results
    • AI: Claude synthesizes insights
    ↓
Research Report
    ↓
[Client: Display]
    ↓
User sees final report
```

## 🎯 Implementation Checklist

### Mock Version (Learning)
- [x] MCP server with FastMCP
- [x] 5 tools (greeting, operation, plan, search, analyze)
- [x] Background task support (task=True)
- [x] Tutorial client with 4 lessons
- [x] Complete documentation
- [x] No external dependencies (beyond fastmcp)

### Real AI Version (Production)
- [x] Configuration with .env file
- [x] pydantic_ai agents for Claude + Gemini
- [x] WebSearchTool integration
- [x] Structured outputs with Pydantic
- [x] Comprehensive error handling
- [x] Production logging
- [x] API key validation

### Documentation
- [x] Quick start guide (QUICKSTART.md)
- [x] Complete learning guide (LEARNING_GUIDE.md)
- [x] Mock vs AI comparison (COMPARISON.md)
- [x] Code comments in both versions
- [x] Architecture diagrams
- [x] Learning path

## 🚨 Troubleshooting

### "Module not found: fastmcp"
```bash
# fastmcp should be installed in this project
# Check with:
python3 -c "import fastmcp; print(fastmcp.__version__)"
```

### "Tasks not running in background"
Make sure experimental settings are enabled:
```python
fastmcp_settings.experimental.enable_docket = True
fastmcp_settings.experimental.enable_tasks = True
```

### "Failed to load API keys"
For the real AI version:
```bash
# Create .env file
echo "ANTHROPIC_API_KEY=your-key" > .env
echo "GEMINI_API_KEY=your-key" >> .env

# Install dependencies
uv add pydantic-ai python-dotenv
```

## 💡 Tips & Best Practices

### For Learning
1. Start with mock version (no setup!)
2. Run each lesson individually
3. Read the code with the output
4. Modify and experiment
5. Compare with reference examples

### For Development
1. Use mock tools during development
2. Add real AI incrementally
3. Test each component separately
4. Monitor API costs
5. Cache results when possible

### For Production
1. Add comprehensive error handling
2. Implement retry logic
3. Set up proper logging
4. Monitor performance
5. Optimize prompts for cost

## 🔗 Next Steps

1. **Run the tutorial:**
   ```bash
   python3 my_research_client.py
   ```

2. **Read the guide:**
   Open [LEARNING_GUIDE.md](LEARNING_GUIDE.md)

3. **Experiment:**
   Modify the code and see what happens

4. **Upgrade:**
   Add real AI when you're ready

5. **Build:**
   Create your own research agent!

## 📚 Additional Resources

- **FastMCP:** https://github.com/jlowin/fastmcp
- **Pydantic AI:** https://ai.pydantic.dev/
- **MCP Spec:** https://modelcontextprotocol.io
- **SEP-1686:** Background tasks specification

## 🎉 What You've Accomplished

By going through this tutorial, you've learned:

- ✅ How MCP works at a fundamental level
- ✅ How to build MCP servers and clients
- ✅ How background tasks enable long-running operations
- ✅ How to orchestrate multi-agent workflows
- ✅ How to integrate real AI (Claude + Gemini)
- ✅ Production patterns for research agents

**You're now ready to build your own AI-powered research tools!**

---

**Questions?** Read the docs or study the reference examples in this repo.

**Ready to start?** → [QUICKSTART.md](QUICKSTART.md)
