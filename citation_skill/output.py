"""Output writers."""

from __future__ import annotations

import json
from pathlib import Path

from citation_skill.errors import OutputError
from citation_skill.models.citation_record import CitationRecord


def write_records_json(records: list[CitationRecord], out_dir: Path) -> Path:
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise OutputError(f"unable to create output directory: {out_dir}") from exc
    output_path = out_dir / "records.json"
    try:
        output_path.write_text(
            json.dumps([record.model_dump(mode="json") for record in records], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError as exc:
        raise OutputError(f"unable to write output file: {output_path}") from exc
    return output_path
