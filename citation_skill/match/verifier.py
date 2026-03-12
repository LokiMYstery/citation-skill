"""Verification boundary definitions."""

from __future__ import annotations

from citation_skill.match.scoring import ScoreBreakdown
from citation_skill.models.citation_record import VerificationResult, VerificationStatus
from citation_skill.models.provider_models import ProviderCandidate


def verify_candidate(candidate: ProviderCandidate, score: ScoreBreakdown) -> VerificationResult:
    """Map a score breakdown to a conservative verification state."""
    total = score.total
    if candidate.doi and total >= 0.85:
        status = VerificationStatus.VERIFIED
    elif total >= 0.70:
        status = VerificationStatus.LIKELY_REAL
    elif total >= 0.45:
        status = VerificationStatus.UNCERTAIN
    elif total <= 0.10 and not any([candidate.doi, candidate.pmid, candidate.arxiv_id]):
        status = VerificationStatus.LIKELY_FAKE_OR_INVALID
    else:
        status = VerificationStatus.UNVERIFIED
    return VerificationResult(
        status=status,
        confidence=round(total, 4),
        reason_summary="phase-1 heuristic placeholder",
        source_agreement_count=0,
        matched_sources=[candidate.provider],
    )
