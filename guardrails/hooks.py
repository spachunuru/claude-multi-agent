"""Hooks for logging, auditing, and behavior modification.

Hooks run at key points in the agent lifecycle and can log events,
block actions, or modify behavior.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any

from claude_agent_sdk import HookContext

logger = logging.getLogger("agentic.hooks")


async def log_tool_use(
    input_data: dict[str, Any], tool_use_id: str | None, context: HookContext
) -> dict[str, Any]:
    """Log every tool call for auditing."""
    tool_name = input_data.get("tool_name", "unknown")
    timestamp = datetime.now(timezone.utc).isoformat()
    logger.info(
        json.dumps({
            "event": "tool_use",
            "tool": tool_name,
            "timestamp": timestamp,
            "tool_use_id": tool_use_id,
        })
    )
    return {}


async def block_secret_files(
    input_data: dict[str, Any], tool_use_id: str | None, context: HookContext
) -> dict[str, Any]:
    """Block reading or writing files that may contain secrets."""
    tool_input = input_data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    secret_patterns = [".env", "credentials", "secrets", ".pem", ".key"]
    for pattern in secret_patterns:
        if pattern in file_path.lower():
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"Blocked access to potential secret file: {file_path}",
                }
            }
    return {}
