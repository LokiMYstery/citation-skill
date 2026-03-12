"""ID helpers."""

from __future__ import annotations

from uuid import uuid4


def new_record_id() -> str:
    return str(uuid4())

