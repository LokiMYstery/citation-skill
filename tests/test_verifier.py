from citation_skill.match.scoring import ScoreBreakdown, score_candidate
from citation_skill.match.verifier import verify_candidate
from citation_skill.models.provider_models import ProviderCandidate
from citation_skill.models.query_models import CitationQuery


def test_score_candidate_uses_identifiers_and_title() -> None:
    query = CitationQuery(
        title="Attention Is All You Need",
        authors=["Ashish Vaswani"],
        year=2017,
        doi="10.5555/example",
    )
    candidate = ProviderCandidate(
        provider="openalex",
        title="Attention Is All You Need",
        authors=["Ashish Vaswani"],
        year=2017,
        doi="10.5555/example",
        raw_payload={},
    )

    score = score_candidate(query, candidate, [candidate])

    assert score.title_similarity > 0.99
    assert score.identifier_match == 1.0


def test_verifier_returns_verified_for_high_confidence_identifier_match() -> None:
    candidate = ProviderCandidate(provider="crossref", doi="10.5555/example", raw_payload={})
    score = ScoreBreakdown(
        title_similarity=1.0,
        author_overlap=1.0,
        year_consistency=1.0,
        identifier_match=1.0,
        source_agreement_bonus=1.0,
    )

    verification = verify_candidate(candidate, score)

    assert verification.status.value == "verified"
