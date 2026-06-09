"""Teste de integração do adaptador MongoDB.

Só roda se ``RUN_DB_TESTS=1``, ``motor`` instalado e MongoDB acessível.
Demonstra que o MESMO contrato (porta) funciona com outra tecnologia.
"""

from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.integration

if os.getenv("RUN_DB_TESTS") != "1":
    pytest.skip("RUN_DB_TESTS!=1: pulando testes de MongoDB.", allow_module_level=True)

pytest.importorskip("motor")


@pytest.fixture
async def database():  # type: ignore[no-untyped-def]
    from motor.motor_asyncio import AsyncIOMotorClient

    from app.config.settings import get_settings

    get_settings.cache_clear()
    settings = get_settings()
    client = AsyncIOMotorClient(settings.mongodb_uri, uuidRepresentation="standard")
    db = client[settings.mongodb_database]
    await db["users"].drop()
    yield db
    client.close()


async def test_save_and_get_user(database) -> None:  # type: ignore[no-untyped-def]
    from app.users.adapters.output.persistence.mongodb.repository import MongoUserRepository
    from app.users.domain.entities.user import User

    repo = MongoUserRepository(database)
    user = User.create(full_name="Lucas Silva", email="lucas@example.com", cpf="52998224725")
    await repo.save(user)

    found = await repo.get_by_id(user.id)
    assert found is not None
    assert str(found.email) == "lucas@example.com"
    assert await repo.exists_by_email("lucas@example.com") is True
