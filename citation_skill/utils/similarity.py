"""String similarity helpers."""

from __future__ import annotations

from difflib import SequenceMatcher


def similarity_ratio(left: str | None, right: str | None) -> float:
    if not left or not right:
        return 0.0
    return SequenceMatcher(a=left.lower(), b=right.lower()).ratio()
