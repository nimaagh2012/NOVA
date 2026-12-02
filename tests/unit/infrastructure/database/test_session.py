from sqlalchemy import text
from sqlalchemy.orm import Session

from nova.infrastructure.database.engine import DatabaseEngine
from nova.infrastructure.database.session import DatabaseSessionManager


def test_session_factory_is_cached() -> None:
    database = DatabaseEngine("sqlite:///:memory:")
    manager = DatabaseSessionManager(database)

    first_factory = manager.session_factory
    second_factory = manager.session_factory

    assert first_factory is second_factory

    database.dispose()


def test_session_executes_query_successfully() -> None:
    database = DatabaseEngine("sqlite:///:memory:")
    manager = DatabaseSessionManager(database)

    with manager.session() as session:
        assert isinstance(session, Session)

        result = session.execute(text("SELECT 1")).scalar_one()

    assert result == 1

    database.dispose()


def test_session_is_closed_after_context_exit() -> None:
    database = DatabaseEngine("sqlite:///:memory:")
    manager = DatabaseSessionManager(database)

    with manager.session() as session:
        session.execute(text("SELECT 1"))

    assert session.get_transaction() is None

    database.dispose()


def test_session_factory_configuration() -> None:
    database = DatabaseEngine("sqlite:///:memory:")
    manager = DatabaseSessionManager(database)

    factory = manager.session_factory

    assert factory.kw["autoflush"] is False
    assert factory.kw["expire_on_commit"] is False

    database.dispose()
