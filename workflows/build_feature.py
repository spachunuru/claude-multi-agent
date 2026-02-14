"""Build feature workflow: plan -> execute -> review.

This workflow demonstrates a full development cycle where:
1. The planner breaks down the feature into steps
2. The executor implements each step
3. The reviewer validates the implementation
"""

import asyncio

from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage

from agents.definitions import get_agents
from tools.custom_tools import get_tools_server
from config.settings import settings
from guardrails.permissions import permission_handler
from guardrails.hooks import log_tool_use, block_secret_files
from claude_agent_sdk import HookMatcher


async def build_feature(description: str) -> str:
    """Run a plan-execute-review workflow for a feature.

    Args:
        description: Natural language description of the feature to build.

    Returns:
        The final result summary.
    """
    agents = get_agents()
    tools_server = get_tools_server()
    result_text = ""

    async for message in query(
        prompt=(
            f"Build the following feature: {description}\n\n"
            "Follow this workflow:\n"
            "1. Use the planner agent to create a detailed implementation plan\n"
            "2. Use the executor agent to implement each step of the plan\n"
            "3. Use the reviewer agent to validate the implementation\n"
            "4. If the reviewer finds issues, use the executor to fix them\n"
            "5. Provide a final summary of what was built"
        ),
        options=ClaudeAgentOptions(
            system_prompt={
                "type": "preset",
                "preset": "claude_code",
                "append": "You are an orchestrator coordinating a feature development workflow.",
            },
            allowed_tools=[
                "Read", "Edit", "Write", "Bash", "Glob", "Grep", "Task",
                "mcp__custom__read_memory", "mcp__custom__write_memory",
            ],
            agents=agents,
            mcp_servers={"custom": tools_server},
            model=settings.models.orchestrator,
            max_turns=settings.agent.max_turns,
            max_budget_usd=settings.agent.max_budget_usd,
            permission_mode=settings.agent.permission_mode,
            can_use_tool=permission_handler,
            hooks={
                "PreToolUse": [
                    HookMatcher(matcher="Read|Edit|Write", hooks=[block_secret_files]),
                ],
                "PostToolUse": [HookMatcher(hooks=[log_tool_use])],
            },
            cwd=settings.agent.cwd,
        ),
    ):
        if isinstance(message, ResultMessage) and message.result:
            result_text = message.result

    return result_text


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m workflows.build_feature 'feature description'")
        sys.exit(1)

    result = asyncio.run(build_feature(sys.argv[1]))
    print(result)
