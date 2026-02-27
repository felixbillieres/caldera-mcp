"""Shared fixtures for caldera-mcp tests."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock

import pytest

from caldera_mcp.models import Ability, Adversary, Agent, Executor, Link, Operation


# ---------------------------------------------------------------------------
# Sample data builders
# ---------------------------------------------------------------------------

def make_agent(**overrides: Any) -> Agent:
    defaults = {
        "paw": "test-paw-001",
        "host": "target-01",
        "username": "admin",
        "platform": "linux",
        "group": "red",
        "trusted": True,
        "last_seen": "2025-01-01T00:00:00Z",
        "executors": ["sh"],
    }
    defaults.update(overrides)
    return Agent.model_validate(defaults)


def make_executor(**overrides: Any) -> Executor:
    defaults = {
        "name": "sh",
        "platform": "linux",
        "command": "whoami",
        "timeout": 60,
    }
    defaults.update(overrides)
    return Executor.model_validate(defaults)


def make_ability(**overrides: Any) -> Ability:
    defaults = {
        "ability_id": "aaaa-bbbb-cccc-dddd",
        "name": "Test Ability",
        "description": "A test ability",
        "tactic": "discovery",
        "technique_id": "T1033",
        "technique_name": "System Owner/User Discovery",
        "executors": [make_executor().model_dump()],
        "plugin": "stockpile",
    }
    defaults.update(overrides)
    return Ability.model_validate(defaults)


def make_adversary(**overrides: Any) -> Adversary:
    defaults = {
        "adversary_id": "adv-001",
        "name": "Test Adversary",
        "description": "A test adversary profile",
        "atomic_ordering": ["aaaa-bbbb-cccc-dddd"],
    }
    defaults.update(overrides)
    return Adversary.model_validate(defaults)


def make_link(**overrides: Any) -> Link:
    defaults = {
        "id": "link-001",
        "paw": "test-paw-001",
        "command": "d2hvYW1p",  # base64("whoami")
        "status": 1,
        "finish": "2025-01-01T00:01:00Z",
    }
    defaults.update(overrides)
    return Link.model_validate(defaults)


def make_operation(**overrides: Any) -> Operation:
    defaults = {
        "id": "op-001",
        "name": "Test Operation",
        "state": "paused",
        "adversary": make_adversary().model_dump(),
        "chain": [],
    }
    defaults.update(overrides)
    return Operation.model_validate(defaults)


# ---------------------------------------------------------------------------
# Mock client fixture
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_client() -> AsyncMock:
    """Create a mock CalderaClient with sensible defaults."""
    client = AsyncMock()
    client.health.return_value = True
    client.get_agents.return_value = [make_agent()]
    client.get_agent.return_value = make_agent()
    client.get_abilities.return_value = [make_ability()]
    client.get_ability.return_value = make_ability()
    client.get_adversaries.return_value = [make_adversary()]
    client.get_adversary.return_value = make_adversary()
    client.get_operations.return_value = [make_operation()]
    client.get_operation.return_value = make_operation()
    client.get_operation_links.return_value = [make_link()]
    client.get_payloads.return_value = ["payload1.exe", "payload2.dll"]
    client.get_tactics.return_value = ["discovery", "execution", "persistence"]
    client.get_planners.return_value = [{"id": "planner-1", "name": "atomic"}]
    client.get_link_result.return_value = {"result": "dGVzdA=="}  # base64("test")
    client.create_adversary.return_value = make_adversary()
    client.create_operation.return_value = make_operation()
    client.close.return_value = None
    return client
