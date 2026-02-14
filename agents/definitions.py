"""Programmatic agent definitions using the Claude Agent SDK."""

from pathlib import Path

from claude_agent_sdk import AgentDefinition

from config.settings import settings

PROMPTS_DIR = settings.prompts_dir / "system"


def _load_prompt(name: str) -> str:
    """Load a system prompt from the prompts directory."""
    return (PROMPTS_DIR / f"{name}.md").read_text()


def get_agents() -> dict[str, AgentDefinition]:
    """Return all agent definitions for the system."""
    return {
        "planner": AgentDefinition(
            description=(
                "Planning and architecture specialist. Use for task decomposition, "
                "multi-step planning, and design decisions."
            ),
            prompt=_load_prompt("planner"),
            tools=["Read", "Glob", "Grep", "WebSearch"],
            model=settings.models.planner,
        ),
        "executor": AgentDefinition(
            description=(
                "Implementation specialist. Use for writing code, editing files, "
                "running commands, and building features."
            ),
            prompt=_load_prompt("executor"),
            tools=["Read", "Edit", "Write", "Bash", "Glob", "Grep"],
            model=settings.models.executor,
        ),
        "reviewer": AgentDefinition(
            description=(
                "Code review and validation specialist. Use for quality checks, "
                "security review, and verifying implementations."
            ),
            prompt=_load_prompt("reviewer"),
            tools=["Read", "Glob", "Grep"],
            model=settings.models.reviewer,
        ),
    }
