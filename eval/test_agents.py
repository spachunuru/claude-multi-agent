"""Basic tests for agent definitions and configuration."""

from agents.definitions import get_agents
from config.settings import settings


def test_all_agents_have_required_fields():
    agents = get_agents()
    for name, agent in agents.items():
        assert agent.description, f"Agent '{name}' missing description"
        assert agent.prompt, f"Agent '{name}' missing prompt"


def test_agent_tools_are_valid():
    valid_tools = {"Read", "Edit", "Write", "Bash", "Glob", "Grep", "WebSearch", "WebFetch", "Task"}
    agents = get_agents()
    for name, agent in agents.items():
        if agent.tools:
            invalid = set(agent.tools) - valid_tools
            assert not invalid, f"Agent '{name}' has invalid tools: {invalid}"


def test_settings_defaults():
    assert settings.models.orchestrator == "opus"
    assert settings.agent.max_budget_usd > 0
