"""Tests for CalderaClient HTTP interactions."""

from __future__ import annotations

import json

import httpx
import pytest

from caldera_mcp.client import CalderaClient
from caldera_mcp.config import CalderaSettings
from caldera_mcp.exceptions import CalderaAuthError, CalderaNotFoundError, CalderaAPIError


@pytest.fixture
def settings() -> CalderaSettings:
    return CalderaSettings(
        url="http://test-caldera:8888",
        api_key="test-key",  # type: ignore[arg-type]
        timeout=5,
        max_retries=0,
    )


@pytest.fixture
def client(settings: CalderaSettings) -> CalderaClient:
    return CalderaClient(settings)


class TestHandleResponse:
    def test_success_json(self):
        response = httpx.Response(200, json={"ok": True})
        result = CalderaClient._handle_response(response)
        assert result == {"ok": True}

    def test_success_empty(self):
        response = httpx.Response(200, content=b"")
        result = CalderaClient._handle_response(response)
        assert result is None

    def test_404_raises(self):
        response = httpx.Response(404, text="Not found")
        with pytest.raises(CalderaNotFoundError):
            CalderaClient._handle_response(response)

    def test_401_raises(self):
        response = httpx.Response(401, text="Unauthorized")
        with pytest.raises(CalderaAuthError):
            CalderaClient._handle_response(response)

    def test_403_raises(self):
        response = httpx.Response(403, text="Forbidden")
        with pytest.raises(CalderaAuthError):
            CalderaClient._handle_response(response)

    def test_500_raises(self):
        response = httpx.Response(500, text="Internal error")
        with pytest.raises(CalderaAPIError) as exc_info:
            CalderaClient._handle_response(response)
        assert exc_info.value.status_code == 500
