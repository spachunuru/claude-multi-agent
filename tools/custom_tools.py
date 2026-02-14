"""Custom tools exposed to agents via in-process MCP server.

Add your own tools here using the @tool decorator. Each tool becomes
callable by agents that have the tool in their allowed_tools list.

Tool names follow the pattern: mcp__<server_name>__<tool_name>
For example, tools here are accessible as mcp__custom__<tool_name>.
"""

import json
from typing import Any

from claude_agent_sdk import tool, create_sdk_mcp_server


@tool(
    "read_memory",
    "Read a value from the agent's persistent memory store",
    {"key": str},
)
async def read_memory(args: dict[str, Any]) -> dict[str, Any]:
    """Read a key from the memory store."""
    from memory.store import memory_store

    value = memory_store.get(args["key"])
    if value is None:
        return {"content": [{"type": "text", "text": f"No memory found for key: {args['key']}"}]}
    return {"content": [{"type": "text", "text": json.dumps(value)}]}


@tool(
    "write_memory",
    "Write a value to the agent's persistent memory store",
    {"key": str, "value": str},
)
async def write_memory(args: dict[str, Any]) -> dict[str, Any]:
    """Write a key-value pair to the memory store."""
    from memory.store import memory_store

    memory_store.set(args["key"], args["value"])
    return {"content": [{"type": "text", "text": f"Stored value for key: {args['key']}"}]}


def get_tools_server():
    """Create and return the custom MCP tools server."""
    return create_sdk_mcp_server(
        name="custom",
        version="1.0.0",
        tools=[read_memory, write_memory],
    )
