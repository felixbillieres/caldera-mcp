"""Async HTTP client for the Caldera REST API v2."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import httpx

from caldera_mcp.config import CalderaSettings
from caldera_mcp.exceptions import (
    CalderaAPIError,
    CalderaAuthError,
    CalderaConnectionError,
    CalderaNotFoundError,
)
from caldera_mcp.models import Ability, Adversary, Agent, Link, Operation

logger = logging.getLogger(__name__)


class CalderaClient:
    """Async wrapper around the Caldera REST API v2.

    Handles authentication, retries with exponential backoff,
    and maps HTTP errors to typed exceptions.
    """

    def __init__(self, settings: CalderaSettings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(
            base_url=settings.api_base_url,
            headers={
                "KEY": settings.api_key.get_secret_value(),
                "Content-Type": "application/json",
            },
            timeout=httpx.Timeout(settings.timeout),
            verify=settings.verify_ssl,
        )
        self._max_retries = settings.max_retries

    # ------------------------------------------------------------------
    # Internal request handler
    # ------------------------------------------------------------------

    async def _request(
        self,
        method: str,
        endpoint: str,
        json: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """Execute an HTTP request with retry and error mapping."""
        last_error: Exception | None = None

        for attempt in range(self._max_retries + 1):
            try:
                response = await self._client.request(
                    method,
                    endpoint.lstrip("/"),
                    json=json,
                    params=params,
                )
                return self._handle_response(response)

            except httpx.ConnectError as exc:
                last_error = CalderaConnectionError(
                    f"Cannot connect to Caldera at {self._settings.url}: {exc}"
                )
            except httpx.TimeoutException as exc:
                last_error = CalderaConnectionError(f"Request timed out: {exc}")
            except CalderaAPIError:
                raise
            except httpx.HTTPError as exc:
                last_error = CalderaConnectionError(str(exc))

            if attempt < self._max_retries:
                wait = 2**attempt
                logger.warning(
                    "Request %s %s failed (attempt %d/%d), retrying in %ds",
                    method,
                    endpoint,
                    attempt + 1,
                    self._max_retries + 1,
                    wait,
                )
                await asyncio.sleep(wait)

        raise last_error  # type: ignore[misc]

    @staticmethod
    def _handle_response(response: httpx.Response) -> Any:
        """Map HTTP status codes to typed exceptions."""
        if response.status_code == 401 or response.status_code == 403:
            raise CalderaAuthError(response.text)
        if response.status_code == 404:
            raise CalderaNotFoundError(response.text)
        if response.status_code >= 400:
            raise CalderaAPIError(response.status_code, response.text)
        if not response.content:
            return None
        return response.json()

    # ------------------------------------------------------------------
    # Health
    # ------------------------------------------------------------------

    async def health(self) -> bool:
        """Return True if the Caldera API is reachable."""
        try:
            await self._request("GET", "/health")
            return True
        except CalderaError:
            return False
        except Exception:
            return False

    # ------------------------------------------------------------------
    # Agents
    # ------------------------------------------------------------------

    async def get_agents(self) -> list[Agent]:
        data = await self._request("GET", "/agents")
        return [Agent.model_validate(a) for a in (data or [])]

    async def get_agent(self, paw: str) -> Agent:
        data = await self._request("GET", f"/agents/{paw}")
        return Agent.model_validate(data)

    # ------------------------------------------------------------------
    # Abilities
    # ------------------------------------------------------------------

    async def get_abilities(self) -> list[Ability]:
        data = await self._request("GET", "/abilities")
        return [Ability.model_validate(a) for a in (data or [])]

    async def get_ability(self, ability_id: str) -> Ability:
        data = await self._request("GET", f"/abilities/{ability_id}")
        return Ability.model_validate(data)

    async def create_ability(self, body: dict[str, Any]) -> Ability:
        data = await self._request("POST", "/abilities", json=body)
        return Ability.model_validate(data)

    # ------------------------------------------------------------------
    # Adversaries
    # ------------------------------------------------------------------

    async def get_adversaries(self) -> list[Adversary]:
        data = await self._request("GET", "/adversaries")
        return [Adversary.model_validate(a) for a in (data or [])]

    async def get_adversary(self, adversary_id: str) -> Adversary:
        data = await self._request("GET", f"/adversaries/{adversary_id}")
        return Adversary.model_validate(data)

    async def create_adversary(
        self,
        name: str,
        description: str,
        atomic_ordering: list[str],
    ) -> Adversary:
        import uuid

        body = {
            "adversary_id": str(uuid.uuid4()),
            "name": name,
            "description": description,
            "atomic_ordering": atomic_ordering,
        }
        data = await self._request("POST", "/adversaries", json=body)
        return Adversary.model_validate(data)

    # ------------------------------------------------------------------
    # Operations
    # ------------------------------------------------------------------

    async def get_operations(self) -> list[Operation]:
        data = await self._request("GET", "/operations")
        return [Operation.model_validate(o) for o in (data or [])]

    async def get_operation(self, operation_id: str) -> Operation:
        data = await self._request("GET", f"/operations/{operation_id}")
        return Operation.model_validate(data)

    async def create_operation(
        self,
        name: str,
        adversary_id: str,
        state: str = "paused",
        planner_id: str = "aaa7c857-37a0-4c4a-85f7-4e9f7f30e31a",
        source_id: str = "ed32b9c3-9593-4c33-b0db-e2007315096b",
        group: str = "",
        auto_close: bool = False,
        jitter: str = "2/4",
    ) -> Operation:
        body = {
            "name": name,
            "adversary": {"adversary_id": adversary_id},
            "planner": {"id": planner_id},
            "source": {"id": source_id},
            "state": state,
            "group": group,
            "auto_close": auto_close,
            "jitter": jitter,
            "autonomous": 1,
            "obfuscator": "plain-text",
            "visibility": 51,
            "use_learning_parsers": True,
        }
        data = await self._request("POST", "/operations", json=body)
        return Operation.model_validate(data)

    async def update_operation_state(self, operation_id: str, state: str) -> dict[str, Any]:
        data = await self._request(
            "PATCH", f"/operations/{operation_id}", json={"state": state}
        )
        return data or {}

    # ------------------------------------------------------------------
    # Links
    # ------------------------------------------------------------------

    async def get_operation_links(self, operation_id: str) -> list[Link]:
        data = await self._request("GET", f"/operations/{operation_id}/links")
        return [Link.model_validate(lnk) for lnk in (data or [])]

    async def get_link_result(self, operation_id: str, link_id: str) -> dict[str, Any]:
        data = await self._request(
            "GET", f"/operations/{operation_id}/links/{link_id}/result"
        )
        return data or {}

    async def add_link(
        self,
        operation_id: str,
        ability_id: str,
        paw: str,
        executor: str,
    ) -> dict[str, Any]:
        body = {
            "ability_id": ability_id,
            "paw": paw,
            "executor": {"name": executor},
        }
        data = await self._request(
            "POST", f"/operations/{operation_id}/links", json=body
        )
        return data or {}

    # ------------------------------------------------------------------
    # Payloads
    # ------------------------------------------------------------------

    async def get_payloads(self) -> list[str]:
        data = await self._request("GET", "/payloads")
        return data if isinstance(data, list) else []

    # ------------------------------------------------------------------
    # Dynamic discovery (scalability)
    # ------------------------------------------------------------------

    async def get_tactics(self) -> list[str]:
        """Dynamically discover all tactics from loaded abilities."""
        abilities = await self.get_abilities()
        return sorted({a.tactic for a in abilities if a.tactic})

    async def get_planners(self) -> list[dict[str, Any]]:
        data = await self._request("GET", "/planners")
        return data if isinstance(data, list) else []

    async def get_sources(self) -> list[dict[str, Any]]:
        data = await self._request("GET", "/sources")
        return data if isinstance(data, list) else []

    async def get_objectives(self) -> list[dict[str, Any]]:
        data = await self._request("GET", "/objectives")
        return data if isinstance(data, list) else []

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()
