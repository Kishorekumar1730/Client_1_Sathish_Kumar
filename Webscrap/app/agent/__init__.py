"""GovSchemes AI Agent Core Processing Pipeline (Phase 2A).

Provides government source registry, safe webpage fetching, HTML extraction and cleaning,
AI-based scheme extraction, deterministic validation, in-memory duplicate detection,
link verification, and dry-run execution.
"""

from app.agent.cleaner import CleanedWebpage, HTMLContentCleaner, default_cleaner
from app.agent.dry_run import DryRunPipelineService, default_dry_run_service
from app.agent.duplicates import InMemoryDuplicateDetector, default_duplicate_detector
from app.agent.extractor import SchemeExtractorService, default_extractor
from app.agent.fetcher import SafeWebpageFetcher, default_fetcher, normalize_url
from app.agent.llm import (
    BaseLLMProvider,
    GeminiLLMProvider,
    MockLLMProvider,
    OpenAILLMProvider,
    get_llm_provider,
)
from app.agent.registry import SourceRegistry, default_source_registry
from app.agent.ssrf import validate_url_ssrf_safety
from app.agent.validator import DeterministicSchemeValidator, default_validator
from app.agent.verifier import SafeLinkVerifier, default_link_verifier

__all__ = [
    "BaseLLMProvider",
    "CleanedWebpage",
    "DeterministicSchemeValidator",
    "DryRunPipelineService",
    "GeminiLLMProvider",
    "HTMLContentCleaner",
    "InMemoryDuplicateDetector",
    "MockLLMProvider",
    "OpenAILLMProvider",
    "SafeLinkVerifier",
    "SafeWebpageFetcher",
    "SchemeExtractorService",
    "SourceRegistry",
    "default_cleaner",
    "default_dry_run_service",
    "default_duplicate_detector",
    "default_extractor",
    "default_fetcher",
    "default_link_verifier",
    "default_source_registry",
    "default_validator",
    "get_llm_provider",
    "normalize_url",
    "validate_url_ssrf_safety",
]
