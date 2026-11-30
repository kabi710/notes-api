import os


class ConfigError(RuntimeError):
    """Raised when required configuration is missing."""


def load_config():
    password = os.environ.get("DB_PASSWORD")
    if not password:
        raise ConfigError("DB_PASSWORD environment variable is required")

    return {
        "DB_HOST": os.environ.get("DB_HOST", "localhost"),
        "DB_PORT": int(os.environ.get("DB_PORT", "5432")),
        "DB_NAME": os.environ.get("DB_NAME", "notes"),
        "DB_USER": os.environ.get("DB_USER", "notes_user"),
        "DB_PASSWORD": password,
    }
