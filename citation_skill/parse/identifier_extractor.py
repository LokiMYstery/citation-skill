"""Identifier extraction helpers."""

from __future__ import annotations

import re

DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b", re.IGNORECASE)
PMID_RE = re.compile(r"\bPMID[:\s]*([0-9]{4,9})\b", re.IGNORECASE)
ARXIV_RE = re.compile(
    r"\b(?:arXiv[:\s]*)?((?:\d{4}\.\d{4,5})(?:v\d+)?|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})(?:v\d+)?\b",
    re.IGNORECASE,
)
YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b")


def extract_doi(text: str) -> str | None:
    match = DOI_RE.search(text)
    return match.group(0).rstrip(").,;]}>") if match else None


def extract_pmid(text: str) -> str | None:
    match = PMID_RE.search(text)
    return match.group(1) if match else None


def extract_arxiv_id(text: str) -> str | None:
    match = ARXIV_RE.search(text)
    return match.group(1) if match else None


def extract_year(text: str) -> int | None:
    matches = YEAR_RE.findall(text)
    if not matches:
        return None
    years = [int(value) for value in matches]
    plausible = [year for year in years if 1900 <= year <= 2100]
    return plausible[0] if plausible else None
