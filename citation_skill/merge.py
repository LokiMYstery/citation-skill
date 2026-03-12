"""Canonical merge and conflict handling."""

from __future__ import annotations

from dataclasses import dataclass

from citation_skill.models.citation_record import (
    Author,
    CanonicalCitation,
    CitationType,
    ProviderPayloads,
    QualityReport,
    SourceIdentifiers,
    VerificationResult,
    VerificationStatus,
)
from citation_skill.models.provider_models import ProviderCandidate
from citation_skill.utils.similarity import similarity_ratio
from citation_skill.utils.text import normalize_whitespace

FIELD_PRIORITY: dict[str, list[str]] = {
    "doi": ["crossref", "openalex", "pubmed", "semantic_scholar"],
    "pmid": ["pubmed", "openalex", "crossref", "semantic_scholar"],
    "arxiv_id": ["semantic_scholar", "openalex", "crossref", "pubmed"],
    "title": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "authors": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "year": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "type": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "venue": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "publisher": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "volume": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "issue": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "pages": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "article_number": ["crossref", "pubmed", "openalex", "semantic_scholar"],
    "url": ["openalex", "crossref", "pubmed", "semantic_scholar"],
}


@dataclass
class MergeResult:
    canonical: CanonicalCitation
    quality: QualityReport
    source_records: ProviderPayloads
    source_ids: SourceIdentifiers
    supporting_sources: list[str]
    reason_summary: str


def merge_candidates(best_candidate: ProviderCandidate, candidates: list[ProviderCandidate]) -> MergeResult:
    supporting_candidates = _supporting_candidates(best_candidate, candidates)
    quality = QualityReport()

    canonical = CanonicalCitation(
        title=_pick_field("title", supporting_candidates, quality),
        year=_pick_field("year", supporting_candidates, quality),
        venue=_pick_field("venue", supporting_candidates, quality),
        publisher=_pick_field("publisher", supporting_candidates, quality),
        volume=_pick_field("volume", supporting_candidates, quality),
        issue=_pick_field("issue", supporting_candidates, quality),
        pages=_pick_field("pages", supporting_candidates, quality),
        article_number=_pick_field("article_number", supporting_candidates, quality),
        doi=_pick_field("doi", supporting_candidates, quality),
        pmid=_pick_field("pmid", supporting_candidates, quality),
        arxiv_id=_pick_field("arxiv_id", supporting_candidates, quality),
        url=_pick_field("url", supporting_candidates, quality),
    )

    canonical.authors = _pick_authors(supporting_candidates, quality)
    canonical.type = _pick_type(supporting_candidates, canonical.venue, quality)

    if canonical.title:
        canonical.normalized_title = normalize_whitespace(canonical.title)
        quality.inferred_fields.append("normalized_title")
    if canonical.venue:
        canonical.venue_normalized = normalize_whitespace(canonical.venue)
        quality.inferred_fields.append("venue_normalized")

    source_records = ProviderPayloads()
    source_ids = SourceIdentifiers()
    for candidate in supporting_candidates:
        if candidate.provider == "openalex":
            source_records.openalex = candidate.raw_payload
            source_ids.openalex_id = candidate.provider_id or source_ids.openalex_id
        elif candidate.provider == "crossref":
            source_records.crossref = candidate.raw_payload
            source_ids.crossref_doi = candidate.doi or source_ids.crossref_doi
        elif candidate.provider == "pubmed":
            source_records.pubmed = candidate.raw_payload
            source_ids.pubmed_pmid = candidate.pmid or source_ids.pubmed_pmid
        elif candidate.provider == "semantic_scholar":
            source_records.semantic_scholar = candidate.raw_payload
            source_ids.semantic_scholar_paper_id = candidate.provider_id or source_ids.semantic_scholar_paper_id

    quality.missing_fields = _missing_fields(canonical)
    sources = [candidate.provider for candidate in supporting_candidates]
    reason_summary = _build_reason_summary(best_candidate.provider, sources, quality)

    return MergeResult(
        canonical=canonical,
        quality=quality,
        source_records=source_records,
        source_ids=source_ids,
        supporting_sources=sources,
        reason_summary=reason_summary,
    )


