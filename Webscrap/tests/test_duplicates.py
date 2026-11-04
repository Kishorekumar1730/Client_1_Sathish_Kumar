"""Tests for in-memory duplicate detection evaluated strictly within the current run session."""

from app.agent.duplicates import InMemoryDuplicateDetector, normalize_title
from app.schemas.agent import (
    CandidateScheme,
    DuplicateClassificationEnum,
    SchemeTypeEnum,
)


def test_normalize_title_removes_punctuation_and_spacing():
    """Verify title normalization creates consistent keys."""
    raw = "Pradhan Mantri   Awas Yojana (Urban) - 2026!"
    assert normalize_title(raw) == "pradhan mantri awas yojana urban 2026"


def test_exact_duplicate_detection_by_title():
    """Verify identical or case/punctuation-insensitive title is flagged as EXACT_DUPLICATE."""
    detector = InMemoryDuplicateDetector()

    cand1 = CandidateScheme(
        title="Pradhan Mantri Kisan Samman Nidhi",
        description="Direct income support of Rs 6,000 per year for farmer families.",
        scheme_type=SchemeTypeEnum.GRANT,
        source_url="https://pmkisan.gov.in",
    )
    detector.add_candidate(cand1)

    cand2 = CandidateScheme(
        title="pradhan mantri kisan samman nidhi!",  # Identical after normalization
        description="Another extraction of the same PM Kisan program.",
        scheme_type=SchemeTypeEnum.GRANT,
        source_url="https://myscheme.gov.in/pmkisan",
    )
    result = detector.check_duplicate(cand2)

    assert result.classification == DuplicateClassificationEnum.EXACT_DUPLICATE
    assert result.similarity_score == 1.0
    assert result.matched_title == "Pradhan Mantri Kisan Samman Nidhi"


def test_exact_duplicate_detection_by_official_url():
    """Verify distinct titles sharing the same official application URL are caught."""
    detector = InMemoryDuplicateDetector()

    cand1 = CandidateScheme(
        title="Jan Samarth Education Loan",
        description="Subsidized educational loans through government banks.",
        scheme_type=SchemeTypeEnum.CREDIT_LINKED,
        official_application_url="https://www.jansamarth.in/apply/education",
        source_url="https://jansamarth.in",
    )
    detector.add_candidate(cand1)

    cand2 = CandidateScheme(
        title="Central Sector Interest Subsidy for Higher Education",
        description="Interest subsidy during moratorium period on education loans.",
        scheme_type=SchemeTypeEnum.CREDIT_LINKED,
        official_application_url="https://www.jansamarth.in/apply/education",  # Same portal URL
        source_url="https://services.india.gov.in",
    )
    result = detector.check_duplicate(cand2)

    assert result.classification == DuplicateClassificationEnum.EXACT_DUPLICATE
    assert "Identical official application URL" in result.reason


def test_probable_duplicate_detection_via_token_overlap():
    """Verify near-identical titles are classified as PROBABLE_DUPLICATE."""
    detector = InMemoryDuplicateDetector()

    cand1 = CandidateScheme(
        title="Pradhan Mantri Matsya Sampada Yojana",
        description="Blue revolution scheme for development of fisheries sector.",
        scheme_type=SchemeTypeEnum.SUBSIDY,
        source_url="https://services.india.gov.in",
    )
    detector.add_candidate(cand1)

    # Missing "Pradhan Mantri" but shares "Matsya Sampada"
    cand2 = CandidateScheme(
        title="Matsya Sampada Scheme for Fishermen",
        description="Fisheries infrastructure and vessel subsidy assistance.",
        scheme_type=SchemeTypeEnum.SUBSIDY,
        source_url="https://myscheme.gov.in",
    )
    result = detector.check_duplicate(cand2)

    assert result.classification == DuplicateClassificationEnum.PROBABLE_DUPLICATE
    assert result.similarity_score >= 0.60


def test_unique_candidate_classification():
    """Verify distinct schemes are correctly marked as UNIQUE_CANDIDATE."""
    detector = InMemoryDuplicateDetector()

    cand1 = CandidateScheme(
        title="Stand-Up India Enterprise Loan",
        description="Loans for SC/ST and Women entrepreneurs.",
        source_url="https://standupmitra.in",
    )
    detector.add_candidate(cand1)

    cand2 = CandidateScheme(
        title="National Means-cum-Merit Scholarship",
        description="Scholarships for meritorious students from economically weaker sections.",
        source_url="https://scholarships.gov.in",
    )
    result = detector.check_duplicate(cand2)

    assert result.classification == DuplicateClassificationEnum.UNIQUE_CANDIDATE
    assert "current run candidates only" in result.disclaimer
