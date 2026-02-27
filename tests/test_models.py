"""Tests for Pydantic models."""

from __future__ import annotations

import base64

import pytest

from caldera_mcp.models import Ability, Agent, Executor, Link, LinkStatus, Operation

from tests.conftest import make_ability, make_agent, make_executor, make_link, make_operation


class TestExecutor:
    def test_create_basic(self):
        e = make_executor()
        assert e.name == "sh"
        assert e.platform == "linux"
        assert e.command == "whoami"

    def test_extra_fields_allowed(self):
        e = Executor.model_validate({"name": "sh", "platform": "linux", "custom_field": 42})
        assert e.model_extra["custom_field"] == 42


class TestAbility:
    def test_summary(self):
        a = make_ability()
        s = a.summary()
        assert s["ability_id"] == "aaaa-bbbb-cccc-dddd"
        assert s["tactic"] == "discovery"
        assert "linux" in s["platforms"]

    def test_extra_fields_allowed(self):
        data = make_ability().model_dump()
        data["new_api_field"] = "value"
        a = Ability.model_validate(data)
        assert a.model_extra["new_api_field"] == "value"


class TestAgent:
    def test_summary(self):
        a = make_agent()
        s = a.summary()
        assert s["paw"] == "test-paw-001"
        assert s["platform"] == "linux"


class TestLink:
    def test_status_label(self):
        link = make_link(status=1)
        assert link.status_label == "success"

        link2 = make_link(status=-2)
        assert link2.status_label == "error"

    def test_decoded_output(self):
        raw = base64.b64encode(b"hello world").decode()
        link = make_link(output=raw)
        assert link.decoded_output == "hello world"

    def test_decoded_output_empty(self):
        link = make_link(output=None)
        assert link.decoded_output == ""

    def test_unknown_status(self):
        link = make_link(status=999)
        assert "unknown" in link.status_label


class TestOperation:
    def test_summary(self):
        op = make_operation()
        s = op.summary()
        assert s["id"] == "op-001"
        assert s["state"] == "paused"
        assert s["adversary"] == "Test Adversary"
        assert s["links_count"] == 0
