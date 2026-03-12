# Examples

## Example 1: Full reference

Input:

```text
[1] Vaswani, A., Shazeer, N., et al. Attention Is All You Need. NeurIPS 2017. doi:10.5555/example
```

Expected behavior:

- DOI extracted directly
- provider lookup should converge quickly
- canonical record should include title, authors, year, venue, DOI

## Example 2: Title only

Input:

```text
Attention Is All You Need
```

Expected behavior:

- title guess equals full input
- provider lookup is title-based
- final status may remain `uncertain` or `unverified` if support is weak

## Example 3: Multiline partial reference

Input:

```text
Smith, J., Doe, A.
Attention Is All You Need
NeurIPS 2017
```

Expected behavior:

- lines stay merged as one reference
- title guess should focus on the title line
- venue tail should not be swallowed into title

## Example 4: Markdown list

Input:

```text
- Attention Is All You Need
- Language Models are Few-Shot Learners
```

Expected behavior:

- markdown bullet prefixes are stripped
- two distinct references are processed

## Example 5: Identifier continuation line

Input:

```text
Smith J. A Paper Title.
DOI: 10.1000/test
```

Expected behavior:

- DOI line is merged back into the same reference
- DOI seed is extracted

