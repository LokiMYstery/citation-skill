"""Provider base classes."""

from __future__ import annotations

from abc import ABC, abstractmethod
import time
from typing import Any

import httpx

from citation_skill.errors import ProviderError
from citation_skill.models.provider_models import ProviderCandidate, ProviderSearchResult
from citation_skill.models.query_models import CitationQuery
from citation_skill.settings import NetworkSettings, ProviderSettings


class BaseCitationProvider(ABC):
    """Sync-first provider base with a stable search contract."""

    name: str

    def __init__(self, settings: ProviderSettings, network: NetworkSettings) -> None:
        self.settings = settings
        self.network = network

    def is_enabled(self) -> bool:
        if self.settings.requires_api_key and not self.settings.api_key:
            return False
        return self.settings.enabled

    def search(self, query: CitationQuery) -> ProviderSearchResult:
        if not self.is_enabled():
            reason = (
                "missing_api_key"
                if self.settings.requires_api_key and not self.settings.api_key
                else "provider_disabled"
            )
            return ProviderSearchResult(
                provider=self.name,
                error=reason,
                metadata={"enabled": False, "reason": reason},
            )
        try:
            return self._search(query)
        except Exception as exc:  # noqa: BLE001
            return ProviderSearchResult(
                provider=self.name,
                error=str(exc),
                metadata={"enabled": True, "reason": "request_failed"},
            )

    @abstractmethod
    def _search(self, query: CitationQuery) -> ProviderSearchResult:
        """Run a provider-specific search."""

    @staticmethod
    def candidate_from_payload(
        provider: str,
        payload: dict[str, Any],
        *,
        provider_id: str | None = None,
        score_hint: float | None = None,
        title: str | None = None,
        authors: list[str] | None = None,
        author_details: list[dict[str, str | None]] | None = None,
        year: int | None = None,
        type: str | None = None,
        venue: str | None = None,
        publisher: str | None = None,
        volume: str | None = None,
        issue: str | None = None,
        pages: str | None = None,
        article_number: str | None = None,
        doi: str | None = None,
        pmid: str | None = None,
        arxiv_id: str | None = None,
        url: str | None = None,
    ) -> ProviderCandidate:
        return ProviderCandidate(
            provider=provider,
            provider_id=provider_id,
            score_hint=score_hint,
            title=title,
            authors=authors or [],
            author_details=author_details or [],
            year=year,
            type=type,
            venue=venue,
            publisher=publisher,
            volume=volume,
            issue=issue,
            pages=pages,
            article_number=article_number,
            doi=doi,
            pmid=pmid,
            arxiv_id=arxiv_id,
            url=url,
            raw_payload=payload,
        )

    def build_client(self) -> httpx.Client:
        headers = {}
        extra_headers = self.auth_headers()
        if extra_headers:
            headers.update(extra_headers)
        return httpx.Client(
            timeout=self.network.timeout_seconds,
            headers=headers,
            follow_redirects=True,
        )

    def auth_headers(self) -> dict[str, str]:
        headers: dict[str, str] = {}
        if self.settings.api_key:
            headers["Authorization"] = f"Bearer {self.settings.api_key}"
        return headers

    def get_json(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        last_error: Exception | None = None
        with self.build_client() as client:
            for attempt in range(1, self.network.max_retries + 1):
                try:
                    response = client.get(f"{self.settings.base_url}{path}", params=params, headers=headers)
                    if response.status_code in {429, 500, 502, 503, 504}:
                        raise httpx.HTTPStatusError(
                            f"retryable status {response.status_code}",
                            request=response.request,
                            response=response,
                        )
                    response.raise_for_status()
                    return response.json()
                except (httpx.TimeoutException, httpx.NetworkError, httpx.HTTPStatusError) as exc:
                    last_error = exc
                    if attempt >= self.network.max_retries:
                        break
                    time.sleep(self.network.retry_backoff_seconds * attempt)
        raise ProviderError(f"{self.name} request failed after retries: {last_error}")

    def require_query_value(self, query: CitationQuery) -> None:
        if not any([query.doi, query.pmid, query.arxiv_id, query.title, query.raw_reference]):
            raise ProviderError(f"{self.name}: no usable query seed")
