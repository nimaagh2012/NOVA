from functools import cached_property

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import make_url

from nova.infrastructure.configuration.settings import get_settings


class DatabaseEngine:
    """Manages the SQLAlchemy engine lifecycle."""

    def __init__(self, database_url: str | None = None) -> None:
        self._database_url = database_url

    @cached_property
    def engine(self) -> Engine:
        database_url = self._database_url

        if database_url is None:
            secret_url = get_settings().database_url

            if secret_url is None:
                raise RuntimeError(
                    "Database URL is not configured. "
                    "Set NOVA_DATABASE_URL before accessing the database."
                )

            database_url = secret_url.get_secret_value()

        url = make_url(database_url)
        connect_args: dict[str, object] = {}

        if url.get_backend_name() == "sqlite":
            connect_args["check_same_thread"] = False

        return create_engine(
            url,
            connect_args=connect_args,
            pool_pre_ping=True,
        )

    def dispose(self) -> None:
        """Close all connections and release the engine resources."""
        if "engine" in self.__dict__:
            self.engine.dispose()
            del self.engine
