"""Tests for secret redaction in logs."""

import logging

from app.core.logging import SecretRedactionFilter, redact_sensitive_text


def test_redact_database_url_passwords():
    """Verify database connection strings with passwords are redacted."""
    raw = "Connecting to postgresql+psycopg2://admin:super_secret_pw@localhost:5432/govschemes"
    redacted = redact_sensitive_text(raw)
    assert "super_secret_pw" not in redacted
    assert "Connecting to postgresql+psycopg2://admin:***@localhost:5432/govschemes" == redacted


def test_redact_key_value_secrets():
    """Verify password, token, and api_key key-value patterns are redacted."""
    samples = [
        ('password="my_db_password"', 'password=***'),
        ("api_key='sk-1234567890abcdef'", "api_key=***"),
        ("token: 9988aabbcc", "token=***"),
        ("Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9", "Bearer ***"),
        ("Using key sk-abcdef12345678901234567890 in client", "Using key sk-*** in client"),
    ]
    for raw, expected in samples:
        redacted = redact_sensitive_text(raw)
        assert expected in redacted


def test_secret_redaction_filter(caplog):
    """Verify logging filter strips credentials from logger records."""
    logger = logging.getLogger("test_redaction_logger")
    logger.setLevel(logging.INFO)
    redaction_filter = SecretRedactionFilter()
    logger.addFilter(redaction_filter)

    with caplog.at_level(logging.INFO):
        logger.info(
            "Connecting with postgresql://user:mypassword@db.host:5432/govschemes with password=%s",
            "leaked_pass",
        )

    for record in caplog.records:
        assert "mypassword" not in record.message
        assert "leaked_pass" not in record.message
        assert "***" in record.message
