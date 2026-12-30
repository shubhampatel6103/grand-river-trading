class TraderError(Exception):
    """Base class for application errors."""


class ConfigurationError(TraderError):
    """Configuration is missing or invalid."""
