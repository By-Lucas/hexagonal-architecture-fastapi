"""Adaptador de saída em memória para usuários.

Implementa ``UserRepositoryPort`` usando um dicionário. Não depende de banco
nenhum — é ideal para testes unitários e para demonstrar que o caso de uso
funciona com qualquer implementação do contrato.
"""

from __future__ import annotations

from uuid import UUID

from app.shared.application.pagination import Page, PageRequest
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.entities.user import User


class InMemoryUserRepository(UserRepositoryPort):
    def __init__(self) -> None:
        self._storage: dict[UUID, User] = {}

    async def save(self, user: User) -> User:
        self._storage[user.id] = user
        return user

    async def get_by_id(self, user_id: UUID) -> User | None:
        return self._storage.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        target = email.lower()
        return next((u for u in self._storage.values() if str(u.email) == target), None)

    async def get_by_cpf(self, cpf: str) -> User | None:
        return next((u for u in self._storage.values() if str(u.cpf) == cpf), None)

    async def list(self, page: PageRequest) -> Page[User]:
        items = sorted(self._storage.values(), key=lambda u: u.created_at)
        window = items[page.offset : page.offset + page.limit]
        return Page(items=window, offset=page.offset, limit=page.limit, total=len(items))

    async def list_by_company(self, company_id: UUID, page: PageRequest) -> Page[User]:
        items = sorted(
            (u for u in self._storage.values() if u.company_id == company_id),
            key=lambda u: u.created_at,
        )
        window = items[page.offset : page.offset + page.limit]
        return Page(items=window, offset=page.offset, limit=page.limit, total=len(items))

    async def update(self, user: User) -> User:
        self._storage[user.id] = user
        return user

    async def delete(self, user_id: UUID) -> None:
        self._storage.pop(user_id, None)

    async def exists_by_email(self, email: str) -> bool:
        return await self.get_by_email(email) is not None

    async def exists_by_cpf(self, cpf: str) -> bool:
        return await self.get_by_cpf(cpf) is not None
