# Claude Multi-Agent

A multi-agent system built with the [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview). It uses specialized subagents (planner, executor, reviewer) orchestrated through pre-built workflows for code review, feature development, and general-purpose queries.

## Setup

```bash
pip install -e ".[dev]"
cp env.example .env        # Add your ANTHROPIC_API_KEY
```

## Usage

```bash
# Ask a one-off question
python main.py ask "What does the auth module do?"

# Run a code review on a directory
python main.py review ./src

# Build a feature end-to-end (plan → execute → review)
python main.py build "Add user authentication with JWT"
```

## Project Structure

```
├── main.py                  # CLI entry point
├── agents/
│   └── definitions.py       # Planner, executor, reviewer agent definitions
├── tools/
│   └── custom_tools.py      # Custom MCP tools (memory read/write)
├── prompts/
│   ├── system/              # System prompts per agent (markdown)
│   └── templates/           # Reusable prompt templates
├── memory/
│   └── store.py             # Persistent key-value store
├── workflows/
│   ├── code_review.py       # Plan → Review → Report
│   └── build_feature.py     # Plan → Execute → Review
├── guardrails/
│   ├── permissions.py       # Tool permission handler
│   └── hooks.py             # Audit logging & secret file blocking
├── eval/
│   ├── test_agents.py       # Agent definition tests
│   └── test_guardrails.py   # Permission handler tests
└── config/
    └── settings.py          # Models, budgets, paths
```

## Key SDK Features Used

| Feature | Where |
|---|---|
| **`query()`** | `main.py`, `workflows/*.py` — async streaming agent loop |
| **`AgentDefinition`** | `agents/definitions.py` — planner/executor/reviewer subagents |
| **`@tool` + `create_sdk_mcp_server()`** | `tools/custom_tools.py` — custom tools as in-process MCP |
| **`can_use_tool` callback** | `guardrails/permissions.py` — blocks writes to `/etc`, dangerous commands |
| **`HookMatcher`** | `guardrails/hooks.py` — audit logging, secret file blocking |
| **System prompt presets** | Workflows use `{"type": "preset", "preset": "claude_code", "append": ...}` |

## Agents

| Agent | Model | Role | Tools |
|-------|-------|------|-------|
| **Orchestrator** | Opus | Routes tasks, synthesizes results | Read, Glob, Grep, Task |
| **Planner** | Sonnet | Breaks down tasks into steps | Read, Glob, Grep, WebSearch |
| **Executor** | Sonnet | Writes code, runs commands | Read, Edit, Write, Bash, Glob, Grep |
| **Reviewer** | Haiku | Validates quality and security | Read, Glob, Grep |

## Workflows

**Code Review** (`python main.py review ./src`): The orchestrator delegates to the planner to identify key files, then the reviewer checks for bugs, security issues, and code quality, and finally a summary report is produced.

**Build Feature** (`python main.py build "description"`): The planner creates an implementation plan, the executor builds it step by step, and the reviewer validates the result. If issues are found, the executor fixes them automatically.

## Guardrails

- **Permission handler** (`guardrails/permissions.py`): Blocks writes to system paths (`/etc`, `/usr`, etc.) and dangerous shell commands (`rm -rf /`, `mkfs`, etc.)
- **Hooks** (`guardrails/hooks.py`): Logs all tool calls for auditing and blocks access to files matching secret patterns (`.env`, `.pem`, `credentials`, etc.)

## Custom Tools

Custom tools are defined in `tools/custom_tools.py` using the `@tool` decorator and served via an in-process MCP server. Included tools:

- `read_memory` / `write_memory` — persistent key-value store for agent memory

To add a new tool:

```python
from claude_agent_sdk import tool

@tool("my_tool", "Description of what it does", {"param": str})
async def my_tool(args):
    return {"content": [{"type": "text", "text": f"Result: {args['param']}"}]}
```

Then add it to the server in `get_tools_server()` and include `mcp__custom__my_tool` in `allowed_tools`.

## Configuration

Edit `config/settings.py` to change:

- **Model assignments** per agent (opus, sonnet, haiku)
- **Budget limits** (`max_budget_usd`)
- **Turn limits** (`max_turns`)
- **Permission mode** (`acceptEdits`, `bypassPermissions`, `default`)

## Tests

```bash
pytest
```
