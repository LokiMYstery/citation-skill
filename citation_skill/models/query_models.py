"""Query models."""

from __future__ import annotations

from pydantic import BaseModel, Field

from citation_skill.constants import DEFAULT_MAX_CANDIDATES


class CitationQuery(BaseModel):
    raw_reference: str | None = None
    title: str | None = None
    authors: list[str] = Field(default_factory=list)
    year: int | None = None
    doi: str | None = None
    pmid: str | None = None
    arxiv_id: str | None = None
    max_candidates: int = DEFAULT_MAX_CANDIDATES

