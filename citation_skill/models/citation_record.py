"""Canonical citation record models."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class VerificationStatus(str, Enum):
    VERIFIED = "verified"
    LIKELY_REAL = "likely_real"
    UNCERTAIN = "uncertain"
    UNVERIFIED = "unverified"
    LIKELY_FAKE_OR_INVALID = "likely_fake_or_invalid"


class CitationType(str, Enum):
    JOURNAL_ARTICLE = "journal-article"
    CONFERENCE_PAPER = "conference-paper"
    CONFERENCE_ABSTRACT = "conference-abstract"
    PREPRINT = "preprint"
    BOOK_CHAPTER = "book-chapter"
    THESIS = "thesis"
    UNKNOWN = "unknown"


class Author(BaseModel):
    given: str | None = None
    family: str | None = None
    full: str | None = None
    orcid: str | None = None


class ParsedReference(BaseModel):
    raw_title_guess: str | None = None
    raw_authors_guess: list[str] = Field(default_factory=list)
    raw_year_guess: int | None = None
    raw_venue_guess: str | None = None
    raw_doi_guess: str | None = None
    raw_pmid_guess: str | None = None
    raw_arxiv_id_guess: str | None = None


class VerificationResult(BaseModel):
    status: VerificationStatus = VerificationStatus.UNVERIFIED
    confidence: float = 0.0
    reason_summary: str | None = None
    source_agreement_count: int = 0
    matched_sources: list[str] = Field(default_factory=list)


class CanonicalCitation(BaseModel):
    title: str | None = None
    normalized_title: str | None = None
    authors: list[Author] = Field(default_factory=list)
    year: int | None = None
    month: int | None = None
    day: int | None = None
    type: CitationType = CitationType.UNKNOWN
    venue: str | None = None
    venue_normalized: str | None = None
    publisher: str | None = None
    volume: str | None = None
    issue: str | None = None
    pages: str | None = None
    article_number: str | None = None
    doi: str | None = None
    pmid: str | None = None
    arxiv_id: str | None = None
    url: str | None = None
    abstract: str | None = None
    language: str | None = None


class ProviderPayloads(BaseModel):
    openalex: dict[str, Any] | None = None
    crossref: dict[str, Any] | None = None
    semantic_scholar: dict[str, Any] | None = None
    pubmed: dict[str, Any] | None = None
    arxiv: dict[str, Any] | None = None


class SourceIdentifiers(BaseModel):
    openalex_id: str | None = None
    crossref_doi: str | None = None
    semantic_scholar_paper_id: str | None = None
    pubmed_pmid: str | None = None
    arxiv_id: str | None = None


class QualityReport(BaseModel):
    missing_fields: list[str] = Field(default_factory=list)
    conflicting_fields: dict[str, list[str]] = Field(default_factory=dict)
    inferred_fields: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class RenderedCitationSet(BaseModel):
    bibtex: str | None = None
    ris: str | None = None
    apa: str | None = None
    ieee: str | None = None
    gbt7714: str | None = None
    custom_formats: dict[str, str] = Field(default_factory=dict)


class DebugTrace(BaseModel):
    query_trace: list[dict[str, Any]] = Field(default_factory=list)
    match_candidates: list[dict[str, Any]] = Field(default_factory=list)
    selected_candidate_reason: str | None = None


class CitationRecord(BaseModel):
    record_id: str
    input_index: int
    raw_reference: str
    input_format: str
    parsed_reference: ParsedReference = Field(default_factory=ParsedReference)
    verification: VerificationResult = Field(default_factory=VerificationResult)
    canonical: CanonicalCitation = Field(default_factory=CanonicalCitation)
    source_records: ProviderPayloads = Field(default_factory=ProviderPayloads)
    source_ids: SourceIdentifiers = Field(default_factory=SourceIdentifiers)
    quality: QualityReport = Field(default_factory=QualityReport)
    rendered: RenderedCitationSet = Field(default_factory=RenderedCitationSet)
    debug: DebugTrace = Field(default_factory=DebugTrace)

