from enum import StrEnum
from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[4]


class InternetMode(StrEnum):
    FULLY_OFFLINE = "fully_offline"
    PER_REQUEST = "per_request"
    RESTRICTED = "restricted"
    TIME_LIMITED = "time_limited"


class SupportedLanguage(StrEnum):
    PERSIAN = "fa"
    ENGLISH = "en"
    FRENCH = "fr"
    SPANISH = "es"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        validate_default=True,
    )

    app_name: str = "NOVA"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False

    data_directory: Path = Field(
        default=PROJECT_ROOT / "data",
        validation_alias="NOVA_DATA_DIRECTORY",
    )

    database_url: SecretStr | None = Field(
        default=None,
        validation_alias="NOVA_DATABASE_URL",
    )

    log_level: str = "INFO"
    internet_mode: InternetMode = InternetMode.PER_REQUEST
    default_language: SupportedLanguage = SupportedLanguage.PERSIAN

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        allowed_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        normalized = value.upper()

        if normalized not in allowed_levels:
            raise ValueError(
                f"Invalid log level: {value}. "
                f"Allowed values: {', '.join(sorted(allowed_levels))}"
            )

        return normalized


@lru_cache
def get_settings() -> Settings:
    return Settings()
