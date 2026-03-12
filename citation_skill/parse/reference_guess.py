"""Conservative reference parsing for provider query seeds."""

from __future__ import annotations

import re

from citation_skill.models.citation_record import ParsedReference
from citation_skill.models.query_models import CitationQuery
from citation_skill.parse.identifier_extractor import (
    extract_arxiv_id,
    extract_doi,
    extract_pmid,
    extract_year,
)
from citation_skill.utils.text import normalize_whitespace

QUOTED_TITLE_RE = re.compile(r"[\"“](.+?)[\"”]")
TRAILING_IDENTIFIER_RE = re.compile(r"(?:doi|pmid|arxiv)\s*[:：].*$", re.IGNORECASE)
WEIRD_PUNCT_RE = re.compile(r"[，；：]+")
VENUE_TAIL_RE = re.compile(
    r"\b(?:neurips|nips|icml|iclr|acl|emnlp|naacl|cvpr|iccv|eccv|aaai|ijcai|kdd|sigir|www)\b.*$",
    re.IGNORECASE,
)


def guess_query_from_reference(raw_reference: str, max_candidates: int) -> tuple[ParsedReference, CitationQuery]:
    cleaned = _clean_reference(raw_reference)
    doi = extract_doi(cleaned)
    pmid = extract_pmid(cleaned)
    arxiv_id = extract_arxiv_id(cleaned)
    year = extract_year(cleaned)
    title = _guess_title(cleaned, year)
    authors = _guess_authors(cleaned, year)

    parsed = ParsedReference(
        raw_title_guess=title,
        raw_authors_guess=authors,
        raw_year_guess=year,
        raw_doi_guess=doi,
        raw_pmid_guess=pmid,
        raw_arxiv_id_guess=arxiv_id,
    )
    query = CitationQuery(
        raw_reference=cleaned,
        title=title,
        authors=authors,
        year=year,
        doi=doi,
        pmid=pmid,
        arxiv_id=arxiv_id,
        max_candidates=max_candidates,
    )
    return parsed, query


def _guess_title(text: str, year: int | None) -> str | None:
    quoted = QUOTED_TITLE_RE.search(text)
    if quoted:
        return normalize_whitespace(quoted.group(1))

    working = TRAILING_IDENTIFIER_RE.sub("", text)
    if year:
        working = working.replace(str(year), " ")
    parts = [normalize_whitespace(part) for part in re.split(r"[.!?]", working) if normalize_whitespace(part)]
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]
    if any(_looks_like_author_segment(part) for part in parts[:2]):
        for part in parts:
            if not _looks_like_author_segment(part) and _looks_like_title_segment(part):
                return _strip_venue_tail(part)
    longest_titleish = max(parts, key=lambda part: len(part.split()))
    if _looks_like_title_segment(longest_titleish):
        return _strip_venue_tail(longest_titleish)
    return _strip_venue_tail(parts[0])


def _guess_authors(text: str, year: int | None) -> list[str]:
    if year and str(year) in text:
        prefix = text.split(str(year), 1)[0]
    else:
        prefix = text.split(".", 1)[0]
    prefix = normalize_whitespace(prefix)
    if not prefix or not _looks_like_author_segment(prefix):
        return []
    parts = [
        normalize_whitespace(part)
        for part in re.split(r",| and | & |;", prefix)
        if normalize_whitespace(part)
    ]
    return parts[:5]


def _looks_like_author_segment(text: str) -> bool:
    lowered = text.lower()
    if any(token in lowered for token in ["doi", "pmid", "arxiv", "journal", "conference"]):
        return False
    commas = text.count(",")
    initials = len(re.findall(r"\b[A-Z]\.", text))
    words = text.split()
    return commas > 0 or (initials > 0 and len(words) <= 12)


def _looks_like_title_segment(text: str) -> bool:
    lowered = text.lower()
    if any(token in lowered for token in ["doi", "pmid", "arxiv", "http://", "https://"]):
        return False
    words = text.split()
    return len(words) >= 3


def _clean_reference(text: str) -> str:
    cleaned = WEIRD_PUNCT_RE.sub(". ", text)
    cleaned = cleaned.replace("–", "-").replace("—", "-")
    cleaned = cleaned.replace("“", '"').replace("”", '"')
    return normalize_whitespace(cleaned)


def _strip_venue_tail(text: str) -> str:
    stripped = VENUE_TAIL_RE.sub("", text).strip(" .,-")
    return stripped or text
