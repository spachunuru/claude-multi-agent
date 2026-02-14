"""Tests for guardrail permission handler."""

import pytest
from guardrails.permissions import permission_handler
from claude_agent_sdk.types import PermissionResultDeny


@pytest.mark.asyncio
async def test_blocks_write_to_etc():
    result = await permission_handler("Write", {"file_path": "/etc/passwd"}, {})
    assert isinstance(result, PermissionResultDeny)


@pytest.mark.asyncio
async def test_blocks_dangerous_commands():
    result = await permission_handler("Bash", {"command": "rm -rf /"}, {})
    assert isinstance(result, PermissionResultDeny)


@pytest.mark.asyncio
async def test_allows_safe_operations():
    result = await permission_handler("Read", {"file_path": "/home/user/code.py"}, {})
    assert not isinstance(result, PermissionResultDeny)
