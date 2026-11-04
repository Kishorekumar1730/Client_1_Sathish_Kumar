"""Deterministic data validation engine for candidate scheme records.

Evaluates structural integrity, URL formats, approved domain compliance, numeric boundaries,
semantic contradictions, and evidentiary grounding without relying on probabilistic model guesses.
"""

import re
import urllib.parse

from app.agent.registry import SourceRegistry, default_source_registry
from app.core.logging import get_logger
from app.schemas.agent import (
    CandidateScheme,
    LifecycleStatusEnum,
    ProgramMechanismTypeEnum,
    SchemeTypeEnum,
    SchemeValidationReport,
    ValidationIssue,
    ValidationIssueSeverity,
    ValidationStatusEnum,
)

logger = get_logger(__name__)

# Non-loan scheme types that contradict a positive max_loan_amount
NON_LOAN_SCHEME_TYPES = {
    SchemeTypeEnum.SCHOLARSHIP,
    SchemeTypeEnum.IN_KIND_BENEFIT,
    SchemeTypeEnum.GRANT,
}


class DeterministicSchemeValidator:
    """Performs deterministic schema, domain, numeric, and evidence validation on candidate schemes."""

    def __init__(self, registry: SourceRegistry | None = None):
        self.registry = registry or default_source_registry

    def validate_scheme(self, scheme: CandidateScheme) -> SchemeValidationReport:
        """Execute all deterministic validation checks on a candidate scheme record."""
        issues: list[ValidationIssue] = []
        has_contradictions = False

        # 1. Required Fields Check
        if not scheme.title or len(scheme.title.strip()) < 5:
            issues.append(
                ValidationIssue(
                    field="title",
                    rule="required_min_length",
                    severity=ValidationIssueSeverity.CRITICAL,
                    message="Scheme title must be provided and have at least 5 characters.",
                )
            )

        if len(scheme.title or "") > 255:
            issues.append(
                ValidationIssue(
                    field="title",
                    rule="max_length_255",
                    severity=ValidationIssueSeverity.WARNING,
                    message="Scheme title exceeds standard database column limit (255 characters).",
                )
            )

        if not scheme.description or len(scheme.description.strip()) < 20:
            issues.append(
                ValidationIssue(
                    field="description",
                    rule="required_min_length",
                    severity=ValidationIssueSeverity.CRITICAL,
                    message="Scheme description must be provided and have at least 20 characters.",
                )
            )

        if not scheme.source_url:
            issues.append(
                ValidationIssue(
                    field="source_url",
                    rule="required",
                    severity=ValidationIssueSeverity.CRITICAL,
                    message="Source URL is strictly required for data provenance.",
                )
            )

        # 2. URL Format and Approved Domain Validation
        self._validate_url_field("source_url", scheme.source_url, issues, require_approved_domain=True)

        if scheme.official_information_url:
            self._validate_url_field(
                "official_information_url",
                scheme.official_information_url,
                issues,
                require_approved_domain=False,
            )

        if scheme.official_application_url:
            self._validate_url_field(
                "official_application_url",
                scheme.official_application_url,
                issues,
                require_approved_domain=False,
            )

        # 3. Numeric Bounds & Sanity
        if scheme.max_loan_amount is not None:
            if scheme.max_loan_amount < 0:
                issues.append(
                    ValidationIssue(
                        field="max_loan_amount",
                        rule="non_negative",
                        severity=ValidationIssueSeverity.CRITICAL,
                        message=f"Maximum loan amount cannot be negative ({scheme.max_loan_amount}).",
                    )
                )
            elif scheme.max_loan_amount > 1_000_000_000:  # > 100 Crore INR
                issues.append(
                    ValidationIssue(
                        field="max_loan_amount",
                        rule="reasonable_upper_bound",
                        severity=ValidationIssueSeverity.WARNING,
                        message=f"Unusually large loan amount ({scheme.max_loan_amount:,.2f} INR) requires manual review.",
                    )
                )

        # 4. Semantic Contradiction Checks
        if scheme.max_loan_amount and scheme.max_loan_amount > 0:
            if scheme.scheme_type in NON_LOAN_SCHEME_TYPES:
                has_contradictions = True
                issues.append(
                    ValidationIssue(
                        field="max_loan_amount",
                        rule="type_loan_contradiction",
                        severity=ValidationIssueSeverity.CRITICAL,
                        message=(
                            f"Contradiction: Scheme classified as '{scheme.scheme_type.value}' "
                            f"but specifies positive max_loan_amount ({scheme.max_loan_amount:,.2f} INR)."
                        ),
                    )
                )

        if scheme.scheme_type in (SchemeTypeEnum.REPAYABLE_LOAN, SchemeTypeEnum.CREDIT_LINKED):
            if scheme.max_loan_amount is None:
                issues.append(
                    ValidationIssue(
                        field="max_loan_amount",
                        rule="missing_loan_limit",
                        severity=ValidationIssueSeverity.INFO,
                        message=f"Scheme classified as '{scheme.scheme_type.value}' but no maximum loan limit was documented.",
                    )
                )

        # 5. Classification & Future-Program Policy Check (Specification Section 4 & 9.2)
        if scheme.scheme_type == SchemeTypeEnum.UNKNOWN and scheme.mechanism_type == ProgramMechanismTypeEnum.UNKNOWN:
            issues.append(
                ValidationIssue(
                    field="scheme_type",
                    rule="unclassified",
                    severity=ValidationIssueSeverity.WARNING,
                    message="Scheme type could not be determined with confidence ('unknown'). Requires human review.",
                )
            )

        # Future-Program Safeguard: PROPOSED schemes can NEVER be presented as active entitlements
        if scheme.lifecycle_status == LifecycleStatusEnum.PROPOSED:
            if scheme.official_application_url:
                has_contradictions = True
                issues.append(
                    ValidationIssue(
                        field="lifecycle_status",
                        rule="proposed_cannot_have_application_portal",
                        severity=ValidationIssueSeverity.CRITICAL,
                        message="Contradiction: Proposed/draft scheme cannot offer a live application portal.",
                    )
                )

        # Future-Program Safeguard: UPCOMING_CONFIRMED requires future date/opening evidence
        if scheme.lifecycle_status == LifecycleStatusEnum.UPCOMING_CONFIRMED:
            evidence_text = " ".join(scheme.evidence_excerpts) + " " + (scheme.source_excerpt or "")
            date_keywords = ["launch", "starting", "effective", "commencing", "from", "202", "opening"]
            has_date_hint = any(k in evidence_text.lower() for k in date_keywords)
            if not has_date_hint:
                issues.append(
                    ValidationIssue(
                        field="lifecycle_status",
                        rule="upcoming_missing_date_evidence",
                        severity=ValidationIssueSeverity.WARNING,
                        message="UPCOMING_CONFIRMED scheme requires explicit future launch date or schedule evidence.",
                    )
                )

        # Status Unknown must never default to ACTIVE
        if scheme.lifecycle_status == LifecycleStatusEnum.STATUS_UNKNOWN:
            issues.append(
                ValidationIssue(
                    field="lifecycle_status",
                    rule="unknown_lifecycle_status",
                    severity=ValidationIssueSeverity.INFO,
                    message="Lifecycle status is unknown; must remain pending review and cannot be published active automatically.",
                )
            )

        # Mechanism type alignment
        if scheme.mechanism_type in (
            ProgramMechanismTypeEnum.GRANT,
            ProgramMechanismTypeEnum.CASH_BENEFIT,
            ProgramMechanismTypeEnum.SUBSIDY,
            ProgramMechanismTypeEnum.SCHOLARSHIP,
            ProgramMechanismTypeEnum.IN_KIND_BENEFIT,
        ) and scheme.max_loan_amount and scheme.max_loan_amount > 0:
            has_contradictions = True
            issues.append(
                ValidationIssue(
                    field="mechanism_type",
                    rule="mechanism_loan_contradiction",
                    severity=ValidationIssueSeverity.CRITICAL,
                    message=f"Contradiction: Non-loan mechanism '{scheme.mechanism_type.value}' cannot specify a positive loan amount.",
                )
            )

        # 6. Evidentiary Proof & Grounding Check
        has_grounded_evidence = True
        if not scheme.evidence_excerpts and not scheme.source_excerpt:
            has_grounded_evidence = False
            issues.append(
                ValidationIssue(
                    field="evidence_excerpts",
                    rule="missing_source_evidence",
                    severity=ValidationIssueSeverity.WARNING,
                    message="No verbatim source evidence excerpts provided to ground extracted scheme details.",
                )
            )
        else:
            # Check if title tokens appear in evidence or source excerpt
            combined_evidence = " ".join(scheme.evidence_excerpts) + " " + (scheme.source_excerpt or "")
            title_tokens = [w.lower() for w in re.findall(r"\w+", scheme.title) if len(w) > 3]
            matched_tokens = [t for t in title_tokens if t in combined_evidence.lower()]
            if title_tokens and len(matched_tokens) / len(title_tokens) < 0.3:
                issues.append(
                    ValidationIssue(
                        field="title",
                        rule="weak_evidence_overlap",
                        severity=ValidationIssueSeverity.WARNING,
                        message="Low token overlap between scheme title and supporting evidence excerpts.",
                    )
                )

        # 7. Missing Useful Operational Metadata (Non-fatal)
        if not scheme.department:
            issues.append(
                ValidationIssue(
                    field="department",
                    rule="missing_optional_department",
                    severity=ValidationIssueSeverity.INFO,
                    message="Administering department/ministry not identified.",
                )
            )

        if not scheme.benefits:
            issues.append(
                ValidationIssue(
                    field="benefits",
                    rule="missing_benefits_list",
                    severity=ValidationIssueSeverity.WARNING,
                    message="No specific benefit points extracted.",
                )
            )

        # 8. Compute Overall Status
        has_critical = any(i.severity == ValidationIssueSeverity.CRITICAL for i in issues)
        has_warning = any(i.severity == ValidationIssueSeverity.WARNING for i in issues)

        if has_critical:
            status = ValidationStatusEnum.INVALID
        elif has_contradictions or (scheme.scheme_type == SchemeTypeEnum.UNKNOWN and not has_grounded_evidence):
            status = ValidationStatusEnum.REQUIRES_REVIEW
        elif has_warning:
            status = ValidationStatusEnum.WARNING
        else:
            status = ValidationStatusEnum.VALID

        return SchemeValidationReport(
            scheme_title=scheme.title,
            validation_status=status,
            issues=issues,
            has_grounded_evidence=has_grounded_evidence,
            contradictions_found=has_contradictions,
        )

    def _validate_url_field(
        self,
        field_name: str,
        url_value: str | None,
        issues: list[ValidationIssue],
        require_approved_domain: bool = False,
    ) -> None:
        """Validate URL syntax, scheme, and domain approval."""
        if not url_value:
            return

        try:
            parsed = urllib.parse.urlsplit(url_value)
        except Exception as e:
            issues.append(
                ValidationIssue(
                    field=field_name,
                    rule="malformed_url",
                    severity=ValidationIssueSeverity.CRITICAL,
                    message=f"Malformed URL string: {e}",
                )
            )
            return

        if parsed.scheme.lower() not in ("http", "https"):
            issues.append(
                ValidationIssue(
                    field=field_name,
                    rule="invalid_scheme",
                    severity=ValidationIssueSeverity.CRITICAL,
                    message=f"URL scheme '{parsed.scheme}' is invalid. Only 'http' and 'https' are allowed.",
                )
            )
            return

        hostname = (parsed.hostname or "").lower()
        if not hostname:
            issues.append(
                ValidationIssue(
                    field=field_name,
                    rule="missing_hostname",
                    severity=ValidationIssueSeverity.CRITICAL,
                    message="URL does not contain a valid hostname.",
                )
            )
            return

        if require_approved_domain and not self.registry.is_domain_approved(hostname):
            issues.append(
                ValidationIssue(
                    field=field_name,
                    rule="unapproved_domain",
                    severity=ValidationIssueSeverity.WARNING,
                    message=f"Host '{hostname}' is not in approved government domain registry.",
                )
            )


# Global singleton instance
default_validator = DeterministicSchemeValidator()
