"""Pydantic v2 models for Caldera API entities."""

from __future__ import annotations

import base64
from datetime import datetime
from enum import IntEnum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class LinkStatus(IntEnum):
    """Status codes for operation links."""

    TIMEOUT = -3
    ERROR = -2
    DISCARDED = -1
    QUEUED = 0
    SUCCESS = 1
    COLLECTED = 124


# ---------------------------------------------------------------------------
# Executor
# ---------------------------------------------------------------------------

class Executor(BaseModel):
    """A command executor bound to a platform."""

    name: str = Field(description="Executor name: psh, cmd, sh, bash, etc.")
    platform: str = Field(description="Target platform: windows, linux, darwin")
    command: Optional[str] = Field(default=None, description="Shell command to execute")
    code: Optional[str] = None
    language: Optional[str] = None
    build_target: Optional[str] = None
    payloads: list[str] = Field(default_factory=list)
    uploads: list[str] = Field(default_factory=list)
    timeout: int = Field(default=60, ge=0)
    cleanup: list[str] = Field(default_factory=list)
    parsers: list[Any] = Field(default_factory=list)
    variations: list[Any] = Field(default_factory=list)
    additional_info: dict[str, Any] = Field(default_factory=dict)

    model_config = {"extra": "allow"}


# ---------------------------------------------------------------------------
# Ability
# ---------------------------------------------------------------------------

class Ability(BaseModel):
    """An atomic action mapped to MITRE ATT&CK."""

    ability_id: str = Field(description="Unique ability identifier (UUID)")
    name: str = Field(description="Human-readable ability name")
    description: str = Field(default="")
    tactic: str = Field(default="", description="MITRE ATT&CK tactic slug")
    technique_id: Optional[str] = Field(default=None, description="e.g. T1059.001")
    technique_name: Optional[str] = Field(default=None, description="e.g. PowerShell")
    executors: list[Executor] = Field(default_factory=list)
    plugin: str = Field(default="")
    privilege: str = Field(default="")
    repeatable: bool = False
    buckets: list[str] = Field(default_factory=list)
    requirements: list[Any] = Field(default_factory=list)
    additional_info: dict[str, Any] = Field(default_factory=dict)
    singleton: bool = False
    access: dict[str, Any] = Field(default_factory=dict)
    delete_payload: bool = True

    model_config = {"extra": "allow"}

    def summary(self) -> dict[str, Any]:
        """Compact representation for list views."""
        return {
            "ability_id": self.ability_id,
            "name": self.name,
            "tactic": self.tactic,
            "technique_id": self.technique_id,
            "technique_name": self.technique_name,
            "platforms": [e.platform for e in self.executors],
        }


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class Agent(BaseModel):
    """A deployed Caldera agent."""

    paw: str = Field(description="Unique agent identifier")
    host: str = Field(default="")
    username: str = Field(default="")
    platform: str = Field(default="")
    server: str = Field(default="")
    group: str = Field(default="")
    architecture: str = Field(default="")
    pid: int = Field(default=0)
    ppid: int = Field(default=0)
    trusted: bool = False
    last_seen: Optional[str] = None
    created: Optional[str] = None
    executors: list[str] = Field(default_factory=list)
    privilege: str = Field(default="")
    exe_name: str = Field(default="")
    contact: str = Field(default="")
    host_ip_addrs: list[str] = Field(default_factory=list)
    deadman_enabled: bool = False
    available_contacts: list[str] = Field(default_factory=list)

    model_config = {"extra": "allow"}

    def summary(self) -> dict[str, Any]:
        """Compact representation for list views."""
        return {
            "paw": self.paw,
            "host": self.host,
            "username": self.username,
            "platform": self.platform,
            "group": self.group,
            "trusted": self.trusted,
            "last_seen": self.last_seen,
            "executors": self.executors,
        }


# ---------------------------------------------------------------------------
# Adversary
# ---------------------------------------------------------------------------

class Adversary(BaseModel):
    """An ordered collection of abilities forming an attack profile."""

    adversary_id: str = Field(description="Unique adversary identifier")
    name: str
    description: str = Field(default="")
    atomic_ordering: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    plugin: str = Field(default="")
    objective: Optional[str] = None
    has_repeatable_abilities: bool = False

    model_config = {"extra": "allow"}

    def summary(self) -> dict[str, Any]:
        """Compact representation for list views."""
        return {
            "adversary_id": self.adversary_id,
            "name": self.name,
            "description": self.description,
            "abilities_count": len(self.atomic_ordering),
        }


# ---------------------------------------------------------------------------
# Link
# ---------------------------------------------------------------------------

class Link(BaseModel):
    """A single ability execution within an operation."""

    id: str = Field(description="Unique link identifier")
    paw: str = Field(default="")
    command: str = Field(default="")
    status: int = Field(default=0)
    score: int = Field(default=0)
    decide: Optional[str] = None
    finish: Optional[str] = None
    ability: Optional[Ability] = None
    output: Optional[str] = Field(default=None, description="Base64-encoded output")
    pid: int = Field(default=0)
    collect: Optional[str] = None
    cleanup: int = Field(default=0)
    visibility: dict[str, Any] = Field(default_factory=dict)
    host: str = Field(default="")
    facts: list[Any] = Field(default_factory=list)
    relationships: list[Any] = Field(default_factory=list)
    used: list[Any] = Field(default_factory=list)
    unique: str = Field(default="")
    jitter: int = Field(default=0)
    agent_reported_time: Optional[str] = None

    model_config = {"extra": "allow"}

    @property
    def status_label(self) -> str:
        """Human-readable status."""
        try:
            return LinkStatus(self.status).name.lower()
        except ValueError:
            return f"unknown({self.status})"

    @property
    def decoded_output(self) -> str:
        """Decode base64 output to string."""
        if not self.output:
            return ""
        try:
            return base64.b64decode(self.output).decode("utf-8", errors="replace")
        except Exception:
            return self.output

    def summary(self) -> dict[str, Any]:
        """Compact representation for list views."""
        return {
            "id": self.id,
            "paw": self.paw,
            "status": self.status_label,
            "ability": self.ability.name if self.ability else None,
            "finish": self.finish,
        }


# ---------------------------------------------------------------------------
# Operation
# ---------------------------------------------------------------------------

class Operation(BaseModel):
    """An execution of an adversary profile against agents."""

    id: str = Field(description="Unique operation identifier")
    name: str = Field(default="")
    state: str = Field(default="")
    adversary: Optional[Adversary] = None
    planner: Optional[dict[str, Any]] = None
    source: Optional[dict[str, Any]] = None
    host_group: list[Agent] = Field(default_factory=list)
    chain: list[Link] = Field(default_factory=list)
    start: Optional[str] = None
    finish: Optional[str] = None
    group: str = Field(default="")
    jitter: str = Field(default="")
    autonomous: int = Field(default=1)
    auto_close: bool = False
    obfuscator: str = Field(default="plain-text")
    use_learning_parsers: bool = True
    visibility: int = Field(default=51)
    objective: Optional[dict[str, Any]] = None

    model_config = {"extra": "allow"}

    def summary(self) -> dict[str, Any]:
        """Compact representation for list views."""
        return {
            "id": self.id,
            "name": self.name,
            "state": self.state,
            "adversary": self.adversary.name if self.adversary else None,
            "links_count": len(self.chain),
            "start": self.start,
            "finish": self.finish,
        }
