"""Runtime wiring."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from citation_skill.errors import CitationSkillError, InputError
from citation_skill.logging import configure_logging
from citation_skill.pipeline import process_references
from citation_skill.providers.registry import ProviderRegistry, build_default_registry
from citation_skill.settings import Settings, load_settings


@dataclass(slots=True)
class Runtime:
    settings: Settings
    registry: ProviderRegistry


def build_runtime(settings_path: str | None = None) -> Runtime:
    settings = load_settings(settings_path)
    configure_logging(settings.app.log_level)
    registry = build_default_registry(settings)
    return Runtime(settings=settings, registry=registry)


def run_process(
    input_path: Path,
    out_dir: Path,
    *,
    settings_path: str | None = None,
    provider_names: set[str] | None = None,
    max_candidates: int | None = None,
    debug: bool = False,
) -> list:
    runtime = build_runtime(settings_path)
    if max_candidates is None:
        max_candidates = runtime.settings.app.max_candidates_per_provider
    if max_candidates <= 0:
        raise InputError("--max-candidates must be greater than 0")
    return process_references(
        input_path,
        out_dir,
        runtime.registry,
        enabled_provider_names=provider_names,
        max_candidates=max_candidates,
        debug=debug,
    )
