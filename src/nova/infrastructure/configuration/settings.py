from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "NOVA"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False

    data_directory: Path = Field(
        default=PROJECT_ROOT / "data",
        validation_alias="NOVA_DATA_DIRECTORY",
    )

    log_level: str = "INFO"
    internet_mode: str = "per_request"
    default_language: str = "fa"


@lru_cache
def get_settings() -> Settings:
    return Settings()
