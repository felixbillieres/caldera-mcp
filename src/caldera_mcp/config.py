"""Configuration via environment variables (CALDERA_ prefix)."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class CalderaSettings(BaseSettings):
    """Caldera MCP server settings.

    All values can be set via environment variables prefixed with ``CALDERA_``
    or through a ``.env`` file in the working directory.

    Example::

        export CALDERA_URL=http://10.0.0.5:8888
        export CALDERA_API_KEY=my-secret-key
    """

    model_config = SettingsConfigDict(
        env_prefix="CALDERA_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Caldera connection
    url: str = Field(
        default="http://localhost:8888",
        description="Caldera server base URL (without /api/v2 suffix)",
    )
    api_key: SecretStr = Field(
        description="Caldera REST API key",
    )
    timeout: int = Field(default=30, ge=1, description="HTTP request timeout in seconds")
    verify_ssl: bool = Field(default=True, description="Verify TLS certificates")
    max_retries: int = Field(default=3, ge=0, le=10, description="Max retry attempts on failure")

    # MCP transport
    mcp_transport: Literal["stdio", "streamable-http"] = Field(
        default="stdio",
        description="MCP transport protocol",
    )
    mcp_host: str = Field(default="0.0.0.0", description="HTTP transport bind host")
    mcp_port: int = Field(
        default=8000, ge=1, le=65535, description="HTTP transport bind port"
    )

    @property
    def api_base_url(self) -> str:
        """Full API v2 base URL."""
        return f"{self.url.rstrip('/')}/api/v2"


@lru_cache
def get_settings() -> CalderaSettings:
    """Cached singleton settings instance."""
    return CalderaSettings()  # type: ignore[call-arg]
