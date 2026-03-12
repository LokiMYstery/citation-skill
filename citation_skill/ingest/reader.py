"""Read raw input from file or direct text."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from citation_skill.constants import SUPPORTED_INPUT_FORMATS
from citation_skill.errors import InputError

_ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200d\ufeff]")


@dataclass(slots=True)
class InputPayload:
    text: str
    input_format: str
    source: str


def read_input(input_path: Path | None = None, raw_text: str | None = None) -> InputPayload:
    if input_path:
        suffix = input_path.suffix.lower().lstrip(".") or "raw_text"
        if suffix not in {"txt", "md"}:
            raise InputError("input file must be a .txt or .md file")
        text = _clean_input_text(input_path.read_text(encoding="utf-8"))
        if not text.strip():
            raise InputError("input file is empty")
        return InputPayload(
            text=text,
            input_format=suffix,
            source=str(input_path),
        )
    if raw_text is not None:
        if "raw_text" not in SUPPORTED_INPUT_FORMATS:
            raise InputError("raw text input is not supported")
        cleaned = _clean_input_text(raw_text)
        if not cleaned.strip():
            raise InputError("raw input text is empty")
        return InputPayload(text=cleaned, input_format="raw_text", source="inline")
    raise InputError("either input_path or raw_text must be provided")


def _clean_input_text(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = normalized.replace("\u3000", " ")
    normalized = _ZERO_WIDTH_RE.sub("", normalized)
    return normalized
