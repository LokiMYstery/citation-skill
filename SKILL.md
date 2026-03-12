---
name: citation-skill
description: Conservative citation ingestion, dirty reference splitting, provider lookup, canonical merge, verification, and export. Use when Codex needs to process `.txt` or `.md` reference lists, extract citation query seeds, verify references against OpenAlex/Crossref/PubMed/Semantic Scholar, merge canonical metadata, or produce `records.json`, `report.md`, `export.bib`, `export.ris`, and `citations.md`.
---

# Citation Skill

Build and maintain a citation processing workflow that prefers explicit rules, source traceability, and conservative verification states over speculative completion.

## Follow these defaults

- Use Python 3.11+.
- Use Pydantic models for schemas and provider payload boundaries.
- Keep provider-specific models separate from canonical citation models.
- Prefer sync implementations with interfaces that can later gain async variants.
- Preserve uncertainty explicitly; do not invent identifiers or bibliographic fields.

## Current capabilities

- Read `.txt` and `.md` reference files.
- Split dirty reference lists conservatively, including numbering, markdown bullets, multiline references, and identifier continuation lines.
- Extract query seeds without LLM dependencies:
  - title guesses
  - author guesses
  - year guesses
  - DOI / PMID / arXiv IDs
- Query OpenAlex, Crossref, PubMed, and Semantic Scholar.
- Rank candidates conservatively and keep explicit uncertainty.
- Merge provider results into canonical citation fields while recording:
  - `missing_fields`
  - `conflicting_fields`
  - `inferred_fields`
- Export:
  - `records.json`
  - `report.md`
  - `export.bib`
  - `export.ris`
  - `citations.md`

## Verification policy

- Prefer `uncertain` or `unverified` when evidence is weak or conflicting.
- Do not invent DOI, PMID, arXiv ID, pages, volume, issue, or publisher fields.
- Keep provider raw payloads available for debugging and conflict explanation.

## Known limits

- No LLM-based parsing or fact synthesis.
- No custom citation template generation.
- Provider query strategy remains shallow and sync-first.
