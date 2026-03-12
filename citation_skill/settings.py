"""Settings loading."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import tomllib
from pydantic import BaseModel, Field

from citation_skill.constants import DEFAULT_MAX_CANDIDATES, DEFAULT_SETTINGS_FILE
from citation_skill.errors import SettingsError


class AppSettings(BaseModel):
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    enable_cache: bool = True
    cache_dir: str = ".cache"
    max_candidates_per_provider: int = DEFAULT_MAX_CANDIDATES


class ProviderSettings(BaseModel):
    enabled: bool = True
    api_key: str = ""
    base_url: str
    mailto: str | None = None
    requires_api_key: bool = False


class ProvidersSettings(BaseModel):
    openalex: ProviderSettings = Field(
        default_factory=lambda: ProviderSettings(base_url="https://api.openalex.org")
    )
    crossref: ProviderSettings = Field(
        default_factory=lambda: ProviderSettings(base_url="https://api.crossref.org")
    )
    semantic_scholar: ProviderSettings = Field(
        default_factory=lambda: ProviderSettings(
            base_url="https://api.semanticscholar.org/graph/v1",
            requires_api_key=False,
        )
    )
    pubmed: ProviderSettings = Field(
        default_factory=lambda: ProviderSettings(base_url="https://eutils.ncbi.nlm.nih.gov/entrez/eutils")
    )
    arxiv: ProviderSettings = Field(
        default_factory=lambda: ProviderSettings(base_url="http://export.arxiv.org/api")
    )


class NetworkSettings(BaseModel):
    timeout_seconds: float = 12.0
    max_retries: int = 2
    retry_backoff_seconds: float = 1.0


class Settings(BaseModel):
    app: AppSettings = Field(default_factory=AppSettings)
    providers: ProvidersSettings = Field(default_factory=ProvidersSettings)
    network: NetworkSettings = Field(default_factory=NetworkSettings)


def load_settings(path: str | Path | None = None) -> Settings:
    """Load settings from TOML, falling back to defaults if no file exists."""
    explicit_path = path is not None
    if path is None:
        path = Path(DEFAULT_SETTINGS_FILE)
    else:
        path = Path(path)
    if not path.exists():
        if explicit_path:
            raise SettingsError(f"settings file not found: {path}")
        return Settings()
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return Settings.model_validate(data)
