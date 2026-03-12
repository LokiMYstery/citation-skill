"""Domain errors."""


class CitationSkillError(Exception):
    """Base package exception."""


class SettingsError(CitationSkillError):
    """Raised when settings cannot be loaded."""


class ProviderError(CitationSkillError):
    """Raised for provider-specific failures."""


class InputError(CitationSkillError):
    """Raised for invalid or unusable input."""


class OutputError(CitationSkillError):
    """Raised when outputs cannot be written."""
