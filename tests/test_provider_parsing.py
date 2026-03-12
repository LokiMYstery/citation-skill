from citation_skill.models.provider_models import ProviderCandidate
from citation_skill.providers.crossref import CrossrefProvider
from citation_skill.providers.openalex import OpenAlexProvider
from citation_skill.providers.pubmed import PubMedProvider
from citation_skill.providers.semanticscholar import SemanticScholarProvider
from citation_skill.settings import NetworkSettings, ProviderSettings


def _provider_settings(base_url: str) -> ProviderSettings:
    return ProviderSettings(base_url=base_url)


def test_openalex_payload_maps_to_provider_candidate() -> None:
    provider = OpenAlexProvider(_provider_settings("https://api.openalex.org"), NetworkSettings())
    payload = {
        "id": "https://openalex.org/W1",
        "display_name": "Attention Is All You Need",
        "publication_year": 2017,
        "ids": {"doi": "https://doi.org/10.5555/example"},
        "authorships": [
            {"author": {"display_name": "Ashish Vaswani"}},
            {"author": {"display_name": "Noam Shazeer"}},
        ],
        "primary_location": {"source": {"display_name": "NeurIPS"}},
    }

    candidate = provider.candidate_from_payload(provider.name, payload, **provider.parse_work(payload))

    assert candidate.provider == "openalex"
    assert candidate.doi == "10.5555/example"
    assert candidate.raw_payload["id"] == "https://openalex.org/W1"


def test_crossref_payload_maps_to_provider_candidate() -> None:
    provider = CrossrefProvider(_provider_settings("https://api.crossref.org"), NetworkSettings())
    payload = {
        "DOI": "10.1000/test",
        "title": ["A Test Paper"],
        "container-title": ["Journal of Tests"],
        "URL": "https://doi.org/10.1000/test",
        "issued": {"date-parts": [[2024, 5, 1]]},
        "author": [{"given": "Ada", "family": "Lovelace"}],
    }

    candidate = provider.candidate_from_payload(provider.name, payload, **provider.parse_work(payload))

    assert candidate.provider_id == "10.1000/test"
    assert candidate.authors == ["Ada Lovelace"]


def test_semantic_scholar_payload_maps_to_provider_candidate() -> None:
    provider = SemanticScholarProvider(
        _provider_settings("https://api.semanticscholar.org/graph/v1"),
        NetworkSettings(),
    )
    payload = {
        "paperId": "abc",
        "title": "A Test Paper",
        "year": 2023,
        "venue": "ACL",
        "url": "https://semanticscholar.org/paper/abc",
        "authors": [{"name": "Jane Doe"}],
        "externalIds": {"DOI": "10.1000/test", "ArXiv": "2401.00001"},
    }

    candidate = provider.candidate_from_payload(provider.name, payload, **provider.parse_work(payload))

    assert candidate.arxiv_id == "2401.00001"
    assert candidate.authors == ["Jane Doe"]


def test_pubmed_payload_maps_to_provider_candidate() -> None:
    provider = PubMedProvider(
        _provider_settings("https://eutils.ncbi.nlm.nih.gov/entrez/eutils"),
        NetworkSettings(),
    )
    payload = {
        "uid": "12345",
        "title": "A PubMed Paper",
        "authors": [{"name": "Jane Doe"}],
        "pubdate": "2020 Jan",
        "fulljournalname": "Medical Journal",
        "articleids": [{"idtype": "doi", "value": "10.1000/pubmed"}],
    }

    candidate = provider.candidate_from_payload(provider.name, payload, **provider.parse_work(payload))

    assert candidate.pmid == "12345"
    assert candidate.doi == "10.1000/pubmed"
