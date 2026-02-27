"""Operation lifecycle tools."""

from __future__ import annotations

from typing import Any, Optional

from fastmcp import Context, FastMCP

from caldera_mcp.server import CalderaContext


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_operations(ctx: Context) -> list[dict[str, Any]]:
        """List all Caldera operations.

        Returns:
            A list of operation summaries (id, name, state, adversary, link count).
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        operations = await app.client.get_operations()
        return [op.summary() for op in operations]

    @mcp.tool()
    async def get_operation(
        ctx: Context,
        operation_id: str,
        include_links: bool = False,
    ) -> dict[str, Any]:
        """Get details of a specific operation.

        Args:
            operation_id: The operation UUID.
            include_links: If True, include full link chain with decoded output.

        Returns:
            Operation details. If ``include_links`` is True, each link
            includes its decoded (base64) output.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        operation = await app.client.get_operation(operation_id)
        result = operation.summary()

        if include_links:
            links = []
            for link in operation.chain:
                link_data = link.summary()
                link_data["output"] = link.decoded_output
                link_data["command"] = link.command
                links.append(link_data)
            result["links"] = links

        return result

    @mcp.tool()
    async def create_operation(
        ctx: Context,
        name: str,
        adversary_id: str,
        state: str = "paused",
        group: str = "",
        planner_id: Optional[str] = None,
        auto_close: bool = False,
    ) -> dict[str, Any]:
        """Create a new operation.

        An operation executes an adversary profile against a group of agents.
        By default it starts in ``paused`` state.

        Args:
            name: Name for the new operation.
            adversary_id: UUID of the adversary profile to use.
            state: Initial state — ``paused`` (default), ``running``, ``cleanup``.
            group: Agent group to target (empty = all agents).
            planner_id: UUID of the planner (None = default atomic planner).
            auto_close: Whether to automatically close when complete.

        Returns:
            The created operation details.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        kwargs: dict[str, Any] = {
            "name": name,
            "adversary_id": adversary_id,
            "state": state,
            "group": group,
            "auto_close": auto_close,
        }
        if planner_id:
            kwargs["planner_id"] = planner_id

        operation = await app.client.create_operation(**kwargs)
        return operation.summary()

    @mcp.tool()
    async def update_operation_state(
        ctx: Context,
        operation_id: str,
        state: str,
    ) -> dict[str, Any]:
        """Change the state of an existing operation.

        Args:
            operation_id: The operation UUID.
            state: New state — ``running``, ``paused``, ``cleanup``, ``finished``.

        Returns:
            Updated operation data from the API.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        return await app.client.update_operation_state(operation_id, state)

    @mcp.tool()
    async def get_link_result(
        ctx: Context,
        operation_id: str,
        link_id: str,
    ) -> dict[str, Any]:
        """Get the execution result of a specific link in an operation.

        The output is automatically base64-decoded.

        Args:
            operation_id: The operation UUID.
            link_id: The link UUID within the operation.

        Returns:
            Link result including decoded output.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        result = await app.client.get_link_result(operation_id, link_id)

        # Decode output if present
        import base64

        if "result" in result and result["result"]:
            try:
                raw = result["result"]
                if isinstance(raw, str):
                    result["decoded_output"] = base64.b64decode(raw).decode(
                        "utf-8", errors="replace"
                    )
            except Exception:
                result["decoded_output"] = result.get("result", "")

        return result

    @mcp.tool()
    async def add_link_to_operation(
        ctx: Context,
        operation_id: str,
        ability_id: str,
        paw: str,
        executor: str,
    ) -> dict[str, Any]:
        """Manually add a link (ability execution) to a running operation.

        Args:
            operation_id: The operation UUID.
            ability_id: UUID of the ability to execute.
            paw: PAW of the target agent.
            executor: Executor name to use (e.g. ``psh``, ``sh``, ``cmd``).

        Returns:
            The created link data.
        """
        app: CalderaContext = ctx.request_context.lifespan_context
        return await app.client.add_link(operation_id, ability_id, paw, executor)
