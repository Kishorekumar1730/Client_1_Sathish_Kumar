"""Factory for instantiating the appropriate LLM provider based on configuration."""

from typing import Any

from app.agent.llm.base import BaseLLMProvider
from app.agent.llm.gemini import GeminiLLMProvider
from app.agent.llm.mock import MockLLMProvider
from app.agent.llm.openai import OpenAILLMProvider
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def _is_configured(secret_obj: Any | None) -> bool:
    """Check if a secret is provided and not set to an empty or placeholder value."""
    if not secret_obj:
        return False
    val = secret_obj.get_secret_value().strip()
    placeholders = {
        "your_gemini_api_key_here",
        "your_openai_api_key_here",
        "dummy",
        "placeholder",
        "xxx",
    }
    return bool(val and val.lower() not in placeholders)


def get_llm_provider(
    provider_type: str | None = None,
    model_name: str | None = None,
) -> BaseLLMProvider:
    """Create and return configured LLM provider instance.

    Supports 'gemini' (default), 'mock', 'openai', or 'auto' (prioritizes Gemini, then OpenAI, else Mock).
    """
    settings = get_settings()
    selected_type = (provider_type or settings.LLM_PROVIDER).lower()

    if selected_type == "mock":
        logger.info("Initializing MockLLMProvider for offline/synthetic testing")
        return MockLLMProvider(model_name=model_name or "synthetic-mock-v1")

    if selected_type == "gemini":
        logger.info("Initializing GeminiLLMProvider with model '%s'", model_name or settings.GEMINI_MODEL)
        return GeminiLLMProvider(model_name=model_name)

    if selected_type == "openai":
        logger.info("Initializing OpenAILLMProvider with model '%s'", model_name or settings.OPENAI_MODEL)
        return OpenAILLMProvider(model_name=model_name)

    # 'auto' mode: Prioritize Google Gemini if a real (non-placeholder) API key is configured
    if _is_configured(settings.GEMINI_API_KEY):
        logger.info("Auto-selected GeminiLLMProvider (valid GEMINI_API_KEY detected)")
        return GeminiLLMProvider(model_name=model_name)

    # Secondary check: OpenAI
    if _is_configured(settings.OPENAI_API_KEY):
        logger.info("Auto-selected OpenAILLMProvider (valid OPENAI_API_KEY detected)")
        return OpenAILLMProvider(model_name=model_name)

    # Fall back to Mock
    logger.info(
        "Auto-selected MockLLMProvider (No valid GEMINI_API_KEY or OPENAI_API_KEY configured in environment). "
        "Real AI extraction remains unconfigured until an API key is provided."
    )
    return MockLLMProvider(model_name=model_name or "synthetic-mock-v1")
