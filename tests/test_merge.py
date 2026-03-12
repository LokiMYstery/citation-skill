from citation_skill.merge import adjust_verification, merge_candidates
from citation_skill.models.citation_record import VerificationResult, VerificationStatus
from citation_skill.models.provider_models import ProviderCandidate


def _candidate(provider: str, **kwargs) -> ProviderCandidate:
    defaults = {
        "provider": provider,
        "provider_id": f"{provider}-1",
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer"],
        "year": 2017,
        "raw_payload": {"provider": provider},
    }
    defaults.update(kwargs)
    return ProviderCandidate(**defaults)


def test_multi_source_merge_combines_fields() -> None:
    best = _candidate(
        "crossref",
        doi="10.5555/example",
        venue=None,
        publisher="Curran Associates, Inc.",
        volume="30",
        pages="1-11",
        type="proceedings-article",
    )
    openalex = _candidate(
        "openalex",
        doi="10.5555/example",
        venue="Advances in Neural Information Processing Systems",
        url="https://openalex.org/W1",
    )

    result = merge_candidates(best, [best, openalex])

    assert result.canonical.doi == "10.5555/example"
    assert result.canonical.venue == "Advances in Neural Information Processing Systems"
    assert result.canonical.publisher == "Curran Associates, Inc."
    assert result.canonical.url == "https://openalex.org/W1"


def test_doi_priority_prefers_crossref_and_records_conflict() -> None:
    best = _candidate("crossref", doi="10.1000/correct")
    openalex = _candidate("openalex", doi="10.1000/wrong")

    result = merge_candidates(best, [best, openalex])

    assert result.canonical.doi == "10.1000/correct"
    assert "doi" in result.quality.conflicting_fields


def test_year_and_venue_conflicts_are_recorded() -> None:
    best = _candidate("crossref", year=2017, venue="NeurIPS")
    pubmed = _candidate("pubmed", year=2018, venue="NIPS")

    result = merge_candidates(best, [best, pubmed])

    assert result.canonical.year == 2017
    assert "year" in result.quality.conflicting_fields
    assert "venue" in result.quality.conflicting_fields


def test_author_order_difference_is_recorded() -> None:
    best = _candidate("crossref", authors=["Ashish Vaswani", "Noam Shazeer"])
    openalex = _candidate("openalex", authors=["Noam Shazeer", "Ashish Vaswani"])

    result = merge_candidates(best, [best, openalex])

    assert [author.full for author in result.canonical.authors] == ["Ashish Vaswani", "Noam Shazeer"]
    assert "authors" in result.quality.conflicting_fields


def test_missing_fields_remain_empty() -> None:
    best = _candidate("crossref", venue=None, doi=None, publisher=None, volume=None, issue=None, pages=None)

    result = merge_candidates(best, [best])

    assert result.canonical.venue is None
    assert result.canonical.doi is None
    assert "venue" in result.quality.missing_fields
    assert "doi" in result.quality.missing_fields


def test_inferred_and_conflicting_fields_are_recorded() -> None:
    best = _candidate("openalex", type=None, venue="Journal of Testing")
    semantic = _candidate("semantic_scholar", type=None, venue="Journal of Testing")

    result = merge_candidates(best, [best, semantic])
    verification, reasons = adjust_verification(
        VerificationResult(status=VerificationStatus.LIKELY_REAL, confidence=0.8),
        quality=result.quality,
        supporting_sources=result.supporting_sources,
    )

    assert "normalized_title" in result.quality.inferred_fields
    assert "venue_normalized" in result.quality.inferred_fields
    assert "type" in result.quality.inferred_fields
    assert verification.confidence == 0.8
    assert reasons == []
