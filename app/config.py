"""Application settings.

Values come from environment variables, optionally loaded from a `.env` file in
the project root. No third-party dependency is required.
"""
import os
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Load KEY=VALUE pairs from a .env file without overriding real environment variables."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv(BASE_DIR / ".env")


def _str(name: str, default: str) -> str:
    return os.environ.get(name, default)


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


def _bool(name: str, default: bool) -> bool:
    return os.environ.get(name, str(default)).strip().lower() in ("true", "1", "yes", "on")


class Settings:
    def __init__(self) -> None:
        self.APP_NAME: str = _str("APP_NAME", "LexiGuard AI")
        self.APP_VERSION: str = "1.1.0"
        self.ENVIRONMENT: str = _str("ENVIRONMENT", "development")
        self.DEBUG: bool = _bool("DEBUG", True)

        self.HOST: str = _str("HOST", "0.0.0.0")
        self.PORT: int = _int("PORT", 8000)

        # LLM provider: "local" (offline, default), "gemini", "openai" or "ollama"
        self.LLM_PROVIDER: str = _str("LLM_PROVIDER", "local")
        self.GEMINI_API_KEY: str = _str("GEMINI_API_KEY", "")
        self.OPENAI_API_KEY: str = _str("OPENAI_API_KEY", "")
        self.OLLAMA_BASE_URL: str = _str("OLLAMA_BASE_URL", "http://localhost:11434")
        self.OLLAMA_MODEL: str = _str("OLLAMA_MODEL", "llama3")

        self.DATA_DIR: Path = BASE_DIR / "app" / "data"
        self.STATUTES_FILE: Path = self.DATA_DIR / "legal_statutes.json"
        self.TEMPLATES_FILE: Path = self.DATA_DIR / "templates.json"
        self.SAMPLES_DIR: Path = self.DATA_DIR / "samples"

        # Input limits
        self.MAX_CONTRACT_CHARS: int = _int("MAX_CONTRACT_CHARS", 200_000)
        self.MAX_UPLOAD_BYTES: int = _int("MAX_UPLOAD_BYTES", 2_000_000)

        self.CORS_ORIGINS: List[str] = [
            o.strip() for o in _str("CORS_ORIGINS", "*").split(",") if o.strip()
        ]


settings = Settings()
