"""Provider-facing models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ProviderCandidate(BaseModel):
    provider: str
    provider_id: str | None = None
    score_hint: float | None = None
    title: str | None = None
    authors: list[str] = Field(default_factory=list)
    author_details: list[dict[str, str | None]] = Field(default_factory=list)
    year: int | None = None
    type: str | None = None
    venue: str | None = None
    publisher: str | None = None
    volume: str | None = None
    issue: str | None = None
    pages: str | None = None
    article_number: str | None = None
    doi: str | None = None
    pmid: str | None = None
    arxiv_id: str | None = None
    url: str | None = None
    score_breakdown: dict[str, float] = Field(default_factory=dict)
    raw_payload: dict[str, Any] = Field(default_factory=dict)


class ProviderSearchResult(BaseModel):
    provider: str
    candidates: list[ProviderCandidate] = Field(default_factory=list)
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
