"""Payload listing tools."""

from __future__ import annotations

from fastmcp import Context, FastMCP

from caldera_mcp.server import CalderaContext


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_payloads(ctx: Context) -> list[str]:
        """List all available payloads on the Caldera server.

        Returns:
            A list of payload filenames.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        return await app.client.get_payloads()
