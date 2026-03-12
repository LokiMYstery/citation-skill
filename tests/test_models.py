from pydantic import ValidationError

from citation_skill.models.citation_record import CitationRecord


def test_citation_record_accepts_missing_optional_fields() -> None:
    record = CitationRecord(
        record_id="r1",
        input_index=1,
        raw_reference="Example reference",
        input_format="raw_text",
    )

    assert record.canonical.title is None
    assert record.quality.inferred_fields == []
    assert record.debug.query_trace == []


def test_invalid_enums_raise() -> None:
    try:
        CitationRecord(
            record_id="r1",
            input_index=1,
            raw_reference="Example reference",
            input_format="raw_text",
            verification={"status": "definitely_real"},
        )
    except ValidationError:
        pass
    else:
        raise AssertionError("expected verification enum validation to fail")


def test_serialization_of_debug_and_quality_is_stable() -> None:
    record = CitationRecord(
        record_id="r1",
        input_index=1,
        raw_reference="Example reference",
        input_format="raw_text",
        quality={"inferred_fields": ["year"]},
        debug={"query_trace": [{"provider": "openalex"}]},
    )

    data = record.model_dump()

    assert data["quality"]["inferred_fields"] == ["year"]
    assert data["debug"]["query_trace"] == [{"provider": "openalex"}]

