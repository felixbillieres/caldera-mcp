"""Adversary management tools."""

from __future__ import annotations

from typing import Any, Optional

from fastmcp import Context, FastMCP

from caldera_mcp.server import CalderaContext


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_adversaries(ctx: Context) -> list[dict[str, Any]]:
        """List all Caldera adversary profiles.

        Returns:
            A list of adversary summaries (id, name, description, ability count).
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        adversaries = await app.client.get_adversaries()
        return [a.summary() for a in adversaries]

    @mcp.tool()
    async def get_adversary(ctx: Context, adversary_id: str) -> dict[str, Any]:
        """Get full details of a specific adversary profile.

        Args:
            adversary_id: The UUID of the adversary.

        Returns:
            Complete adversary details including ordered ability list.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        adversary = await app.client.get_adversary(adversary_id)
        return adversary.model_dump()

    @mcp.tool()
    async def find_adversary(
        ctx: Context,
        name: Optional[str] = None,
        ability_id: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        """Find adversaries by name or by ability ID.

        At least one filter must be provided. Searches are case-insensitive
        for name, exact match for ability_id.

        Args:
            name: Partial or full adversary name (case-insensitive).
            ability_id: UUID of an ability — returns adversaries that use it.

        Returns:
            A list of matching adversary summaries.
        """
        if not name and not ability_id:
            return [{"error": "Provide at least 'name' or 'ability_id'"}]

        app: CalderaContext = ctx.request_context.lifespan_context
        adversaries = await app.client.get_adversaries()
        results = []

        for adv in adversaries:
            if name and name.lower() not in adv.name.lower():
                continue
            if ability_id and ability_id not in adv.atomic_ordering:
                continue
            results.append(adv.summary())

        return results

    @mcp.tool()
    async def create_adversary(
        ctx: Context,
        name: str,
        description: str,
        ability_ids: list[str],
    ) -> dict[str, Any]:
        """Create a new adversary profile.

        An adversary is an ordered list of abilities that form an attack
        scenario. The order of ``ability_ids`` defines execution sequence.

        Args:
            name: Name of the new adversary.
            description: What this adversary profile does.
            ability_ids: Ordered list of ability UUIDs (atomic_ordering).

        Returns:
            The created adversary details.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        adversary = await app.client.create_adversary(name, description, ability_ids)
        return adversary.model_dump()
