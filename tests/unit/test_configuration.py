from pathlib import Path

from nova.infrastructure.configuration.settings import Settings, get_settings


def test_default_settings() -> None:
    settings = Settings()

    assert settings.app_name == "NOVA"
    assert settings.app_version == "0.1.0"
    assert settings.environment == "development"
    assert settings.debug is False
    assert settings.log_level == "INFO"
    assert settings.internet_mode == "per_request"
    assert settings.default_language == "fa"


def test_data_directory_is_a_path() -> None:
    settings = Settings()

    assert isinstance(settings.data_directory, Path)
    assert settings.data_directory.is_absolute()


def test_get_settings_returns_cached_instance() -> None:
    get_settings.cache_clear()

    first = get_settings()
    second = get_settings()

    assert first is second
