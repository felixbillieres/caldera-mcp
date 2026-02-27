"""Discovery and health-check tools."""

from __future__ import annotations

from typing import Any

from fastmcp import Context, FastMCP

from caldera_mcp import __version__
from caldera_mcp.server import CalderaContext


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def health_check(ctx: Context) -> dict[str, Any]:
        """Check whether the Caldera API is reachable.

        Returns a dict with ``healthy`` (bool) and ``url``.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        healthy = await app.client.health()
        return {"healthy": healthy, "url": app.settings.url}

    @mcp.tool()
    async def server_info(ctx: Context) -> dict[str, Any]:
        """Return Caldera MCP server information.

        Includes version, configured URL, available tactics (discovered
        dynamically from loaded abilities), agent count, and planner list.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        client = app.client

        agents = await client.get_agents()
        tactics = await client.get_tactics()
        planners = await client.get_planners()

        return {
            "mcp_version": __version__,
            "caldera_url": app.settings.url,
            "agent_count": len(agents),
            "available_tactics": tactics,
            "available_planners": [
                {"id": p.get("id", ""), "name": p.get("name", "")} for p in planners
            ],
        }
