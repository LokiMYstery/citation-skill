"""OpenAlex provider stub."""

from __future__ import annotations

from citation_skill.models.provider_models import ProviderSearchResult
from citation_skill.models.query_models import CitationQuery
from citation_skill.providers.base import BaseCitationProvider


class OpenAlexProvider(BaseCitationProvider):
    name = "openalex"

    def _search(self, query: CitationQuery) -> ProviderSearchResult:
        self.require_query_value(query)
        params: dict[str, str | int] = {"per-page": query.max_candidates}
        if query.doi:
            params["filter"] = f"doi:{query.doi.lower()}"
        elif query.title:
            params["search"] = query.title
        elif query.raw_reference:
            params["search"] = query.raw_reference[:250]
        if self.settings.api_key:
            params["api_key"] = self.settings.api_key
        payload = self.get_json("/works", params=params)
        results = payload.get("results", [])
        candidates = [self.candidate_from_payload(self.name, item, **self.parse_work(item)) for item in results]
        return ProviderSearchResult(
            provider=self.name,
            candidates=candidates,
            metadata={"result_count": len(candidates)},
        )

    def parse_work(self, payload: dict) -> dict:
        ids = payload.get("ids") or {}
        authorships = payload.get("authorships") or []
        biblio = payload.get("biblio") or {}
        source = (payload.get("primary_location") or {}).get("source", {})
        authors = [
            authorship.get("author", {}).get("display_name")
            for authorship in authorships
            if authorship.get("author", {}).get("display_name")
        ]
        author_details = [
            {
                "full": authorship.get("author", {}).get("display_name"),
                "orcid": (authorship.get("author", {}).get("orcid") or "").removeprefix("https://orcid.org/") or None,
                "given": None,
                "family": None,
            }
            for authorship in authorships
            if authorship.get("author", {}).get("display_name")
        ]
        return {
            "provider_id": payload.get("id"),
            "title": payload.get("display_name") or payload.get("title"),
            "authors": authors,
            "author_details": author_details,
            "year": payload.get("publication_year"),
            "type": payload.get("type_crossref"),
            "venue": source.get("display_name"),
            "publisher": source.get("host_organization_name"),
            "volume": biblio.get("volume"),
            "issue": biblio.get("issue"),
            "pages": _build_pages(biblio.get("first_page"), biblio.get("last_page")),
            "doi": (ids.get("doi") or "").removeprefix("https://doi.org/") or None,
            "url": payload.get("id"),
        }


def _build_pages(first_page: str | None, last_page: str | None) -> str | None:
    if first_page and last_page:
        return f"{first_page}-{last_page}"
    return first_page or last_page
