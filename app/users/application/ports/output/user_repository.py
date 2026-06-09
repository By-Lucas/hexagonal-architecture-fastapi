"""Porta de SAÍDA do contexto de usuários: contrato de persistência.

Esta é uma *porta* da Arquitetura Hexagonal. Ela define **o que** precisa ser
feito (salvar, buscar, listar...) sem dizer **como**. Os adaptadores de saída
(PostgreSQL, MongoDB, memória) implementam este contrato.

Observe que este arquivo importa apenas a entidade de domínio ``User`` e tipos
da biblioteca padrão. Nada de SQLAlchemy, Motor ou Pydantic — é assim que o
núcleo permanece independente de tecnologia.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from app.shared.application.pagination import Page, PageRequest
from app.users.domain.entities.user import User


class UserRepositoryPort(ABC):
    """Contrato de persistência para a entidade ``User``."""

    @abstractmethod
    async def save(self, user: User) -> User:
        """Persiste um novo usuário e o retorna."""

    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None:
        """Busca um usuário pelo identificador, ou ``None``."""

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Busca um usuário pelo e-mail normalizado, ou ``None``."""

    @abstractmethod
    async def get_by_cpf(self, cpf: str) -> User | None:
        """Busca um usuário pelo CPF normalizado, ou ``None``."""

    @abstractmethod
    async def list(self, page: PageRequest) -> Page[User]:
        """Lista usuários de forma paginada."""

    @abstractmethod
    async def list_by_company(self, company_id: UUID, page: PageRequest) -> Page[User]:
        """Lista usuários associados a uma empresa."""

    @abstractmethod
    async def update(self, user: User) -> User:
        """Atualiza um usuário existente e o retorna."""

    @abstractmethod
    async def delete(self, user_id: UUID) -> None:
        """Remove um usuário pelo identificador."""

    @abstractmethod
    async def exists_by_email(self, email: str) -> bool:
        """Indica se já existe usuário com o e-mail informado."""

    @abstractmethod
    async def exists_by_cpf(self, cpf: str) -> bool:
        """Indica se já existe usuário com o CPF informado."""
