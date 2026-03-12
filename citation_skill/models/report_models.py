"""Report placeholders for later phases."""

from __future__ import annotations

from pydantic import BaseModel, Field


class StatusCount(BaseModel):
    verified: int = 0
    likely_real: int = 0
    uncertain: int = 0
    unverified: int = 0
    likely_fake_or_invalid: int = 0


class ProcessingReport(BaseModel):
    total_input_references: int = 0
    successfully_processed: int = 0
    statuses: StatusCount = Field(default_factory=StatusCount)
    missing_fields: dict[str, int] = Field(default_factory=dict)
    source_hits: dict[str, int] = Field(default_factory=dict)
    conflict_counts: dict[str, int] = Field(default_factory=dict)
    exported_files: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)

