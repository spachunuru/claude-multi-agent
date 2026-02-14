"""Simple persistent key-value memory store for agents.

This is a minimal implementation. For production, swap this out with
a vector database (e.g., ChromaDB, Pinecone) or a proper key-value store.
"""

import json
from pathlib import Path

from config.settings import settings


class MemoryStore:
    """File-backed key-value store for agent memory."""

    def __init__(self, path: Path | None = None):
        self.path = path or settings.memory_dir / "store.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict = {}
        self._load()

    def _load(self):
        if self.path.exists():
            self._data = json.loads(self.path.read_text())

    def _save(self):
        self.path.write_text(json.dumps(self._data, indent=2))

    def get(self, key: str) -> str | None:
        return self._data.get(key)

    def set(self, key: str, value: str):
        self._data[key] = value
        self._save()

    def delete(self, key: str):
        self._data.pop(key, None)
        self._save()

    def list_keys(self) -> list[str]:
        return list(self._data.keys())


# Singleton instance
memory_store = MemoryStore()
