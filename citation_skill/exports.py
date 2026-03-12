"""Export writers based on canonical records."""

from __future__ import annotations

from pathlib import Path
import re

from citation_skill.errors import OutputError
from citation_skill.models.citation_record import CitationRecord, CitationType


def write_bibtex(records: list[CitationRecord], out_dir: Path) -> Path:
    _ensure_out_dir(out_dir)
    path = out_dir / "export.bib"
    _write_text(path, "\n\n".join(_bibtex_entry(record) for record in records) + "\n")
    return path


def write_ris(records: list[CitationRecord], out_dir: Path) -> Path:
    _ensure_out_dir(out_dir)
    path = out_dir / "export.ris"
    _write_text(path, "\n\n".join(_ris_entry(record) for record in records) + "\n")
    return path


def write_citations_markdown(records: list[CitationRecord], out_dir: Path) -> Path:
    _ensure_out_dir(out_dir)
    path = out_dir / "citations.md"
    lines = ["# Citations", ""]
    for record in records:
        canonical = record.canonical
        lines.extend(
            [
                f"## Item {record.input_index}",
                f"- Raw reference: {record.raw_reference}",
                f"- Verification: {record.verification.status.value}",
                f"- Canonical title: {canonical.title or 'N/A'}",
                f"- Authors: {_format_authors(record)}",
                f"- Year: {canonical.year or 'N/A'}",
                f"- Venue: {canonical.venue or 'N/A'}",
                f"- DOI / PMID / arXiv: {_format_identifiers(record)}",
                f"- Missing fields: {', '.join(record.quality.missing_fields) if record.quality.missing_fields else 'none'}",
                f"- Citation: {_plain_citation(record)}",
                "",
            ]
        )
    _write_text(path, "\n".join(lines))
    return path


def _bibtex_entry(record: CitationRecord) -> str:
    canonical = record.canonical
    entry_type = _bibtex_type(canonical.type)
    cite_key = _cite_key(record)
    fields = {
        "title": canonical.title,
        "author": " and ".join(_author_names(record)),
        "year": str(canonical.year) if canonical.year else None,
        "journal": canonical.venue if canonical.type == CitationType.JOURNAL_ARTICLE else None,
        "booktitle": canonical.venue if canonical.type == CitationType.CONFERENCE_PAPER else None,
        "publisher": canonical.publisher,
        "volume": canonical.volume,
        "number": canonical.issue,
        "pages": canonical.pages,
        "doi": canonical.doi,
        "url": canonical.url,
    }
    lines = [f"@{entry_type}{{{cite_key},"]
    for key, value in fields.items():
        if value:
            lines.append(f"  {key} = {{{value}}},")
    lines.append("}")
    return "\n".join(lines)


def _ris_entry(record: CitationRecord) -> str:
    canonical = record.canonical
    lines = [f"TY  - {_ris_type(canonical.type)}"]
    for author in _author_names(record):
        lines.append(f"AU  - {author}")
    if canonical.title:
        lines.append(f"TI  - {canonical.title}")
    if canonical.venue:
        lines.append(f"JO  - {canonical.venue}")
    if canonical.year:
        lines.append(f"PY  - {canonical.year}")
    if canonical.volume:
        lines.append(f"VL  - {canonical.volume}")
    if canonical.issue:
        lines.append(f"IS  - {canonical.issue}")
    if canonical.pages:
        lines.append(f"SP  - {canonical.pages}")
    if canonical.doi:
        lines.append(f"DO  - {canonical.doi}")
    if canonical.url:
        lines.append(f"UR  - {canonical.url}")
    lines.append("ER  -")
    return "\n".join(lines)


def _plain_citation(record: CitationRecord) -> str:
    canonical = record.canonical
    authors = _format_authors(record)
    parts = [authors]
    if canonical.year:
        parts.append(f"({canonical.year})")
    if canonical.title:
        parts.append(canonical.title)
    if canonical.venue:
        parts.append(canonical.venue)
    if canonical.doi:
        parts.append(f"doi:{canonical.doi}")
    return ". ".join(part for part in parts if part and part != "N/A")


def _format_authors(record: CitationRecord) -> str:
    names = _author_names(record)
    return ", ".join(names) if names else "N/A"


def _author_names(record: CitationRecord) -> list[str]:
    return [author.full or " ".join(part for part in [author.given, author.family] if part) for author in record.canonical.authors]


def _format_identifiers(record: CitationRecord) -> str:
    values = [record.canonical.doi, record.canonical.pmid, record.canonical.arxiv_id]
    return " / ".join(value for value in values if value) or "N/A"


def _bibtex_type(citation_type: CitationType) -> str:
    if citation_type == CitationType.CONFERENCE_PAPER:
        return "inproceedings"
    if citation_type == CitationType.JOURNAL_ARTICLE:
        return "article"
    if citation_type == CitationType.PREPRINT:
        return "misc"
    return "misc"


def _ris_type(citation_type: CitationType) -> str:
    if citation_type == CitationType.CONFERENCE_PAPER:
        return "CPAPER"
    if citation_type == CitationType.JOURNAL_ARTICLE:
        return "JOUR"
    return "GEN"


def _cite_key(record: CitationRecord) -> str:
    first_author = next((author.family or author.full for author in record.canonical.authors if author.family or author.full), "record")
    year = str(record.canonical.year or "nd")
    title = record.canonical.title or "untitled"
    slug = re.sub(r"[^a-z0-9]+", "", title.lower())[:12]
    author_slug = re.sub(r"[^a-z0-9]+", "", (first_author or "record").lower())[:12]
    return f"{author_slug}{year}{slug}"


def _ensure_out_dir(out_dir: Path) -> None:
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise OutputError(f"unable to create output directory: {out_dir}") from exc


def _write_text(path: Path, content: str) -> None:
    try:
        path.write_text(content, encoding="utf-8")
    except OSError as exc:
        raise OutputError(f"unable to write output file: {path}") from exc
