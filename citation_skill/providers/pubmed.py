"""PubMed provider stub."""

from __future__ import annotations

from citation_skill.models.provider_models import ProviderSearchResult
from citation_skill.models.query_models import CitationQuery
from citation_skill.providers.base import BaseCitationProvider


class PubMedProvider(BaseCitationProvider):
    name = "pubmed"

    def _search(self, query: CitationQuery) -> ProviderSearchResult:
        self.require_query_value(query)
        ids = self._search_ids(query)
        if not ids:
            return ProviderSearchResult(provider=self.name, candidates=[], metadata={"result_count": 0})
        params: dict[str, str] = {"db": "pubmed", "id": ",".join(ids), "retmode": "json"}
        if self.settings.api_key:
            params["api_key"] = self.settings.api_key
        payload = self.get_json("/esummary.fcgi", params=params)
        result = payload.get("result", {})
        candidates = []
        for uid in result.get("uids", []):
            item = result.get(uid) or {}
            candidates.append(self.candidate_from_payload(self.name, item, **self.parse_work(item)))
        return ProviderSearchResult(
            provider=self.name,
            candidates=candidates,
            metadata={"result_count": len(candidates)},
        )

    def _search_ids(self, query: CitationQuery) -> list[str]:
        if query.pmid:
            return [query.pmid]
        if query.doi:
            term = f"{query.doi}[AID]"
        elif query.title:
            term = f"{query.title}[Title]"
        elif query.raw_reference:
            term = query.raw_reference[:200]
        else:
            return []
        params: dict[str, str | int] = {
            "db": "pubmed",
            "retmode": "json",
            "retmax": query.max_candidates,
            "term": term,
        }
        if self.settings.api_key:
            params["api_key"] = self.settings.api_key
        payload = self.get_json("/esearch.fcgi", params=params)
        return payload.get("esearchresult", {}).get("idlist", [])

    def parse_work(self, payload: dict) -> dict:
        authors = [item.get("name") for item in payload.get("authors", []) if item.get("name")]
        author_details = [_pubmed_author_detail(item.get("name")) for item in payload.get("authors", []) if item.get("name")]
        doi = None
        for article_id in payload.get("articleids", []):
            if article_id.get("idtype") == "doi":
                doi = article_id.get("value")
                break
        year = None
        pubdate = str(payload.get("pubdate", ""))
        if len(pubdate) >= 4 and pubdate[:4].isdigit():
            year = int(pubdate[:4])
        return {
            "provider_id": str(payload.get("uid", "")) or None,
            "title": payload.get("title"),
            "authors": authors,
            "author_details": author_details,
            "year": year,
            "type": _infer_pubmed_type(payload.get("pubtype", [])),
            "venue": payload.get("fulljournalname"),
            "volume": payload.get("volume"),
            "issue": payload.get("issue"),
            "pages": payload.get("pages"),
            "article_number": payload.get("elocationid"),
            "doi": doi,
            "pmid": str(payload.get("uid", "")) or None,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{payload.get('uid')}/" if payload.get("uid") else None,
        }


def _infer_pubmed_type(pub_types: list[str]) -> str | None:
    lowered = {value.lower() for value in pub_types}
    if "journal article" in lowered:
        return "journal-article"
    return None


def _pubmed_author_detail(full_name: str) -> dict[str, str | None]:
    parts = full_name.split()
    if len(parts) >= 2:
        return {"given": " ".join(parts[:-1]), "family": parts[-1], "full": full_name, "orcid": None}
    return {"given": None, "family": None, "full": full_name, "orcid": None}
