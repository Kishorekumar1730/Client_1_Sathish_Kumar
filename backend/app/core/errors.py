"""Custom exceptions for GovSchemes AI Agent pipeline."""


class GovSchemesAgentException(Exception):
    """Base exception for all agent pipeline errors."""


class SSRFProtectionError(GovSchemesAgentException):
    """Raised when a URL attempts to target a private, reserved, loopback, or metadata destination."""


class DomainNotAllowedError(GovSchemesAgentException):
    """Raised when a URL hostname is not on the approved government domain registry allowlist."""


class RobotsDisallowedError(GovSchemesAgentException):
    """Raised when robots.txt disallows automated retrieval for the target URL."""


class FetchError(GovSchemesAgentException):
    """Raised when safe fetching fails due to network, status, or protocol violations."""

    def __init__(self, message: str, status_code: int | None = None, url: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.url = url


class OversizedContentError(FetchError):
    """Raised when response body exceeds maximum allowed bytes limit."""


class ContentCleaningError(GovSchemesAgentException):
    """Raised when HTML cleaning fails to produce usable text or structure."""


class LLMExtractionError(GovSchemesAgentException):
    """Raised when LLM processing or parsing fails."""


class SchemeValidationError(GovSchemesAgentException):
    """Raised when candidate scheme data fails critical validation rules."""


class DatabaseHealthError(GovSchemesAgentException):
    """Raised when database health check or connectivity fails."""


class DatabaseWriteBlockedError(GovSchemesAgentException):
    """Raised when an unapproved database write is attempted."""

