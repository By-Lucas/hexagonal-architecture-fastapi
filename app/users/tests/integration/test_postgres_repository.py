"""Teste de integração do adaptador PostgreSQL.

Só roda se ``RUN_DB_TESTS=1`` e as dependências (sqlalchemy/asyncpg) estiverem
instaladas e um PostgreSQL acessível. Caso contrário, é pulado — os testes
unitários já cobrem a lógica com o repositório em memória.
"""

from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.integration

if os.getenv("RUN_DB_TESTS") != "1":
    pytest.skip("RUN_DB_TESTS!=1: pulando testes de PostgreSQL.", allow_module_level=True)

sqlalchemy = pytest.importorskip("sqlalchemy")


@pytest.fixture
async def session():  # type: ignore[no-untyped-def]
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    from app.config.settings import get_settings
    from app.shared.infrastructure.postgres_base import Base, import_all_models

    get_settings.cache_clear()
    settings = get_settings()
    engine = create_async_engine(settings.postgres_dsn)
    import_all_models()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        yield session
    await engine.dispose()


async def test_save_and_get_user(session) -> None:  # type: ignore[no-untyped-def]
    from app.users.adapters.output.persistence.postgres.repository import (
        SQLAlchemyUserRepository,
    )
    from app.users.domain.entities.user import User

    repo = SQLAlchemyUserRepository(session)
    user = User.create(full_name="Lucas Silva", email="lucas@example.com", cpf="52998224725")
    saved = await repo.save(user)
    await session.commit()

    found = await repo.get_by_email("lucas@example.com")
    assert found is not None
    assert found.id == saved.id
    assert str(found.cpf) == "52998224725"
    assert await repo.exists_by_cpf("52998224725") is True
