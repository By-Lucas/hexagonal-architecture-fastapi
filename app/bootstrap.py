"""Composition Root (raiz de composição) da aplicação.

ESTE é o único lugar que decide *qual* adaptador concreto satisfaz cada porta,
com base em ``DATABASE_PROVIDER``. Os casos de uso jamais tomam essa decisão —
eles recebem as portas já resolvidas. Trocar de PostgreSQL para MongoDB é mudar
uma variável de ambiente; nenhum caso de uso muda.

O ``Container`` também gerencia o ciclo de vida das conexões e fornece um
"unit of work" por requisição: para PostgreSQL, abre uma sessão e faz commit ao
final; para MongoDB e memória, apenas entrega os repositórios.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any

from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.config.settings import DatabaseProvider, Settings
from app.shared.domain.exceptions import ConfigurationError
from app.users.application.ports.output.user_repository import UserRepositoryPort


@dataclass(slots=True)
class Repositories:
    """Conjunto de repositórios resolvidos para uma unidade de trabalho."""

    users: UserRepositoryPort
    companies: CompanyRepositoryPort


class Container:
    """Mantém configuração, conexões e a estratégia de resolução de repositórios."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.provider = settings.database_provider
        self._postgres: Any = None
        self._mongo: Any = None
        # Para o provedor em memória, os repositórios são singletons para que os
        # dados persistam entre requisições durante a execução do processo.
        self._memory_repos: Repositories | None = None

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------
    async def startup(self) -> None:
        """Inicializa a conexão do provedor selecionado."""
        if self.provider == DatabaseProvider.POSTGRES:
            from app.shared.infrastructure.database import PostgresConnection
            from app.shared.infrastructure.postgres_base import Base, import_all_models

            self._postgres = PostgresConnection(self.settings)
            # Conveniência didática: cria as tabelas caso não existam. Em
            # produção, prefira as migrations do Alembic (ver README).
            import_all_models()
            async with self._postgres.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

        elif self.provider == DatabaseProvider.MONGODB:
            from app.companies.adapters.output.persistence.mongodb import (
                documents as company_docs,
            )
            from app.shared.infrastructure.database import MongoConnection
            from app.users.adapters.output.persistence.mongodb import documents as user_docs

            self._mongo = MongoConnection(self.settings)
            await user_docs.ensure_indexes(self._mongo.database)
            await company_docs.ensure_indexes(self._mongo.database)

        elif self.provider == DatabaseProvider.MEMORY:
            from app.companies.adapters.output.persistence.memory.company_repository import (
                InMemoryCompanyRepository,
            )
            from app.users.adapters.output.persistence.memory.user_repository import (
                InMemoryUserRepository,
            )

            self._memory_repos = Repositories(
                users=InMemoryUserRepository(),
                companies=InMemoryCompanyRepository(),
            )
        else:  # pragma: no cover - defensivo
            raise ConfigurationError(
                f"Provedor de banco não suportado: {self.provider!r}.",
            )

    async def shutdown(self) -> None:
        if self._postgres is not None:
            await self._postgres.dispose()
        if self._mongo is not None:
            await self._mongo.dispose()

    async def check_health(self) -> bool:
        """Verifica a conectividade com o provedor configurado."""
        if self.provider == DatabaseProvider.POSTGRES and self._postgres is not None:
            return bool(await self._postgres.ping())
        if self.provider == DatabaseProvider.MONGODB and self._mongo is not None:
            return bool(await self._mongo.ping())
        return True  # memória está sempre pronta

    # ------------------------------------------------------------------
    # Unit of Work: resolve os repositórios por requisição
    # ------------------------------------------------------------------
    @asynccontextmanager
    async def repositories(self) -> AsyncIterator[Repositories]:
        """Fornece os repositórios e gerencia a transação quando aplicável."""
        if self.provider == DatabaseProvider.MEMORY:
            assert self._memory_repos is not None
            yield self._memory_repos
            return

        if self.provider == DatabaseProvider.MONGODB:
            from app.companies.adapters.output.persistence.mongodb.repository import (
                MongoCompanyRepository,
            )
            from app.users.adapters.output.persistence.mongodb.repository import (
                MongoUserRepository,
            )

            db = self._mongo.database
            yield Repositories(
                users=MongoUserRepository(db),
                companies=MongoCompanyRepository(db),
            )
            return

        # PostgreSQL: uma sessão + transação por unidade de trabalho.
        from app.companies.adapters.output.persistence.postgres.repository import (
            SQLAlchemyCompanyRepository,
        )
        from app.users.adapters.output.persistence.postgres.repository import (
            SQLAlchemyUserRepository,
        )

        session_factory = self._postgres.session_factory()
        async with session_factory() as session, session.begin():
            yield Repositories(
                users=SQLAlchemyUserRepository(session),
                companies=SQLAlchemyCompanyRepository(session),
            )
            # O commit acontece aqui, ao sair de ``session.begin()``.


def build_container(settings: Settings) -> Container:
    """Fábrica do container (facilita testes e substituição)."""
    return Container(settings)
