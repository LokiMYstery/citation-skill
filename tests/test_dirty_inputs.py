from citation_skill.ingest.splitter import split_references
from citation_skill.parse.reference_guess import guess_query_from_reference


def test_dirty_multiline_references_are_merged_conservatively() -> None:
    text = """
[1] Smith, J., Doe, A.
Attention Is All You Need.
NeurIPS 2017.
doi:10.5555/example

- Another Paper Title
continuation line with venue info
https://example.org/paper
"""

    items = split_references(text)

    assert len(items) == 2
    assert "doi:10.5555/example" in items[0]
    assert "https://example.org/paper" in items[1]


def test_title_only_input_stays_single_reference() -> None:
    items = split_references("Attention Is All You Need")

    assert items == ["Attention Is All You Need"]


def test_numbered_and_markdown_list_prefixes_are_removed() -> None:
    text = "[1] Attention Is All You Need\n- Language Models are Few-Shot Learners"

    items = split_references(text)

    assert items == ["Attention Is All You Need", "Language Models are Few-Shot Learners"]


def test_dirty_reference_query_seed_extraction_improves_identifier_and_title_guess() -> None:
    parsed, query = guess_query_from_reference(
        "[12] Smith, J.; Doe, A. \"Attention Is All You Need\". 2017. doi:10.5555/example.",
        max_candidates=5,
    )

    assert parsed.raw_doi_guess == "10.5555/example"
    assert parsed.raw_year_guess == 2017
    assert query.title == "Attention Is All You Need"
    assert query.authors


def test_query_seed_extraction_handles_arxiv_and_pmid() -> None:
    parsed, query = guess_query_from_reference(
        "A Study on Something. PMID:12345678 arXiv:2401.01234v2",
        max_candidates=5,
    )

    assert parsed.raw_pmid_guess == "12345678"
    assert parsed.raw_arxiv_id_guess == "2401.01234v2"
    assert query.pmid == "12345678"
    assert query.arxiv_id == "2401.01234v2"
