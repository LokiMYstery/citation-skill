"""Project-wide constants."""

DEFAULT_MAX_CANDIDATES = 3
DEFAULT_SETTINGS_FILE = "settings.local.toml"
SUPPORTED_INPUT_FORMATS = {"raw_text", "txt", "md"}
VERIFICATION_FEATURES = (
    "title_similarity",
    "author_overlap",
    "year_consistency",
    "venue_similarity",
    "identifier_match",
    "source_agreement_bonus",
)
