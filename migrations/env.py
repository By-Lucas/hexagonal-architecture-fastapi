"""Ambiente do Alembic.

Carrega a URL síncrona a partir das ``Settings`` e usa o ``metadata`` único de
``Base`` (com todos os modelos importados) para autogerar e aplicar migrations.
"""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config.settings import get_settings
from app.shared.infrastructure.postgres_base import Base, import_all_models

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Garante que todos os modelos estão registrados no metadata.
import_all_models()
target_metadata = Base.metadata

settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.postgres_sync_dsn)


def run_migrations_offline() -> None:
    context.configure(
        url=settings.postgres_sync_dsn,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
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
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
