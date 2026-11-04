"""In-memory duplicate detection for GovSchemes AI Agent candidate records.

Evaluates candidates against records processed during the current run ONLY.
STRICTLY PROHIBITED: Querying production database records in Phase 2A.
"""

import re

from app.core.logging import get_logger
from app.schemas.agent import (
    CandidateScheme,
    DuplicateCheckResult,
    DuplicateClassificationEnum,
)

logger = get_logger(__name__)

# Common government welfare boilerplate tokens stripped to isolate distinct scheme core
SCHEME_STOPWORDS: set[str] = {
    "pradhan",
    "mantri",
    "yojana",
    "scheme",
    "mission",
    "program",
    "programme",
    "project",
    "rashtriya",
    "national",
    "central",
    "state",
    "bharat",
    "india",
    "pm",
    "the",
    "and",
    "for",
    "of",
    "in",
}


def normalize_title(title: str) -> str:
    """Normalize title by removing punctuation, extra spacing, and case folding."""
    if not title:
        return ""
    # Remove punctuation
    cleaned = re.sub(r"[^\w\s]", " ", title.lower())
    # Collapse multiple spaces
    return re.sub(r"\s+", " ", cleaned).strip()


def extract_semantic_tokens(title: str) -> set[str]:
    """Extract distinct semantic tokens excluding boilerplate stopwords."""
    norm = normalize_title(title)
    tokens = set(norm.split())
    filtered = {t for t in tokens if len(t) > 2 and t not in SCHEME_STOPWORDS}
    return filtered or tokens  # fall back to all tokens if all filtered


def compute_jaccard_similarity(set_a: set[str], set_b: set[str]) -> float:
    """Calculate Jaccard index between two token sets."""
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a.intersection(set_b))
    union = len(set_a.union(set_b))
    return intersection / union if union > 0 else 0.0


class InMemoryDuplicateDetector:
    """Detects exact and probable duplicates strictly among records in the current run session."""

    def __init__(self, existing_candidates: list[CandidateScheme] | None = None):
        self._processed_records: list[CandidateScheme] = []
        self._normalized_title_index: dict[str, str] = {}  # norm_title -> original_title
        self._url_index: dict[str, str] = {}  # url -> original_title

        if existing_candidates:
            for c in existing_candidates:
                self.add_candidate(c)

    def add_candidate(self, candidate: CandidateScheme) -> None:
        """Register a processed candidate scheme into in-memory session index."""
        norm_title = normalize_title(candidate.title)
        self._processed_records.append(candidate)
        self._normalized_title_index[norm_title] = candidate.title

        if candidate.official_application_url:
            self._url_index[candidate.official_application_url.strip().lower()] = candidate.title
        if candidate.official_information_url:
            self._url_index[candidate.official_information_url.strip().lower()] = candidate.title

    def check_duplicate(self, candidate: CandidateScheme) -> DuplicateCheckResult:
        """Check if candidate is an exact or probable duplicate against current-run session records."""
        norm_title = normalize_title(candidate.title)

        # 1. Exact normalized title match
        if norm_title in self._normalized_title_index:
            matched_original = self._normalized_title_index[norm_title]
            return DuplicateCheckResult(
                classification=DuplicateClassificationEnum.EXACT_DUPLICATE,
                matched_title=matched_original,
                similarity_score=1.0,
                reason=f"Exact normalized title match with previously processed candidate '{matched_original}'.",
            )

        # 2. Identical official URL match
        if candidate.official_application_url:
            app_url_clean = candidate.official_application_url.strip().lower()
            if app_url_clean in self._url_index:
                matched_title = self._url_index[app_url_clean]
                return DuplicateCheckResult(
                    classification=DuplicateClassificationEnum.EXACT_DUPLICATE,
                    matched_title=matched_title,
                    similarity_score=1.0,
                    reason=f"Identical official application URL matches candidate '{matched_title}'.",
                )

        # 3. Probable duplicate via semantic token overlap
        candidate_tokens = extract_semantic_tokens(candidate.title)
        best_match_title: str | None = None
        best_score = 0.0

        for existing in self._processed_records:
            existing_tokens = extract_semantic_tokens(existing.title)
            score = compute_jaccard_similarity(candidate_tokens, existing_tokens)
            if score > best_score:
                best_score = score
                best_match_title = existing.title

        # Thresholds: Jaccard >= 0.60 indicates a probable duplicate (e.g. sharing 2 of 3 core tokens)
        if best_score >= 0.60 and best_match_title:
            return DuplicateCheckResult(
                classification=DuplicateClassificationEnum.PROBABLE_DUPLICATE,
                matched_title=best_match_title,
                similarity_score=round(best_score, 3),
                reason=(
                    f"High semantic token overlap ({best_score:.1%}) with '{best_match_title}'. "
                    f"Requires human review to confirm distinction."
                ),
            )

        # 4. Unique candidate in current run
        return DuplicateCheckResult(
            classification=DuplicateClassificationEnum.UNIQUE_CANDIDATE,
            matched_title=best_match_title if best_score > 0.3 else None,
            similarity_score=round(best_score, 3),
            reason="No exact title, URL, or high semantic token collision in current run session.",
        )


# Global singleton detector instance
default_duplicate_detector = InMemoryDuplicateDetector()
