"""Structured logging configuration with mandatory secret and credential redaction."""

import logging
import re
import sys

from app.core.config import get_settings

# Regex patterns matching potential secrets:
# 1. Database URLs containing passwords: postgresql://user:pass@host
DATABASE_URL_PATTERN = re.compile(r":([^:@/]+)@")
# 2. Key-value pairs for password, secret, token, api_key:
SECRET_KV_PATTERN = re.compile(
    r'(?i)(password|secret|token|api_key|access_key|private_key)\s*[:=]\s*["\']?([^"\'\s,;]+)["\']?'
)
# 3. Bearer tokens:
BEARER_PATTERN = re.compile(r"(?i)bearer\s+([a-zA-Z0-9_\-\.]+)")
# 4. Raw API keys:
OPENAI_KEY_PATTERN = re.compile(r"sk-[a-zA-Z0-9_\-]{20,}")
GEMINI_KEY_PATTERN = re.compile(r"AIza[0-9A-Za-z-_]{35}")


def redact_sensitive_text(text: str) -> str:
    """Scrub passwords, tokens, API keys, and database connection secrets from text."""
    if not isinstance(text, str):
        return text

    # Redact database URL passwords: :pass@ -> :***@
    redacted = DATABASE_URL_PATTERN.sub(r":***@", text)
    # Redact secret key-value assignments
    redacted = SECRET_KV_PATTERN.sub(r"\1=***", redacted)
    # Redact Bearer tokens
    redacted = BEARER_PATTERN.sub(r"Bearer ***", redacted)
    # Redact raw API keys
    redacted = OPENAI_KEY_PATTERN.sub(r"sk-***", redacted)
    redacted = GEMINI_KEY_PATTERN.sub(r"AIza***", redacted)

    return redacted


class SecretRedactionFilter(logging.Filter):
    """Logging filter that ensures no passwords or secrets are printed to output or files."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            # First merge message and args if args exist, to prevent % formatting breakage
            if record.args:
                record.msg = str(record.msg) % record.args
                record.args = ()
            if isinstance(record.msg, str):
                record.msg = redact_sensitive_text(record.msg)
        except Exception:
            # If formatting fails or args type is non-tuple, fall back safely
            if isinstance(record.msg, str):
                record.msg = redact_sensitive_text(str(record.msg))
        return True


def setup_logging(log_level: str | None = None) -> None:
    """Configure root and application loggers with secret redaction."""
    settings = get_settings()
    level = getattr(logging, (log_level or getattr(settings, "LOG_LEVEL", "INFO")).upper(), logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Clear existing handlers to prevent duplicates
    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(formatter)
    console_handler.addFilter(SecretRedactionFilter())

    root_logger.addHandler(console_handler)


def get_logger(name: str) -> logging.Logger:
    """Retrieve logger instance with secret filtering guaranteed."""
    logger = logging.getLogger(name)
    # Ensure filter is attached to logger as well
    if not any(isinstance(f, SecretRedactionFilter) for f in logger.filters):
        logger.addFilter(SecretRedactionFilter())
    return logger

