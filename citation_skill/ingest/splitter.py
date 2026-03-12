"""Conservative reference splitting."""

from __future__ import annotations

import re

from citation_skill.utils.text import normalize_whitespace, strip_reference_prefix

_NUMBERED_PREFIX = re.compile(
    r"^\s*(?:\[\d+\]|\(\d+\)|\d+[.)]|[ivxlcdm]+[.)]|[（(]\d+[)）])\s+",
    re.IGNORECASE,
)
_BULLET_PREFIX = re.compile(r"^\s*[-*+]\s+")
_CONTINUATION_HINT = re.compile(
    r"^(?:doi[:\s]|https?://|www\.|pp?\.\s*\d|vol\.?\s*\d|issue\s*\d|no\.?\s*\d)",
    re.IGNORECASE,
)
_TITLEISH_LINE = re.compile(r"[A-Za-z]{3,}")


def _looks_like_new_reference(line: str) -> bool:
    if _NUMBERED_PREFIX.match(line):
        return True
    if _BULLET_PREFIX.match(line):
        return True
    return False


def split_references(text: str) -> list[str]:
    """Split references conservatively."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [_normalize_line(raw_line) for raw_line in normalized.split("\n")]
    items: list[str] = []
    current: list[str] = []
    previous_blank = False

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            if current:
                items.append(_finalize_item(current))
                current = []
            previous_blank = True
            continue
        if current and previous_blank and _should_force_split_after_blank(raw_line, current):
            items.append(_finalize_item(current))
            current = []
        elif current and _looks_like_new_reference(raw_line):
            items.append(_finalize_item(current))
            current = []
        elif current and _should_continue_previous(raw_line, current[-1]):
            current.append(raw_line)
            previous_blank = False
            continue
        current.append(raw_line)
        previous_blank = False

    if current:
        items.append(_finalize_item(current))
    return [item for item in items if item]


def _finalize_item(lines: list[str]) -> str:
    stripped = [strip_reference_prefix(line) if index == 0 else line.strip() for index, line in enumerate(lines)]
    return normalize_whitespace(" ".join(part for part in stripped if part))


def _normalize_line(line: str) -> str:
    cleaned = line.strip()
    cleaned = cleaned.replace("•", "- ").replace("·", " ")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    return cleaned


def _should_force_split_after_blank(line: str, current: list[str]) -> bool:
    if _looks_like_new_reference(line):
        return True
    if _CONTINUATION_HINT.match(line):
        return False
    return len(current) > 0 and bool(_TITLEISH_LINE.search(line))


def _should_continue_previous(current_line: str, previous_line: str) -> bool:
    if _CONTINUATION_HINT.match(current_line):
        return True
    if current_line[:1].islower():
        return True
    if previous_line.rstrip().endswith((",", ";", ":")):
        return True
    if re.match(r"^\d{4}\b", current_line):
        return True
    return False
