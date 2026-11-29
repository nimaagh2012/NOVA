from pathlib import Path

import pytest
from pydantic import ValidationError

from nova.infrastructure.configuration.settings import (
    InternetMode,
    Settings,
    SupportedLanguage,
    get_settings,
)


def test_default_settings() -> None:
    settings = Settings()

    assert settings.app_name == "NOVA"
    assert settings.app_version == "0.1.0"
    assert settings.environment == "development"
    assert settings.debug is False
    assert settings.log_level == "INFO"
    assert settings.internet_mode == InternetMode.PER_REQUEST
    assert settings.default_language == SupportedLanguage.PERSIAN


def test_data_directory_is_a_path() -> None:
    settings = Settings()

    assert isinstance(settings.data_directory, Path)
    assert settings.data_directory.is_absolute()


def test_get_settings_returns_cached_instance() -> None:
    get_settings.cache_clear()

    first = get_settings()
    second = get_settings()

    assert first is second


@pytest.mark.parametrize(
    "log_level",
    ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
)
def test_valid_log_levels(log_level: str) -> None:
    settings = Settings(log_level=log_level)

    assert settings.log_level == log_level


def test_log_level_is_normalized() -> None:
    settings = Settings(log_level="debug")

    assert settings.log_level == "DEBUG"


def test_invalid_log_level_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(log_level="INVALID")


@pytest.mark.parametrize(
    "internet_mode",
    [mode.value for mode in InternetMode],
)
def test_valid_internet_modes(internet_mode: str) -> None:
    settings = Settings(internet_mode=internet_mode)

    assert settings.internet_mode == internet_mode


def test_invalid_internet_mode_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(internet_mode="unrestricted")


@pytest.mark.parametrize(
    "language",
    [language.value for language in SupportedLanguage],
)
def test_supported_languages(language: str) -> None:
    settings = Settings(default_language=language)

    assert settings.default_language == language


def test_unsupported_language_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(default_language="de")
