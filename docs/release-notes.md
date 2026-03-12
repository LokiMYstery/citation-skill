# Release Notes

## Release Hardening Pass

Regression samples executed during this pass:

- `examples/sample_title_only.txt`
- `examples/sample_multiline_partial.txt`
- `examples/sample_markdown_list.md`

Conclusions:

- dirty input splitting remains conservative
- title-only inputs remain processable without crashing
- multiline partial references stay merged
- markdown list prefixes are stripped correctly
- provider failures do not abort the full run
- observed external rate limiting from Crossref on one title-only regression; retry + partial-source fallback behaved as expected
- output directory layout is stable:
  - `records.json`
  - `report.md`
  - `export.bib`
  - `export.ris`
  - `citations.md`
