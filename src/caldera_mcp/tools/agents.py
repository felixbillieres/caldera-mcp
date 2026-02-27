"""Agent management tools."""

from __future__ import annotations

from typing import Any

from fastmcp import Context, FastMCP

from caldera_mcp.server import CalderaContext


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_agents(ctx: Context, alive_only: bool = False) -> list[dict[str, Any]]:
        """List all Caldera agents.

        Args:
            alive_only: If True, only return agents seen in the last 60 seconds.

        Returns:
            A list of agent summaries (paw, host, platform, group, etc.).
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        agents = await app.client.get_agents()

        if alive_only:
            from datetime import datetime, timedelta, timezone

            cutoff = datetime.now(timezone.utc) - timedelta(seconds=60)
            filtered = []
            for agent in agents:
                if agent.last_seen:
                    try:
                        seen = datetime.fromisoformat(agent.last_seen.replace("Z", "+00:00"))
                        if seen >= cutoff:
                            filtered.append(agent)
                    except ValueError:
                        filtered.append(agent)
                else:
                    filtered.append(agent)
            agents = filtered

        return [a.summary() for a in agents]

    @mcp.tool()
    async def get_agent(ctx: Context, paw: str) -> dict[str, Any]:
        """Get full details of a specific agent by its PAW identifier.

        Args:
            paw: The unique agent PAW string.

        Returns:
            Complete agent details including host, platform, executors, etc.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        agent = await app.client.get_agent(paw)
        return agent.model_dump()
