import pytest
from sqlalchemy import text

from nova.infrastructure.database.engine import DatabaseEngine


def test_engine_is_created_lazily() -> None:
    database = DatabaseEngine("sqlite:///:memory:")

    assert "engine" not in database.__dict__


def test_sqlite_engine_connects_successfully() -> None:
    database = DatabaseEngine("sqlite:///:memory:")

    with database.engine.connect() as connection:
        result = connection.execute(text("SELECT 1")).scalar_one()

    assert result == 1

    database.dispose()


def test_missing_database_url_raises_error(monkeypatch: pytest.MonkeyPatch) -> None:
    from nova.infrastructure.configuration.settings import Settings, get_settings
    from nova.infrastructure.database import engine as database_engine_module

    get_settings.cache_clear()
    monkeypatch.delenv("NOVA_DATABASE_URL", raising=False)
    monkeypatch.setattr(
        database_engine_module,
        "get_settings",
        lambda: Settings(_env_file=None),
    )

    database = DatabaseEngine()

    with pytest.raises(RuntimeError, match="Database URL is not configured"):
        _ = database.engine

    get_settings.cache_clear()


def test_dispose_allows_engine_to_be_recreated() -> None:
    database = DatabaseEngine("sqlite:///:memory:")

    first_engine = database.engine
    database.dispose()

    second_engine = database.engine

    assert second_engine is not first_engine

    database.dispose()
