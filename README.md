# Citation Skill

Conservative citation processing for dirty reference lists. The project reads `.txt` or `.md` inputs, splits references conservatively, extracts query seeds, queries multiple providers, merges canonical metadata, and writes machine-readable plus human-readable outputs.

## Core Capabilities

- Conservative splitting of dirty `.txt` / `.md` reference lists
- Query seed extraction for title, authors, year, DOI, PMID, and arXiv ID
- Provider lookup via OpenAlex, Crossref, PubMed, and Semantic Scholar
- Canonical merge with `missing_fields`, `conflicting_fields`, and `inferred_fields`
- Export to `records.json`, `report.md`, `export.bib`, `export.ris`, and `citations.md`

## Requirements

- Python `3.11+`

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
```

## Configuration

Copy [settings.example.toml](/E:/LR_WS/Citation_skill/settings.example.toml) to `settings.local.toml` and adjust as needed.

- `settings.local.toml` is for local keys and machine-specific settings
- `settings.local.toml` should not be committed
- Optional API keys:
  - OpenAlex: optional
  - Crossref: no API key, but `mailto` is recommended
  - PubMed: optional NCBI API key
  - Semantic Scholar: optional API key, but may improve quota

Default release-oriented settings:

- `max_candidates_per_provider = 3`
- `timeout_seconds = 12.0`
- `max_retries = 2`

## Usage

```bash
citation-skill process refs.txt --out-dir outputs
```

```bash
citation-skill process refs.md --out-dir outputs --provider openalex --provider crossref --max-candidates 3 --debug
```

## Output Files

- `records.json`
- `report.md`
- `export.bib`
- `export.ris`
- `citations.md`

## Known Limitations

- No LLM-based parsing or fact synthesis
- Provider coverage depends on external APIs
- Title-only inputs remain conservative and may stay `uncertain` or `unverified`
- The tool does not invent missing bibliographic fields

## Examples

See:

- [usage.md](/E:/LR_WS/Citation_skill/docs/usage.md)
- [examples.md](/E:/LR_WS/Citation_skill/docs/examples.md)
- [release-notes.md](/E:/LR_WS/Citation_skill/docs/release-notes.md)
