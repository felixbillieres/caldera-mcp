"""Ability query and search tools."""

from __future__ import annotations

from typing import Any, Optional

from fastmcp import Context, FastMCP

from caldera_mcp.server import CalderaContext


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_abilities(
        ctx: Context,
        tactic: Optional[str] = None,
        technique_id: Optional[str] = None,
        plugin: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        """List Caldera abilities with optional filters.

        Filters are applied dynamically — no hardcoded values. Pass any
        tactic, technique_id, or plugin that exists in your Caldera instance.

        Args:
            tactic: Filter by MITRE ATT&CK tactic (e.g. ``discovery``).
            technique_id: Filter by technique ID (e.g. ``T1059.001``).
            plugin: Filter by plugin name (e.g. ``stockpile``, ``atomic``).

        Returns:
            A list of ability summaries.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        abilities = await app.client.get_abilities()

        if tactic:
            abilities = [a for a in abilities if a.tactic == tactic]
        if technique_id:
            abilities = [a for a in abilities if a.technique_id == technique_id]
        if plugin:
            abilities = [a for a in abilities if a.plugin == plugin]

        return [a.summary() for a in abilities]

    @mcp.tool()
    async def get_ability(ctx: Context, ability_id: str) -> dict[str, Any]:
        """Get full details of a specific ability.

        Args:
            ability_id: The UUID of the ability.

        Returns:
            Complete ability details including executors, requirements, etc.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        ability = await app.client.get_ability(ability_id)
        return ability.model_dump()

    @mcp.tool()
    async def search_abilities(
        ctx: Context,
        query: str,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Free-text search across all abilities.

        Searches ability name, description, technique name, and tactic.
        Case-insensitive. Returns up to ``limit`` results.

        Args:
            query: Search terms (space-separated, all must match).
            limit: Maximum number of results to return.

        Returns:
            A list of matching ability summaries.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        abilities = await app.client.get_abilities()

        terms = query.lower().split()
        matches = []
        for ability in abilities:
            searchable = " ".join(
                [
                    ability.name,
                    ability.description,
                    ability.tactic,
                    ability.technique_name or "",
                    ability.technique_id or "",
                ]
            ).lower()

            if all(term in searchable for term in terms):
                matches.append(ability.summary())
                if len(matches) >= limit:
                    break

        return matches
