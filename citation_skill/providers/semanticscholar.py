"""Semantic Scholar provider stub."""

from __future__ import annotations

from citation_skill.models.provider_models import ProviderSearchResult
from citation_skill.models.query_models import CitationQuery
from citation_skill.providers.base import BaseCitationProvider


class SemanticScholarProvider(BaseCitationProvider):
    name = "semantic_scholar"

    def _search(self, query: CitationQuery) -> ProviderSearchResult:
        self.require_query_value(query)
        fields = "paperId,title,year,venue,url,authors,externalIds,publicationVenue"
        if query.doi:
            payload = self.get_json(f"/paper/DOI:{query.doi}", params={"fields": fields})
            items = [payload] if payload else []
        elif query.arxiv_id:
            payload = self.get_json(f"/paper/ARXIV:{query.arxiv_id}", params={"fields": fields})
            items = [payload] if payload else []
        else:
            params: dict[str, str | int] = {
                "query": query.title or query.raw_reference or "",
                "limit": query.max_candidates,
                "fields": fields,
            }
            payload = self.get_json("/paper/search", params=params)
            items = payload.get("data", [])
        candidates = [self.candidate_from_payload(self.name, item, **self.parse_work(item)) for item in items]
        return ProviderSearchResult(
            provider=self.name,
            candidates=candidates,
            metadata={"result_count": len(candidates)},
        )

    def auth_headers(self) -> dict[str, str]:
        if self.settings.api_key:
            return {"x-api-key": self.settings.api_key}
        return {}

    def parse_work(self, payload: dict) -> dict:
        authors = [item.get("name") for item in payload.get("authors", []) if item.get("name")]
        author_details = [_semantic_author_detail(item.get("name")) for item in payload.get("authors", []) if item.get("name")]
        external_ids = payload.get("externalIds") or {}
        return {
            "provider_id": payload.get("paperId"),
            "title": payload.get("title"),
            "authors": authors,
            "author_details": author_details,
            "year": payload.get("year"),
            "type": _infer_semantic_type(payload),
            "venue": payload.get("venue"),
            "publisher": payload.get("publicationVenue", {}).get("name") if payload.get("publicationVenue") else None,
            "doi": external_ids.get("DOI"),
            "arxiv_id": external_ids.get("ArXiv"),
            "url": payload.get("url"),
        }


def _infer_semantic_type(payload: dict) -> str | None:
    venue = (payload.get("venue") or "").lower()
    if "conference" in venue or "proceedings" in venue:
        return "conference-paper"
    if venue:
        return "journal-article"
    return None


def _semantic_author_detail(full_name: str) -> dict[str, str | None]:
    parts = full_name.split()
    if len(parts) >= 2:
        return {"given": " ".join(parts[:-1]), "family": parts[-1], "full": full_name, "orcid": None}
    return {"given": None, "family": None, "full": full_name, "orcid": None}