def adjust_verification(
    verification: VerificationResult,
    *,
    quality: QualityReport,
    supporting_sources: list[str],
) -> tuple[VerificationResult, list[str]]:
    reasons: list[str] = []
    confidence_penalty = min(0.05 * len(quality.conflicting_fields), 0.25)
    if confidence_penalty:
        reasons.append(f"confidence reduced by {confidence_penalty:.2f} due to conflicts")
    verification.confidence = max(0.0, round(verification.confidence - confidence_penalty, 4))
    verification.source_agreement_count = max(len(set(supporting_sources)) - 1, 0)
    verification.matched_sources = sorted(set(supporting_sources))
    if len(quality.conflicting_fields) >= 3 and verification.status in {
        VerificationStatus.VERIFIED,
        VerificationStatus.LIKELY_REAL,
    }:
        verification.status = VerificationStatus.UNCERTAIN
        reasons.append("status downgraded to uncertain due to multiple conflicting fields")
    elif len(quality.conflicting_fields) >= 2 and verification.status == VerificationStatus.LIKELY_REAL:
        verification.status = VerificationStatus.UNCERTAIN
        reasons.append("status downgraded to uncertain due to source conflicts")
    elif len(set(supporting_sources)) == 1 and verification.status == VerificationStatus.LIKELY_REAL:
        verification.status = VerificationStatus.UNCERTAIN
        reasons.append("status downgraded to uncertain because only one supporting source aligned")
    elif verification.confidence < 0.40 and verification.status in {
        VerificationStatus.LIKELY_REAL,
        VerificationStatus.UNCERTAIN,
    }:
        verification.status = VerificationStatus.UNVERIFIED
        reasons.append("status downgraded to unverified because confidence fell below 0.40")
    return verification, reasons


def _supporting_candidates(
    best_candidate: ProviderCandidate,
    candidates: list[ProviderCandidate],
) -> list[ProviderCandidate]:
    selected: list[ProviderCandidate] = []
    seen_providers: set[str] = set()
    for candidate in sorted(
        candidates,
        key=lambda item: item.score_breakdown.get("title_similarity", 0.0),
        reverse=True,
    ):
        if candidate.provider in seen_providers:
            continue
        if _aligned(best_candidate, candidate):
            selected.append(candidate)
            seen_providers.add(candidate.provider)
    if best_candidate.provider not in seen_providers:
        selected.insert(0, best_candidate)
    return selected


def _aligned(best: ProviderCandidate, candidate: ProviderCandidate) -> bool:
    if best.provider == candidate.provider and best.provider_id == candidate.provider_id:
        return True
    if best.doi and candidate.doi and best.doi.lower() == candidate.doi.lower():
        return True
    if best.pmid and candidate.pmid and best.pmid == candidate.pmid:
        return True
    if best.arxiv_id and candidate.arxiv_id and best.arxiv_id.lower() == candidate.arxiv_id.lower():
        return True
    title_similarity = similarity_ratio(best.title, candidate.title)
    author_overlap = _candidate_author_overlap(best, candidate)
    year_consistency = _candidate_year_consistency(best, candidate)
    venue_similarity = similarity_ratio(best.venue, candidate.venue)
    if title_similarity < 0.88:
        return False
    if title_similarity >= 0.96 and (author_overlap >= 0.5 or year_consistency == 1.0):
        return True
    if title_similarity >= 0.92 and author_overlap >= 0.5 and year_consistency >= 0.5:
        return True
    if title_similarity >= 0.90 and author_overlap >= 0.75 and year_consistency == 1.0 and venue_similarity >= 0.6:
        return True
    return False


def _pick_field(field_name: str, candidates: list[ProviderCandidate], quality: QualityReport):
    values = []
    for candidate in candidates:
        value = getattr(candidate, field_name, None)
        if value not in (None, "", []):
            values.append((candidate.provider, value))
    if not values:
        return None

    normalized_to_raw: dict[str, list[tuple[str, object]]] = {}
    for provider, value in values:
        normalized = _normalize_field_value(field_name, value)
        normalized_to_raw.setdefault(normalized, []).append((provider, value))

    if len(normalized_to_raw) > 1:
        quality.conflicting_fields[field_name] = [
            f"{provider}:{_render_conflict_value(value)}"
            for provider, value in values
        ]

    for provider_name in FIELD_PRIORITY.get(field_name, []):
        for provider, value in values:
            if provider == provider_name:
                return value
    return values[0][1]


