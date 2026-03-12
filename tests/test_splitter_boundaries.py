from citation_skill.ingest.splitter import split_references


def test_splitter_handles_blank_lines() -> None:
    text = "Ref one.\n\nRef two."

    assert split_references(text) == ["Ref one.", "Ref two."]


def test_splitter_handles_numbered_entries() -> None:
    text = "[1] Ref one.\n[2] Ref two."

    assert split_references(text) == ["Ref one.", "Ref two."]


def test_splitter_handles_multiline_entry_conservatively() -> None:
    text = "Smith J. Title line.\nContinuation line with venue info.\n\n[2] Other ref."

    assert split_references(text) == [
        "Smith J. Title line. Continuation line with venue info.",
        "Other ref.",
    ]


def test_splitter_handles_markdown_list_prefixes() -> None:
    text = "- Ref one.\n- Ref two."

    assert split_references(text) == ["Ref one.", "Ref two."]


def test_splitter_prefers_not_to_over_split_ambiguous_lines() -> None:
    text = "Ref one first line.\nstill same reference\nanother continuation."

    assert split_references(text) == ["Ref one first line. still same reference another continuation."]


def test_splitter_keeps_identifier_continuation_lines_with_previous_reference() -> None:
    text = "Smith J. A Paper Title.\nDOI: 10.1000/test\n\n[2] Other paper."

    assert split_references(text) == [
        "Smith J. A Paper Title. DOI: 10.1000/test",
        "Other paper.",
    ]
