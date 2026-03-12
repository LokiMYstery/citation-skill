from pathlib import Path

from citation_skill.exports import write_bibtex, write_citations_markdown, write_ris
from citation_skill.models.citation_record import (
    Author,
    CanonicalCitation,
    CitationRecord,
    CitationType,
    QualityReport,
    VerificationResult,
)


def _record() -> CitationRecord:
    return CitationRecord(
        record_id="r1",
        input_index=1,
        raw_reference="Raw reference",
        input_format="txt",
        canonical=CanonicalCitation(
            title="Attention Is All You Need",
            authors=[
                Author(given="Ashish", family="Vaswani", full="Ashish Vaswani"),
                Author(given="Noam", family="Shazeer", full="Noam Shazeer"),
            ],
            year=2017,
            type=CitationType.CONFERENCE_PAPER,
            venue="NeurIPS",
            publisher="Curran Associates",
            volume="30",
            pages="1-11",
            doi="10.5555/example",
            url="https://doi.org/10.5555/example",
        ),
        verification=VerificationResult(status="likely_real", confidence=0.75),
        quality=QualityReport(missing_fields=[]),
    )


def test_bibtex_export_uses_canonical_fields(tmp_path: Path) -> None:
    path = write_bibtex([_record()], tmp_path)
    content = path.read_text(encoding="utf-8")

    assert "@inproceedings{" in content
    assert "title = {Attention Is All You Need}" in content
    assert "publisher = {Curran Associates}" in content


def test_ris_export_uses_canonical_fields(tmp_path: Path) -> None:
    path = write_ris([_record()], tmp_path)
    content = path.read_text(encoding="utf-8")

    assert "TY  - CPAPER" in content
    assert "TI  - Attention Is All You Need" in content
    assert "DO  - 10.5555/example" in content


def test_citations_markdown_renders_summary(tmp_path: Path) -> None:
    path = write_citations_markdown([_record()], tmp_path)
    content = path.read_text(encoding="utf-8")

    assert "## Item 1" in content
    assert "- Verification: likely_real" in content
    assert "- Citation: Ashish Vaswani, Noam Shazeer. (2017)." in content
