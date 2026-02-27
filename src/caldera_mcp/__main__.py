"""Entry point: ``python -m caldera_mcp`` or ``caldera-mcp`` CLI."""

from __future__ import annotations

import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    stream=sys.stderr,
)
# Silence noisy transports
for _mod in ("httpcore", "httpx", "mcp.server.lowlevel.server"):
    logging.getLogger(_mod).setLevel(logging.WARNING)


def main() -> None:
    from caldera_mcp.config import get_settings
    from caldera_mcp.server import create_mcp_server

    settings = get_settings()
    mcp = create_mcp_server()

    if settings.mcp_transport == "streamable-http":
        mcp.run(transport="streamable-http", host=settings.mcp_host, port=settings.mcp_port)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
