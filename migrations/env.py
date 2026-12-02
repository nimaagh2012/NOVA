from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import make_url

from nova.infrastructure.configuration.settings import get_settings
from nova.infrastructure.database.base import Base
from nova.infrastructure.database.engine import DatabaseEngine
from nova.infrastructure.database.models import Conversation as _Conversation  # noqa: F401  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_database_url():
    """Retrieve the database URL from secure application settings."""
    secret_url = get_settings().database_url

    if secret_url is None:
        raise RuntimeError(
            "Database URL is not configured. "
            "Set NOVA_DATABASE_URL before running migrations."
        )

    return make_url(secret_url.get_secret_value())


def run_migrations_offline() -> None:
    """Run migrations without creating a database connection."""
    url = get_database_url()

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations using the NOVA database engine."""
    database = DatabaseEngine()

    try:
        with database.engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
            )

            with context.begin_transaction():
                context.run_migrations()
    finally:
        database.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
