"""Abstract base class for AI/LLM providers in GovSchemes AI Agent."""

from abc import ABC, abstractmethod
from typing import Any

from app.agent.cleaner import CleanedWebpage
from app.schemas.agent import CandidateScheme


class BaseLLMProvider(ABC):
    """Abstract interface defining the contract for LLM-based government scheme extraction."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Name of the provider (e.g. 'openai', 'mock')."""

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Identifier of the underlying model (e.g. 'gpt-4o-mini', 'synthetic-mock-v1')."""

    @abstractmethod
    def extract_schemes(
        self,
        cleaned_page: CleanedWebpage,
        context: dict[str, Any] | None = None,
    ) -> list[CandidateScheme]:
        """Extract structured CandidateScheme records from cleaned webpage content.

        Must adhere to prompt injection boundaries and output validation.
        """
