import json
from pathlib import Path
from types import SimpleNamespace

from citation_skill.main import run_process
from citation_skill.models.provider_models import ProviderCandidate, ProviderSearchResult
from citation_skill.models.query_models import CitationQuery
from citation_skill.providers.base import BaseCitationProvider
from citation_skill.providers.registry import ProviderRegistry
from citation_skill.settings import NetworkSettings, ProviderSettings


class StubProvider(BaseCitationProvider):
    name = "openalex"

    def _search(self, query: CitationQuery) -> ProviderSearchResult:
        candidate = ProviderCandidate(
            provider=self.name,
            provider_id="W1",
            title=query.title or "Attention Is All You Need",
            authors=["Ashish Vaswani"],
            year=2017,
            venue="NeurIPS",
            doi="10.5555/example",
            raw_payload={"id": "W1"},
        )
        return ProviderSearchResult(provider=self.name, candidates=[candidate], metadata={"result_count": 1})


def test_run_process_writes_records_and_report(tmp_path: Path, monkeypatch) -> None:
    input_path = tmp_path / "refs.txt"
    out_dir = tmp_path / "out"
    input_path.write_text("Attention Is All You Need\n", encoding="utf-8")

    def fake_build_runtime(settings_path=None):  # noqa: ANN001,ARG001
        registry = ProviderRegistry(
            providers=[StubProvider(ProviderSettings(base_url="https://example.com"), NetworkSettings())]
        )
        return SimpleNamespace(
            settings=SimpleNamespace(app=SimpleNamespace(max_candidates_per_provider=5)),
            registry=registry,
        )

    monkeypatch.setattr("citation_skill.main.build_runtime", fake_build_runtime)

    records = run_process(input_path, out_dir, debug=True)

    assert len(records) == 1
    records_payload = json.loads((out_dir / "records.json").read_text(encoding="utf-8"))
    report_text = (out_dir / "report.md").read_text(encoding="utf-8")
    bib_text = (out_dir / "export.bib").read_text(encoding="utf-8")
    ris_text = (out_dir / "export.ris").read_text(encoding="utf-8")
    citations_text = (out_dir / "citations.md").read_text(encoding="utf-8")

    assert records_payload[0]["canonical"]["title"] == "Attention Is All You Need"
    assert "# Citation Processing Report" in report_text
    assert "@misc{" in bib_text or "@article{" in bib_text or "@inproceedings{" in bib_text
    assert "TY  -" in ris_text
    assert "# Citations" in citations_text
