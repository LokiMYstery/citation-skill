from citation_skill.parse.reference_guess import guess_query_from_reference


def test_guess_query_from_complete_reference() -> None:
    parsed, query = guess_query_from_reference(
        "Smith, J., Doe, A. Attention Is All You Need. NeurIPS. 2017. doi:10.5555/example",
        max_candidates=5,
    )

    assert parsed.raw_doi_guess == "10.5555/example"
    assert query.year == 2017
    assert "Attention Is All You Need" in (query.title or "")
    assert query.authors


def test_guess_query_from_dirty_title_text() -> None:
    parsed, query = guess_query_from_reference(
        "attention is all you need transformer paper",
        max_candidates=5,
    )

    assert parsed.raw_doi_guess is None
    assert query.title == "attention is all you need transformer paper"
    assert query.authors == []


def test_guess_query_from_partial_multiline_reference() -> None:
    parsed, query = guess_query_from_reference(
        "Smith, J., Doe, A. \nAttention Is All You Need\nNeurIPS 2017",
        max_candidates=5,
    )

    assert query.title == "Attention Is All You Need"
    assert parsed.raw_year_guess == 2017
    assert query.authors
