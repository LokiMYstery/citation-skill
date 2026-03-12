from citation_skill.merge import adjust_verification, merge_candidates
from citation_skill.models.citation_record import VerificationResult, VerificationStatus
from citation_skill.models.provider_models import ProviderCandidate


def _candidate(provider: str, **kwargs) -> ProviderCandidate:
    defaults = {
        "provider": provider,
        "provider_id": f"{provider}-1",
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer"],
        "author_details": [
            {"given": "Ashish", "family": "Vaswani", "full": "Ashish Vaswani", "orcid": None},
            {"given": "Noam", "family": "Shazeer", "full": "Noam Shazeer", "orcid": None},
        ],
        "year": 2017,
        "venue": "NeurIPS",
        "doi": "10.5555/example",
        "raw_payload": {"provider": provider},
    }
    defaults.update(kwargs)
    return ProviderCandidate(**defaults)


def test_conflicts_reduce_confidence_and_downgrade_status() -> None:
    best = _candidate("crossref", year=2017, venue="NeurIPS", publisher="A")
    other = _candidate("openalex", year=2018, venue="Proceedings of Something Else", publisher="B")

    result = merge_candidates(best, [best, other])
    verification, reasons = adjust_verification(
        VerificationResult(status=VerificationStatus.LIKELY_REAL, confidence=0.74),
        quality=result.quality,
        supporting_sources=result.supporting_sources,
    )

    assert verification.confidence < 0.74
    assert verification.status == VerificationStatus.UNCERTAIN
    assert reasons


def test_single_source_likely_real_is_downgraded_to_uncertain() -> None:
    result = merge_candidates(_candidate("crossref"), [_candidate("crossref")])
    verification, reasons = adjust_verification(
        VerificationResult(status=VerificationStatus.LIKELY_REAL, confidence=0.72),
        quality=result.quality,
        supporting_sources=result.supporting_sources,
    )

    assert verification.status == VerificationStatus.UNCERTAIN
    assert any("one supporting source" in reason for reason in reasons)


def test_enriched_fields_enter_canonical_record() -> None:
    best = _candidate(
        "crossref",
        publisher="Curran Associates",
        volume="30",
        issue="1",
        pages="1-11",
        article_number="A1",
        url="https://doi.org/10.5555/example",
    )
    result = merge_candidates(best, [best])

    assert result.canonical.publisher == "Curran Associates"
    assert result.canonical.volume == "30"
    assert result.canonical.issue == "1"
    assert result.canonical.pages == "1-11"
    assert result.canonical.article_number == "A1"
