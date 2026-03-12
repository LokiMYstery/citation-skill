"""Minimal end-to-end citation processing pipeline."""

from __future__ import annotations

from pathlib import Path

from citation_skill.errors import InputError
from citation_skill.ingest.reader import read_input
from citation_skill.ingest.splitter import split_references
from citation_skill.exports import write_bibtex, write_citations_markdown, write_ris
from citation_skill.match.scoring import score_candidate
from citation_skill.match.verifier import verify_candidate
from citation_skill.merge import adjust_verification, merge_candidates
from citation_skill.models.citation_record import (
    CanonicalCitation,
    CitationRecord,
    ProviderPayloads,
    QualityReport,
    SourceIdentifiers,
    VerificationResult,
    VerificationStatus,
)
from citation_skill.models.provider_models import ProviderCandidate
from citation_skill.output import write_records_json
from citation_skill.parse.reference_guess import guess_query_from_reference
from citation_skill.providers.registry import ProviderRegistry
from citation_skill.reporting import write_report
from citation_skill.utils.ids import new_record_id


def process_references(
    input_path: Path,
    out_dir: Path,
    registry: ProviderRegistry,
    *,
    enabled_provider_names: set[str] | None = None,
    max_candidates: int,
    debug: bool,
) -> list[CitationRecord]:
    payload = read_input(input_path=input_path)
    raw_items = split_references(payload.text)
    raw_items = [item for item in raw_items if item.strip()]
    if not raw_items:
        raise InputError("no valid references found after splitting input")
    records: list[CitationRecord] = []

    for index, raw_reference in enumerate(raw_items, start=1):
        parsed_reference, query = guess_query_from_reference(raw_reference, max_candidates=max_candidates)
        candidate_results = []
        query_trace = []

        routed = registry.route(query)
        if enabled_provider_names:
            routed = [provider for provider in routed if provider.name in enabled_provider_names]

        for provider in routed:
            result = provider.search(query)
            candidate_results.extend(result.candidates)
            query_trace.append(
                {
                    "provider": provider.name,
                    "query_title": query.title,
                    "query_doi": query.doi,
                    "query_pmid": query.pmid,
                    "query_arxiv_id": query.arxiv_id,
                    "candidate_count": len(result.candidates),
                    "error": result.error,
                    "metadata": result.metadata,
                }
            )

        record = _build_record(
            input_index=index,
            raw_reference=raw_reference,
            input_format=payload.input_format,
            parsed_reference=parsed_reference,
            candidates=candidate_results,
            query=query,
            query_trace=query_trace if debug else query_trace,
        )
        records.append(record)

    output_files = [
        write_records_json(records, out_dir).name,
        write_report_placeholder_name(),
        write_bibtex(records, out_dir).name,
        write_ris(records, out_dir).name,
        write_citations_markdown(records, out_dir).name,
    ]
    write_report(records, out_dir, output_files)
    return records


def _build_record(
    *,
    input_index: int,
    raw_reference: str,
    input_format: str,
    parsed_reference,
    candidates: list[ProviderCandidate],
    query,
    query_trace: list[dict],
) -> CitationRecord:
    best_candidate, verification, match_candidates = _select_best_candidate(query, candidates)
    if best_candidate:
        merge_result = merge_candidates(best_candidate, candidates)
        verification, downgrade_reasons = adjust_verification(
            verification,
            quality=merge_result.quality,
            supporting_sources=merge_result.supporting_sources,
        )
        verification.reason_summary = (
            f"{merge_result.reason_summary}"
            f"{'; ' + '; '.join(downgrade_reasons) if downgrade_reasons else ''}"
            f"; confidence={verification.confidence:.3f}"
        )
        canonical = merge_result.canonical
        source_records = merge_result.source_records
        source_ids = merge_result.source_ids
        quality = merge_result.quality
    else:
        canonical = CanonicalCitation()
        source_records = ProviderPayloads()
        source_ids = SourceIdentifiers()
        quality = QualityReport(missing_fields=_missing_fields(CanonicalCitation()))

    return CitationRecord(
        record_id=new_record_id(),
        input_index=input_index,
        raw_reference=raw_reference,
        input_format=input_format,
        parsed_reference=parsed_reference,
        verification=verification,
        canonical=canonical,
        source_records=source_records,
        source_ids=source_ids,
        quality=quality,
        debug={
            "query_trace": query_trace,
            "match_candidates": match_candidates,
            "selected_candidate_reason": verification.reason_summary,
        },
    )


def _select_best_candidate(query, candidates: list[ProviderCandidate]) -> tuple[
    ProviderCandidate | None, VerificationResult, list[dict]
]:
    if not candidates:
        verification = VerificationResult(
            status=VerificationStatus.UNVERIFIED,
            confidence=0.0,
            reason_summary="no provider candidates found",
            source_agreement_count=0,
            matched_sources=[],
        )
        return None, verification, []

    scored: list[tuple[ProviderCandidate, float]] = []
    match_candidates: list[dict] = []
    for candidate in candidates:
        breakdown = score_candidate(query, candidate, candidates)
        candidate.score_breakdown = breakdown.model_dump()
        scored.append((candidate, breakdown.total))
        match_candidates.append(
            {
                "provider": candidate.provider,
                "provider_id": candidate.provider_id,
                "title": candidate.title,
                "score": round(breakdown.total, 4),
                "score_breakdown": breakdown.model_dump(),
            }
        )

    scored.sort(key=lambda item: item[1], reverse=True)
    best_candidate = scored[0][0]
    verification = verify_candidate(best_candidate, score_candidate(query, best_candidate, candidates))
    verification.reason_summary = f"selected {best_candidate.provider} candidate with score {scored[0][1]:.3f}"
    verification.source_agreement_count = int(
        round(best_candidate.score_breakdown.get("source_agreement_bonus", 0.0) / 0.5)
    )
    verification.matched_sources = sorted({candidate.provider for candidate, _ in scored[:1]})
    return best_candidate, verification, match_candidates


def _missing_fields(canonical: CanonicalCitation) -> list[str]:
    missing = []
    if not canonical.title:
        missing.append("title")
    if not canonical.authors:
        missing.append("authors")
    if not canonical.year:
        missing.append("year")
    if not canonical.venue:
        missing.append("venue")
    if not canonical.doi:
        missing.append("doi")
    return missing


def write_report_placeholder_name() -> str:
    return "report.md"
