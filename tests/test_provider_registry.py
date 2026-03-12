from citation_skill.models.query_models import CitationQuery
from citation_skill.providers.registry import build_default_registry
from citation_skill.settings import Settings


def test_registry_returns_enabled_names() -> None:
    registry = build_default_registry(Settings())

    assert registry.enabled_names() == [
        "openalex",
        "crossref",
        "semantic_scholar",
        "pubmed",
    ]


def test_registry_routes_by_identifier_priority() -> None:
    registry = build_default_registry(Settings())

    doi_route = [provider.name for provider in registry.route(CitationQuery(doi="10.1/abc"))]
    pmid_route = [provider.name for provider in registry.route(CitationQuery(pmid="123"))]
    title_route = [provider.name for provider in registry.route(CitationQuery(title="Paper title"))]

    assert doi_route[:2] == ["crossref", "openalex"]
    assert pmid_route[:2] == ["pubmed", "openalex"]
    assert title_route[0] == "openalex"


def test_disabled_provider_does_not_break_route() -> None:
    settings = Settings.model_validate(
        {"providers": {"crossref": {"enabled": False, "base_url": "https://api.crossref.org"}}}
    )
    registry = build_default_registry(settings)

    routed_names = [provider.name for provider in registry.route(CitationQuery(doi="10.1/abc"))]

    assert "crossref" not in routed_names
    assert routed_names[0] == "openalex"
