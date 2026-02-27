"""MCP server setup: lifespan management and tool registration."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

from fastmcp import FastMCP

from caldera_mcp.client import CalderaClient
from caldera_mcp.config import CalderaSettings, get_settings

logger = logging.getLogger(__name__)


@dataclass
class CalderaContext:
    """Application context injected into every tool via lifespan."""

    client: CalderaClient
    settings: CalderaSettings


@asynccontextmanager
async def lifespan(server: FastMCP) -> AsyncIterator[CalderaContext]:
    """Initialize the Caldera client and verify connectivity."""
    settings = get_settings()
    client = CalderaClient(settings)

    healthy = await client.health()
    if not healthy:
        logger.warning("Caldera API at %s is not reachable — tools may fail", settings.url)
    else:
        logger.info("Connected to Caldera at %s", settings.url)

    try:
        yield CalderaContext(client=client, settings=settings)
    finally:
        await client.close()
        logger.info("Caldera client closed")


def create_mcp_server() -> FastMCP:
    """Build and return the fully configured MCP server."""
    from caldera_mcp.tools.abilities import register as register_abilities
    from caldera_mcp.tools.adversaries import register as register_adversaries
    from caldera_mcp.tools.agents import register as register_agents
    from caldera_mcp.tools.discovery import register as register_discovery
    from caldera_mcp.tools.operations import register as register_operations
    from caldera_mcp.tools.payloads import register as register_payloads

    mcp = FastMCP(
        "caldera-mcp",
        instructions=(
            "MCP server for MITRE Caldera adversary emulation platform. "
            "Provides tools to manage agents, abilities, adversaries, "
            "operations, and payloads through the Caldera REST API v2."
        ),
        lifespan=lifespan,
    )

    register_discovery(mcp)
    register_agents(mcp)
    register_abilities(mcp)
    register_adversaries(mcp)
    register_operations(mcp)
    register_payloads(mcp)

    return mcp
