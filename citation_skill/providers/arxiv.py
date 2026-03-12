"""arXiv provider stub."""

from __future__ import annotations

from citation_skill.models.provider_models import ProviderSearchResult
from citation_skill.models.query_models import CitationQuery
from citation_skill.providers.base import BaseCitationProvider


class ArxivProvider(BaseCitationProvider):
    name = "arxiv"

    def _search(self, query: CitationQuery) -> ProviderSearchResult:
        self.require_query_value(query)
        return ProviderSearchResult(provider=self.name, candidates=[])

    def parse_work(self, payload: dict) -> dict:
        authors = [item.get("name") for item in payload.get("authors", []) if item.get("name")]
        published = payload.get("published", "")
        year = int(published[:4]) if isinstance(published, str) and len(published) >= 4 else None
        candidate = self.candidate_from_payload(
            self.name,
            payload,
            provider_id=payload.get("id"),
            title=payload.get("title"),
            authors=authors,
            year=year,
            venue="arXiv",
            arxiv_id=payload.get("id"),
            url=payload.get("link"),
        )
        return candidate.model_dump()

