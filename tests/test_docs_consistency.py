from pathlib import Path


ROOT = Path(r"E:\LR_WS\Citation_skill")


def test_skill_and_usage_docs_reference_current_outputs() -> None:
    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    usage_text = (ROOT / "docs" / "usage.md").read_text(encoding="utf-8")

    for required in ["records.json", "report.md", "export.bib", "export.ris", "citations.md"]:
        assert required in skill_text
        assert required in usage_text
    assert "usage.md" in readme_text


def test_cli_help_mentions_required_flags() -> None:
    cli_text = (ROOT / "citation_skill" / "cli.py").read_text(encoding="utf-8")

    for required in ["process", "--out-dir", "--debug", "--max-candidates", "--provider"]:
        assert required in cli_text
