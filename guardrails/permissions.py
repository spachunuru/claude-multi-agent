"""Permission handler for controlling agent tool access.

Defines a custom `can_use_tool` callback that validates tool calls
before they execute. Use this to enforce safety boundaries.
"""

from claude_agent_sdk.types import PermissionResultAllow, PermissionResultDeny

# Paths agents should never write to
BLOCKED_PATHS = ["/etc", "/usr", "/sys", "/var", "/root"]

# Commands that should always be blocked
BLOCKED_COMMANDS = ["rm -rf /", "mkfs", "dd if=", ":(){:|:&};:"]


async def permission_handler(
    tool_name: str, input_data: dict, context: dict
) -> PermissionResultAllow | PermissionResultDeny:
    """Validate tool calls before execution."""

    # Block writes to sensitive paths
    if tool_name in ("Write", "Edit"):
        file_path = input_data.get("file_path", "")
        for blocked in BLOCKED_PATHS:
            if file_path.startswith(blocked):
                return PermissionResultDeny(
                    message=f"Write to {blocked} is not allowed",
                    interrupt=True,
                )

    # Block dangerous shell commands
    if tool_name == "Bash":
        command = input_data.get("command", "")
        for blocked in BLOCKED_COMMANDS:
            if blocked in command:
                return PermissionResultDeny(
                    message=f"Blocked dangerous command: {blocked}",
                    interrupt=True,
                )

    return PermissionResultAllow(updated_input=input_data)
