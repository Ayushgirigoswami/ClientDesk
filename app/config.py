from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    """Application configuration loaded from environment variables."""

    def __init__(self) -> None:
        self.app_name: str = os.getenv("APP_NAME", "ClientDesk")
        self.app_env: str = os.getenv("APP_ENV", "development").strip().lower()
        self.secret_key: str = os.getenv(
            "SECRET_KEY", "clientdesk-dev-secret-change-in-production-9f8a7b6c5d4e"
        )
        self.algorithm: str = "HS256"
        self.access_token_expire_minutes: int = int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "720")
        )
        self.enable_docs: bool = os.getenv("ENABLE_DOCS", "true").lower() == "true"

        raw_origins = os.getenv("CORS_ORIGINS", "*").strip()
        self.cors_origins: list[str] = [
            o.strip() for o in raw_origins.split(",") if o.strip()
        ] or ["*"]

        # Database: PostgreSQL (Neon / Docker / Render) or SQLite fallback for local quickstart
        raw_db_url = os.getenv("DATABASE_URL", "").strip().strip('"').strip("'")
        if raw_db_url.startswith("postgres://"):
            raw_db_url = "postgresql+psycopg2://" + raw_db_url[len("postgres://"):]
        elif raw_db_url.startswith("postgresql://"):
            raw_db_url = "postgresql+psycopg2://" + raw_db_url[len("postgresql://"):]
        self.database_url: str = raw_db_url or f"sqlite:///{(BASE_DIR / 'clientdesk.db').as_posix()}"

        # Groq AI
        self.groq_api_key: str = os.getenv("GROQ_API_KEY", "").strip()
        self.groq_model: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
        self.groq_timeout_seconds: float = float(
            os.getenv("GROQ_TIMEOUT_SECONDS", "15")
        )

        # Similarity & outage detection
        self.similarity_duplicate_threshold: float = float(
            os.getenv("SIMILARITY_DUPLICATE_THRESHOLD", "0.72")
        )
        self.similarity_related_threshold: float = float(
            os.getenv("SIMILARITY_RELATED_THRESHOLD", "0.40")
        )
        self.outage_min_tickets: int = int(os.getenv("OUTAGE_MIN_TICKETS", "2"))
        self.outage_window_hours: int = int(os.getenv("OUTAGE_WINDOW_HOURS", "24"))

        # Demo seed toggle
        self.auto_seed_demo_data: bool = (
            os.getenv("AUTO_SEED_DEMO_DATA", "true").lower() == "true"
        )

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def is_postgres(self) -> bool:
        return self.database_url.startswith("postgresql") or self.database_url.startswith("postgres")

    @property
    def is_neon(self) -> bool:
        return self.is_postgres and "neon.tech" in self.database_url.lower()

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def groq_configured(self) -> bool:
        return bool(self.groq_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
