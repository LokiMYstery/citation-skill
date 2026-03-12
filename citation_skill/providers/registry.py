"""Provider registry and routing helpers."""

from __future__ import annotations

from dataclasses import dataclass, field

from citation_skill.models.query_models import CitationQuery
from citation_skill.providers.base import BaseCitationProvider
from citation_skill.providers.crossref import CrossrefProvider
from citation_skill.providers.openalex import OpenAlexProvider
from citation_skill.providers.pubmed import PubMedProvider
from citation_skill.providers.semanticscholar import SemanticScholarProvider
from citation_skill.settings import Settings


@dataclass
class ProviderRegistry:
    providers: list[BaseCitationProvider] = field(default_factory=list)

    def enabled_names(self) -> list[str]:
        return [provider.name for provider in self.providers if provider.is_enabled()]

    def get(self, name: str) -> BaseCitationProvider | None:
        for provider in self.providers:
            if provider.name == name:
                return provider
        return None

    def route(self, query: CitationQuery) -> list[BaseCitationProvider]:
        preferred_order = self._preferred_order(query)
        lookup = {provider.name: provider for provider in self.providers if provider.is_enabled()}
        return [lookup[name] for name in preferred_order if name in lookup]

    @staticmethod
    def _preferred_order(query: CitationQuery) -> list[str]:
        if query.doi:
            return ["crossref", "openalex", "semantic_scholar", "pubmed"]
        if query.pmid:
            return ["pubmed", "openalex", "crossref", "semantic_scholar"]
        if query.arxiv_id:
            return ["semantic_scholar", "openalex", "crossref", "pubmed"]
        return ["openalex", "semantic_scholar", "crossref", "pubmed"]


def build_default_registry(settings: Settings) -> ProviderRegistry:
    return ProviderRegistry(
        providers=[
            OpenAlexProvider(settings.providers.openalex, settings.network),
            CrossrefProvider(settings.providers.crossref, settings.network),
            SemanticScholarProvider(settings.providers.semantic_scholar, settings.network),
            PubMedProvider(settings.providers.pubmed, settings.network),
        ]
    )
