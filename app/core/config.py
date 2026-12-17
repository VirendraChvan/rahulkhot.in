"""Application configuration loaded from environment variables and optional .env."""

from functools import lru_cache
import os
from pathlib import Path
from typing import Any, Optional

from dotenv import dotenv_values
from pydantic import BaseModel, field_validator

BASE_DIR = Path(__file__).resolve().parent.parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"


class Settings(BaseModel):
    """Typed application settings for local development and Render deployment."""

    # Site identity & URLs
    app_name: str = "Rahul Khot"
    site_domain: str = "rahulkhot.in"
    site_url: str = "https://rahulkhot.in"
    environment: str = "production"
    debug: bool = False
    allow_indexing: bool = True
    asset_version: str = "1.0.0"

    # Coming Soon page copy (configurable without touching templates)
    page_title: str = "Rahul Khot — Coming Soon"
    meta_description: str = (
        "The personal website of Rahul Khot is currently under development "
        "and will launch soon at rahulkhot.in."
    )
    coming_soon_headline: str = "Coming Soon"
    coming_soon_description: str = (
        "This personal website is currently being designed and built. "
        "Please check back soon for the full launch."
    )
    status_label: str = "Under Construction"

    # Optional contact and social configuration (left empty unless configured)
    contact_email: Optional[str] = None
    contact_label: str = "Get in touch"
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    x_url: Optional[str] = None

    @field_validator("site_url", mode="before")
    @classmethod
    def normalize_site_url(cls, value: Any) -> str:
        """Ensure canonical base URL has no trailing slash."""
        if not value:
            return "https://rahulkhot.in"
        return str(value).strip().rstrip("/")

    @field_validator(
        "contact_email",
        "github_url",
        "linkedin_url",
        "x_url",
        mode="before",
    )
    @classmethod
    def blank_str_to_none(cls, value: Any) -> Optional[str]:
        """Treat blank environment strings as unset."""
        if value is None:
            return None
        cleaned = str(value).strip()
        return cleaned if cleaned else None

    @property
    def is_production(self) -> bool:
        """Return True when running in production mode."""
        return self.environment.lower() == "production" and not self.debug

    @classmethod
    def from_env(
        cls,
        env_file: Optional[Path] = BASE_DIR / ".env",
        **overrides: Any,
    ) -> "Settings":
        """Build settings from .env file (if present), process env, and overrides."""
        raw_values: dict[str, Any] = {}

        if env_file is not None and env_file.is_file():
            for key, val in dotenv_values(env_file).items():
                if val is not None:
                    raw_values[key.lower()] = val

        for field_name in cls.model_fields:
            env_val = os.getenv(field_name.upper())
            if env_val is None:
                env_val = os.getenv(field_name)
            if env_val is not None:
                raw_values[field_name] = env_val

        raw_values.update(overrides)
        return cls.model_validate(raw_values)


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings.from_env()
