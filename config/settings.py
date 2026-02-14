"""Centralized configuration for the agentic system."""

from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent


@dataclass
class ModelConfig:
    orchestrator: str = "opus"
    planner: str = "sonnet"
    executor: str = "sonnet"
    reviewer: str = "haiku"


@dataclass
class AgentConfig:
    max_turns: int = 50
    max_budget_usd: float = 5.0
    permission_mode: str = "acceptEdits"
    cwd: str = str(PROJECT_ROOT)


@dataclass
class Settings:
    models: ModelConfig = field(default_factory=ModelConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)
    prompts_dir: Path = PROJECT_ROOT / "prompts"
    memory_dir: Path = PROJECT_ROOT / "memory"


settings = Settings()
