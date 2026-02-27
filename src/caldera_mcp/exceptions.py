"""Exception hierarchy for Caldera MCP."""


class CalderaError(Exception):
    """Base exception for all Caldera-related errors."""


class CalderaConnectionError(CalderaError):
    """Failed to connect to the Caldera API."""


class CalderaAPIError(CalderaError):
    """Caldera API returned an error response."""

    def __init__(self, status_code: int, detail: str = ""):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"HTTP {status_code}: {detail}")


class CalderaNotFoundError(CalderaAPIError):
    """Requested resource was not found (404)."""

    def __init__(self, detail: str = "Resource not found"):
        super().__init__(404, detail)


class CalderaAuthError(CalderaAPIError):
    """Authentication failed (401/403)."""

    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(401, detail)
