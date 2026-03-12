# Usage

## Goal

Process dirty or partial reference lists into conservative canonical citation records with explicit uncertainty, conflicts, and inferred fields.

## Supported Inputs

- `.txt` file
- `.md` file
- Typical contents:
  - full references
  - title-only lines
  - partial references
  - multiline references
  - references mixed with numbering or markdown bullets

## Output Files

- `records.json`: full structured output using `CitationRecord`
- `report.md`: processing summary, status distribution, missing/conflicting fields, provider hits, failure summary, output file list
- `export.bib`: BibTeX generated from canonical records
- `export.ris`: RIS generated from canonical records
- `citations.md`: human-readable per-record summary and plain citation rendering

## Verification States

- `verified`: strong evidence, usually identifier-backed and consistent
- `likely_real`: likely correct but still incomplete or lightly conflicting
- `uncertain`: plausible but with insufficient agreement or notable conflicts
- `unverified`: no strong verification achieved
- `likely_fake_or_invalid`: strong signs of invalid or non-matching reference

## Quality Fields

- `missing_fields`: canonical fields that remain empty after merge
- `conflicting_fields`: provider fields that disagree materially
- `inferred_fields`: canonical fields inferred from rules rather than copied directly from a provider field

## Settings

Create `settings.local.toml` next to the project root. Start from [settings.example.toml](/E:/LR_WS/Citation_skill/settings.example.toml).

Configuration includes:

- app log level
- per-provider enable flags
- optional provider API keys
- base URLs
- network timeout and retry settings
- conservative default release values:
  - `max_candidates_per_provider = 3`
  - `timeout_seconds = 12.0`
  - `max_retries = 2`

## CLI

```bash
citation-skill process refs.txt --out-dir outputs
```

```bash
citation-skill process refs.md --out-dir outputs --provider openalex --provider crossref --max-candidates 5 --debug
```

## Known Limitations

- No LLM parsing or fact synthesis is used
- Dirty input parsing is rule-based and intentionally conservative
- Provider coverage and metadata quality depend on external APIs
- External rate limiting can still reduce provider coverage for a given run
- The system will not invent DOI, pages, volume, issue, or publisher fields
- Title-only inputs can still resolve to wrong near-matches if provider results are weak; these should remain `uncertain` or `unverified`
