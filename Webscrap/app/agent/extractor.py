"""Scheme information extraction service coordinating cleaning, LLM invocation, and output assembly."""

from typing import Any

from app.agent.cleaner import CleanedWebpage, HTMLContentCleaner, default_cleaner
from app.agent.llm.base import BaseLLMProvider
from app.agent.llm.factory import get_llm_provider
from app.core.logging import get_logger
from app.schemas.agent import CandidateScheme

logger = get_logger(__name__)


class SchemeExtractorService:
    """Orchestrates structured scheme extraction from HTML or cleaned content via an LLM provider."""

    def __init__(
        self,
        cleaner: HTMLContentCleaner | None = None,
        llm_provider: BaseLLMProvider | None = None,
    ):
        self.cleaner = cleaner or default_cleaner
        self.llm_provider = llm_provider

    def extract_from_html(
        self,
        raw_html: str,
        source_url: str,
        provider_override: BaseLLMProvider | None = None,
        context: dict[str, Any] | None = None,
    ) -> list[CandidateScheme]:
        """Clean HTML and execute AI extraction to yield structured CandidateScheme records."""
        cleaned_page = self.cleaner.clean(raw_html, source_url)
        return self.extract_from_cleaned_page(
            cleaned_page=cleaned_page,
            provider_override=provider_override,
            context=context,
        )

    def extract_from_cleaned_page(
        self,
        cleaned_page: CleanedWebpage,
        provider_override: BaseLLMProvider | None = None,
        context: dict[str, Any] | None = None,
    ) -> list[CandidateScheme]:
        """Execute AI scheme extraction on an already sanitized and cleaned webpage."""
        provider = provider_override or self.llm_provider or get_llm_provider()

        logger.info(
            "Extracting schemes from '%s' using provider '%s' (model: '%s')",
            cleaned_page.source_url,
            provider.provider_name,
            provider.model_name,
        )

        candidates = provider.extract_schemes(cleaned_page, context=context)

        logger.info(
            "Successfully extracted %d candidate scheme(s) from '%s'",
            len(candidates),
            cleaned_page.source_url,
        )

        return candidates


# Global singleton instance
default_extractor = SchemeExtractorService()
