import os
from pathlib import Path
from typing import Optional


def load_env_file(env_path: Optional[Path] = None) -> None:
    """Load key=value pairs from a .env file into os.environ if not already set.

    This avoids requiring external dependencies. Values wrapped in single or
    double quotes are unwrapped. Lines starting with # or without '=' are ignored.
    """
    if env_path is None:
        # Project root assumed to be one level up from this file's directory
        env_path = Path(__file__).resolve().parent.parent / ".env"

    if not env_path.exists():
        return

    with env_path.open("r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


# Attempt to load variables from a .env file before reading environment
load_env_file()


class Settings:
    def __init__(self) -> None:
        # Expose GEMINIAPI from environment
        self.GEMINIAPI: str = os.getenv("GEMINIAPI", "")


# Convenient singleton instance for imports: from config.settings import settings
settings = Settings()

__all__ = ["Settings", "settings"]
