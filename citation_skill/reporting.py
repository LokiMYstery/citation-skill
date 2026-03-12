"""Markdown reporting."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from citation_skill.errors import OutputError
from citation_skill.models.citation_record import CitationRecord


def write_report(records: list[CitationRecord], out_dir: Path, output_files: list[str]) -> Path:
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise OutputError(f"unable to create output directory: {out_dir}") from exc
    output_path = out_dir / "report.md"

    statuses = Counter(record.verification.status.value for record in records)
    missing_fields = Counter()
    conflicting_fields = Counter()
    provider_hits = Counter()
    failures: list[str] = []

    for record in records:
        missing_fields.update(record.quality.missing_fields)
        conflicting_fields.update(record.quality.conflicting_fields.keys())
        for trace in record.debug.query_trace:
            provider = trace.get("provider")
            candidate_count = trace.get("candidate_count", 0)
            if provider and candidate_count:
                provider_hits[provider] += 1
        if record.verification.status.value in {"uncertain", "unverified", "likely_fake_or_invalid"}:
            failures.append(
                f"- item {record.input_index}: {record.verification.reason_summary or 'no verification reason'}"
            )

    lines = [
        "# Citation Processing Report",
        "",
        "## Overview",
        f"- Total input references: {len(records)}",
        f"- Successfully processed: {len(records)}",
        f"- Verified: {statuses.get('verified', 0)}",
        f"- Likely real: {statuses.get('likely_real', 0)}",
        f"- Uncertain: {statuses.get('uncertain', 0)}",
        f"- Unverified: {statuses.get('unverified', 0)}",
        f"- Likely fake or invalid: {statuses.get('likely_fake_or_invalid', 0)}",
        "",
        "## Missing Fields Summary",
    ]
    if missing_fields:
        for field_name, count in sorted(missing_fields.items()):
            lines.append(f"- {field_name}: {count}")
    else:
        lines.append("- none: 0")

    lines.extend(["", "## Conflicting Fields Summary"])
    if conflicting_fields:
        for field_name, count in sorted(conflicting_fields.items()):
            lines.append(f"- {field_name}: {count}")
    else:
        lines.append("- none: 0")

    lines.extend(["", "## Provider Hits"])
    for provider_name in ["openalex", "crossref", "pubmed", "semantic_scholar"]:
        lines.append(f"- {provider_name}: {provider_hits.get(provider_name, 0)}")

    lines.extend(["", "## Failed / Unverified Items"])
    lines.extend(failures or ["- none"])

    lines.extend(["", "## Output Files"])
    for file_name in output_files:
        lines.append(f"- {file_name}")

    try:
        output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except OSError as exc:
        raise OutputError(f"unable to write output file: {output_path}") from exc
    return output_path
