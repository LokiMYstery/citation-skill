from pathlib import Path

from citation_skill.ingest.reader import read_input


def test_reader_strips_utf8_bom(tmp_path: Path) -> None:
    path = tmp_path / "refs.txt"
    path.write_text("\ufeffAttention Is All You Need", encoding="utf-8")

    payload = read_input(input_path=path)

    assert payload.text == "Attention Is All You Need"
