"""Gerência de conexões com PostgreSQL e MongoDB.

As importações de SQLAlchemy e Motor são feitas *dentro* das funções, de forma
preguiçosa. Assim, rodar a aplicação em modo ``memory`` (ou os testes unitários)
não exige ter ``sqlalchemy``/``asyncpg``/``motor`` instalados. Esse é o único
lugar do projeto que conhece a tecnologia de cada banco.

Os tipos retornados são anotados como ``Any`` propositalmente para evitar
importar as bibliotecas no nível do módulo.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from app.config.settings import Settings

if TYPE_CHECKING:  # pragma: no cover - apenas para checagem de tipos
    from sqlalchemy.ext.asyncio import AsyncEngine


class PostgresConnection:
    """Encapsula o engine assíncrono e a fábrica de sessões do SQLAlchemy."""

    def __init__(self, settings: Settings) -> None:
        from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

        self._engine: AsyncEngine = create_async_engine(
            settings.postgres_dsn,
            echo=settings.postgres_echo,
            pool_pre_ping=True,
        )
        self._session_factory = async_sessionmaker(
            self._engine,
            expire_on_commit=False,
        )

    @property
    def engine(self) -> AsyncEngine:
        return self._engine

    def session_factory(self) -> Any:
        return self._session_factory

    async def ping(self) -> bool:
        """Verifica conectividade executando ``SELECT 1``."""
        from sqlalchemy import text

        async with self._engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True

    async def dispose(self) -> None:
        await self._engine.dispose()


class MongoConnection:
    """Encapsula o cliente assíncrono do MongoDB (Motor)."""

    def __init__(self, settings: Settings) -> None:
        from motor.motor_asyncio import AsyncIOMotorClient

        self._client: Any = AsyncIOMotorClient(settings.mongodb_uri, uuidRepresentation="standard")
        self._database = self._client[settings.mongodb_database]

    @property
    def database(self) -> Any:
        return self._database

    async def ping(self) -> bool:
        """Verifica conectividade com o comando ``ping``."""
        await self._client.admin.command("ping")
        return True

    async def dispose(self) -> None:
        self._client.close()