def _pick_authors(candidates: list[ProviderCandidate], quality: QualityReport) -> list[Author]:
    author_values = [
        (candidate.provider, candidate.authors, candidate.author_details)
        for candidate in candidates
        if candidate.authors
    ]
    if not author_values:
        return []
    normalized_orders = {
        "|".join(_normalize_author(name) for name in authors): (provider, authors, author_details)
        for provider, authors, author_details in author_values
    }
    if len(normalized_orders) > 1:
        quality.conflicting_fields["authors"] = [
            f"{provider}:{'; '.join(authors)}"
            for provider, authors, _ in author_values
        ]
    chosen_provider_order = _pick_field_provider("authors", [provider for provider, _, _ in author_values])
    chosen_authors = None
    chosen_author_details: list[dict[str, str | None]] = []
    for provider, authors, author_details in author_values:
        if provider == chosen_provider_order:
            chosen_authors = authors
            chosen_author_details = author_details
            break
    if chosen_authors is None:
        _, chosen_authors, chosen_author_details = max(author_values, key=lambda item: len(item[1]))
    if chosen_author_details:
        return [Author(**details) for details in chosen_author_details]
    return [_author_from_full(author) for author in chosen_authors]


def _pick_type(candidates: list[ProviderCandidate], venue: str | None, quality: QualityReport) -> CitationType:
    direct_type = _pick_field("type", candidates, quality)
    if direct_type:
        mapped = _map_type(direct_type)
        if mapped != CitationType.UNKNOWN:
            return mapped
    if venue:
        lowered = venue.lower()
        if any(token in lowered for token in ["conference", "proceedings", "symposium", "workshop"]):
            quality.inferred_fields.append("type")
            return CitationType.CONFERENCE_PAPER
        quality.inferred_fields.append("type")
        return CitationType.JOURNAL_ARTICLE
    return CitationType.UNKNOWN


def _build_reason_summary(
    best_provider: str,
    supporting_sources: list[str],
    quality: QualityReport,
    extra_reasons: list[str] | None = None,
) -> str:
    parts = [f"selected {best_provider} candidate"]
    parts.append(f"merged sources: {', '.join(sorted(set(supporting_sources)))}")
    if quality.conflicting_fields:
        parts.append(f"conflicts: {', '.join(sorted(quality.conflicting_fields))}")
    if quality.inferred_fields:
        parts.append(f"inferred: {', '.join(sorted(set(quality.inferred_fields)))}")
    if extra_reasons:
        parts.extend(extra_reasons)
    return "; ".join(parts)


def _missing_fields(canonical: CanonicalCitation) -> list[str]:
    missing = []
    for field_name in ["title", "authors", "year", "venue", "doi"]:
        value = getattr(canonical, field_name)
        if value in (None, "", []):
            missing.append(field_name)
    return missing


def _pick_field_provider(field_name: str, providers: list[str]) -> str:
    for provider in FIELD_PRIORITY.get(field_name, []):
        if provider in providers:
            return provider
    return providers[0]


def _map_type(raw_type: str) -> CitationType:
    lowered = raw_type.lower()
    mapping = {
        "journal-article": CitationType.JOURNAL_ARTICLE,
        "journal article": CitationType.JOURNAL_ARTICLE,
        "proceedings-article": CitationType.CONFERENCE_PAPER,
        "conference-paper": CitationType.CONFERENCE_PAPER,
        "conference paper": CitationType.CONFERENCE_PAPER,
        "conference-abstract": CitationType.CONFERENCE_ABSTRACT,
        "posted-content": CitationType.PREPRINT,
        "preprint": CitationType.PREPRINT,
    }
    return mapping.get(lowered, CitationType.UNKNOWN)


def _normalize_field_value(field_name: str, value) -> str:
    if field_name == "authors":
        return "|".join(_normalize_author(name) for name in value)
    if isinstance(value, str):
        if field_name in {"doi", "pmid", "arxiv_id"}:
            return value.lower().strip()
        return normalize_whitespace(value).lower()
    return str(value)


def _normalize_author(value: str) -> str:
    return normalize_whitespace(value).replace(".", "").lower()


def _render_conflict_value(value: object) -> str:
    if isinstance(value, list):
        return "; ".join(str(item) for item in value)
    return str(value)


def _candidate_author_overlap(left: ProviderCandidate, right: ProviderCandidate) -> float:
    left_names = {_normalize_author(value) for value in left.authors if value}
    right_names = {_normalize_author(value) for value in right.authors if value}
    if not left_names or not right_names:
        return 0.0
    return len(left_names & right_names) / max(len(left_names), len(right_names))


def _candidate_year_consistency(left: ProviderCandidate, right: ProviderCandidate) -> float:
    if not left.year or not right.year:
        return 0.0
    if left.year == right.year:
        return 1.0
    if abs(left.year - right.year) == 1:
        return 0.5
    return 0.0


def _author_from_full(full_name: str) -> Author:
    parts = full_name.split()
    if len(parts) >= 2:
        return Author(given=" ".join(parts[:-1]), family=parts[-1], full=full_name)
    return Author(full=full_name)
