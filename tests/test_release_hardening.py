from pathlib import Path

import pytest

from citation_skill.errors import InputError, SettingsError
from citation_skill.main import run_process
from citation_skill.settings import load_settings


def test_explicit_missing_settings_file_raises() -> None:
    with pytest.raises(SettingsError):
        load_settings("does-not-exist.toml")


def test_empty_input_file_raises(tmp_path: Path) -> None:
    input_path = tmp_path / "empty.txt"
    input_path.write_text("", encoding="utf-8")

    with pytest.raises(InputError):
        run_process(input_path, tmp_path / "out")


def test_examples_and_docs_reference_stable_outputs() -> None:
    readme_text = Path(r"E:\LR_WS\Citation_skill\README.md").read_text(encoding="utf-8")
    release_notes = Path(r"E:\LR_WS\Citation_skill\docs\release-notes.md").read_text(encoding="utf-8")

    for required in ["records.json", "report.md", "export.bib", "export.ris", "citations.md"]:
        assert required in readme_text
        assert required in release_notes
