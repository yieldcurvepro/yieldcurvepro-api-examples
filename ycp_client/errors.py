"""Typed errors used by the shared API client."""


class YCPClientError(RuntimeError):
    """Base error for client-side failures."""


class YCPAuthError(YCPClientError):
    """Raised on authentication or authorization failures."""


class YCPRateLimitError(YCPClientError):
    """Raised when API rate limits are hit."""
