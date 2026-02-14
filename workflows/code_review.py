"""Code review workflow: plan -> review -> report.

This workflow demonstrates a multi-agent pipeline where:
1. The planner identifies what to review
2. The reviewer performs the review
3. Results are synthesized by the orchestrator
"""

import asyncio

from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage

from agents.definitions import get_agents
from config.settings import settings
from guardrails.permissions import permission_handler
from guardrails.hooks import log_tool_use
from claude_agent_sdk import HookMatcher


async def run_code_review(target: str = ".") -> str:
    """Run a full code review workflow on the target path.

    Args:
        target: Path to the file or directory to review.

    Returns:
        The final review report as a string.
    """
    agents = get_agents()
    result_text = ""

    async for message in query(
        prompt=(
            f"Perform a thorough code review of '{target}'. "
            "First, use the planner agent to identify the key files and areas to review. "
            "Then, use the reviewer agent to check each area for bugs, security issues, "
            "and code quality. Finally, synthesize a summary report."
        ),
        options=ClaudeAgentOptions(
            system_prompt={
                "type": "preset",
                "preset": "claude_code",
                "append": "You are an orchestrator coordinating a code review workflow.",
            },
            allowed_tools=["Read", "Glob", "Grep", "Task"],
            agents=agents,
            model=settings.models.orchestrator,
            max_turns=settings.agent.max_turns,
            max_budget_usd=settings.agent.max_budget_usd,
            permission_mode=settings.agent.permission_mode,
            can_use_tool=permission_handler,
            hooks={
                "PostToolUse": [HookMatcher(hooks=[log_tool_use])],
            },
            cwd=settings.agent.cwd,
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    result_text += block.text
        elif isinstance(message, ResultMessage):
            if message.result:
                result_text = message.result

    return result_text


if __name__ == "__main__":
    import sys

    target = sys.argv[1] if len(sys.argv) > 1 else "."
    report = asyncio.run(run_code_review(target))
    print(report)
