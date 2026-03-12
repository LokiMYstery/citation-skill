"""Crossref provider stub."""

from __future__ import annotations

from urllib.parse import quote

from citation_skill.models.provider_models import ProviderSearchResult
from citation_skill.models.query_models import CitationQuery
from citation_skill.providers.base import BaseCitationProvider


class CrossrefProvider(BaseCitationProvider):
    name = "crossref"

    def _search(self, query: CitationQuery) -> ProviderSearchResult:
        self.require_query_value(query)
        if query.doi:
            params = {"mailto": self.settings.mailto} if self.settings.mailto else None
            payload = self.get_json(f"/works/{quote(query.doi, safe='')}", params=params)
            message = payload.get("message") or {}
            candidates = [self.candidate_from_payload(self.name, message, **self.parse_work(message))] if message else []
        else:
            params: dict[str, str | int] = {"rows": query.max_candidates}
            if self.settings.mailto:
                params["mailto"] = self.settings.mailto
            if query.title:
                params["query.title"] = query.title
            elif query.raw_reference:
                params["query.bibliographic"] = query.raw_reference[:250]
            payload = self.get_json("/works", params=params)
            items = payload.get("message", {}).get("items", [])
            candidates = [self.candidate_from_payload(self.name, item, **self.parse_work(item)) for item in items]
        return ProviderSearchResult(
            provider=self.name,
            candidates=candidates,
            metadata={"result_count": len(candidates)},
        )

    def parse_work(self, payload: dict) -> dict:
        authors = []
        author_details = []
        for item in payload.get("author", []):
            given = item.get("given", "").strip()
            family = item.get("family", "").strip()
            full = " ".join(part for part in [given, family] if part)
            if full:
                authors.append(full)
                author_details.append(
                    {
                        "given": given or None,
                        "family": family or None,
                        "full": full,
                        "orcid": (item.get("ORCID") or "").removeprefix("https://orcid.org/") or None,
                    }
                )
        issued = payload.get("issued", {}).get("date-parts", [[]])
        year = issued[0][0] if issued and issued[0] else None
        return {
            "provider_id": payload.get("DOI"),
            "title": ((payload.get("title") or [None])[0]),
            "authors": authors,
            "author_details": author_details,
            "year": year,
            "type": payload.get("type"),
            "venue": ((payload.get("container-title") or [None])[0]),
            "publisher": payload.get("publisher"),
            "volume": payload.get("volume"),
            "issue": payload.get("issue"),
            "pages": payload.get("page"),
            "article_number": payload.get("article-number"),
            "doi": payload.get("DOI"),
            "url": payload.get("URL"),
        }
