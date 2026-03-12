"""Text normalization helpers."""

from __future__ import annotations

import re

_PREFIX_RE = re.compile(r"^\s*(?:\[\d+\]|\d+[.)]|[ivxlcdm]+[.)]|[-*+])\s+", re.IGNORECASE)
_WS_RE = re.compile(r"\s+")


def strip_reference_prefix(text: str) -> str:
    return _PREFIX_RE.sub("", text.strip(), count=1)


def normalize_whitespace(text: str) -> str:
    return _WS_RE.sub(" ", text).strip()

