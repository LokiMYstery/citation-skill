"""Explainable score placeholders."""

from __future__ import annotations

from pydantic import BaseModel

from citation_skill.models.provider_models import ProviderCandidate
from citation_skill.models.query_models import CitationQuery
from citation_skill.utils.similarity import similarity_ratio


def score_candidate(
    query: CitationQuery,
    candidate: ProviderCandidate,
    peer_candidates: list[ProviderCandidate],
) -> "ScoreBreakdown":
    title_similarity = similarity_ratio(query.title, candidate.title)
    author_overlap = _author_overlap(query.authors, candidate.authors)
    year_consistency = _year_consistency(query.year, candidate.year)
    identifier_match = _identifier_match(query, candidate)
    source_agreement_bonus = _source_agreement(candidate, peer_candidates)
    return ScoreBreakdown(
        title_similarity=title_similarity,
        author_overlap=author_overlap,
        year_consistency=year_consistency,
        identifier_match=identifier_match,
        source_agreement_bonus=source_agreement_bonus,
    )


class ScoreBreakdown(BaseModel):
    title_similarity: float = 0.0
    author_overlap: float = 0.0
    year_consistency: float = 0.0
    venue_similarity: float = 0.0
    identifier_match: float = 0.0
    source_agreement_bonus: float = 0.0

    @property
    def total(self) -> float:
        return (
            0.40 * self.title_similarity
            + 0.20 * self.author_overlap
            + 0.10 * self.year_consistency
            + 0.10 * self.venue_similarity
            + 0.15 * self.identifier_match
            + 0.05 * self.source_agreement_bonus
        )


def _author_overlap(query_authors: list[str], candidate_authors: list[str]) -> float:
    if not query_authors or not candidate_authors:
        return 0.0
    query_last_names = {_last_name(value) for value in query_authors if _last_name(value)}
    candidate_last_names = {_last_name(value) for value in candidate_authors if _last_name(value)}
    if not query_last_names or not candidate_last_names:
        return 0.0
    overlap = len(query_last_names & candidate_last_names)
    return overlap / max(len(query_last_names), 1)


def _year_consistency(query_year: int | None, candidate_year: int | None) -> float:
    if not query_year or not candidate_year:
        return 0.0
    if query_year == candidate_year:
        return 1.0
    if abs(query_year - candidate_year) == 1:
        return 0.5
    return 0.0


def _identifier_match(query: CitationQuery, candidate: ProviderCandidate) -> float:
    if query.doi and candidate.doi and query.doi.lower() == candidate.doi.lower():
        return 1.0
    if query.pmid and candidate.pmid and query.pmid == candidate.pmid:
        return 1.0
    if query.arxiv_id and candidate.arxiv_id and query.arxiv_id.lower() == candidate.arxiv_id.lower():
        return 1.0
    return 0.0


def _source_agreement(candidate: ProviderCandidate, peer_candidates: list[ProviderCandidate]) -> float:
    if not peer_candidates:
        return 0.0
    agreements = 0
    for peer in peer_candidates:
        if peer.provider == candidate.provider:
            continue
        if candidate.doi and peer.doi and candidate.doi.lower() == peer.doi.lower():
            agreements += 1
            continue
        if similarity_ratio(candidate.title, peer.title) >= 0.92:
            agreements += 1
    return min(agreements * 0.5, 1.0)


def _last_name(value: str) -> str:
    parts = value.strip().replace(".", "").split()
    return parts[-1].lower() if parts else ""
