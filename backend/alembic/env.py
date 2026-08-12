"""
CASHFLOW OS - Alembic Environment

Wires Alembic to the application's own configuration and declarative
metadata instead of a static URL in alembic.ini, so migrations always
run against whatever DATABASE_URL the app itself would use, and
`--autogenerate` always diffs against every model in app/models/.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
from app.database.base import Base

# Import the models package (not individual model modules) so every
# model class registers itself on Base.metadata before autogenerate
# runs. See app/models/__init__.py for why this matters.
import app.models  # noqa: F401  (populates Base.metadata as a side effect)

# Alembic Config object, giving access to values within alembic.ini.
config = context.config

# Inject the real database URL from application settings, overriding
# whatever (empty) value is in alembic.ini. This keeps credentials out
# of alembic.ini and guarantees migrations target the same database
# the running application does.
config.set_main_option("sqlalchemy.url", str(settings.DATABASE_URL))

# Interpret the config file for Python logging, unless it's missing
# (e.g. when Alembic is invoked from an environment without it wired up).
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# The metadata object Alembic diffs the database against for
# `--autogenerate`. Must reflect every model, hence the `import
# app.models` above rather than just `from app.database.base import Base`.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode.

    Configures the context with just a URL and not an Engine, so a
    DBAPI is not even required. Calls to context.execute() emit the
    given string to the script output -- used for `alembic upgrade
    head --sql` style generation of raw SQL without a live connection.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Run migrations in 'online' mode.

    Creates an Engine and associates a connection with the migration
    context, comparing column types and server defaults (not just
    table/column presence) so autogenerate catches more than additions.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()