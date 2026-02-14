"""Entry point for the agentic system.

Usage:
    # Run a code review
    python main.py review ./src

    # Build a feature
    python main.py build "Add user authentication with JWT"

    # Ask a one-off question
    python main.py ask "What does the auth module do?"
"""

import asyncio
import logging
import sys

from dotenv import load_dotenv

from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage

from agents.definitions import get_agents
from tools.custom_tools import get_tools_server
from config.settings import settings
from guardrails.permissions import permission_handler

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(message)s",
    datefmt="%H:%M:%S",
)


async def ask(prompt: str):
    """Run a single prompt through the orchestrator with all agents available."""
    agents = get_agents()
    tools_server = get_tools_server()

    async for message in query(
        prompt=prompt,
        options=ClaudeAgentOptions(
            allowed_tools=[
                "Read", "Edit", "Write", "Bash", "Glob", "Grep", "Task",
                "WebSearch", "WebFetch",
                "mcp__custom__read_memory", "mcp__custom__write_memory",
            ],
            agents=agents,
            mcp_servers={"custom": tools_server},
            model=settings.models.orchestrator,
            max_turns=settings.agent.max_turns,
            max_budget_usd=settings.agent.max_budget_usd,
            permission_mode=settings.agent.permission_mode,
            can_use_tool=permission_handler,
            cwd=settings.agent.cwd,
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)
                elif hasattr(block, "name"):
                    print(f"  [tool: {block.name}]")
        elif isinstance(message, ResultMessage):
            if message.is_error:
                print(f"\nError: {message.result}")
            print(f"\n--- Done ({message.duration_ms}ms, ${message.total_cost_usd:.4f}) ---")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == "review":
        from workflows.code_review import run_code_review
        target = sys.argv[2] if len(sys.argv) > 2 else "."
        print(asyncio.run(run_code_review(target)))

    elif command == "build":
        from workflows.build_feature import build_feature
        if len(sys.argv) < 3:
            print("Usage: python main.py build 'feature description'")
            sys.exit(1)
        print(asyncio.run(build_feature(sys.argv[2])))

    elif command == "ask":
        if len(sys.argv) < 3:
            print("Usage: python main.py ask 'your question'")
            sys.exit(1)
        asyncio.run(ask(sys.argv[2]))

    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
