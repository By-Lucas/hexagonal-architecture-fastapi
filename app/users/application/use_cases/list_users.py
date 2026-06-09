"""Caso de uso: listar usuários de forma paginada."""

from __future__ import annotations

from app.shared.application.pagination import Page, PageRequest
from app.users.application.dto.results import UserResult
from app.users.application.ports.input.user_use_cases import ListUsersInputPort
from app.users.application.ports.output.user_repository import UserRepositoryPort


class ListUsersUseCase(ListUsersInputPort):
    def __init__(self, user_repository: UserRepositoryPort) -> None:
        self._users = user_repository

    async def execute(self, page: PageRequest) -> Page[UserResult]:
        result = await self._users.list(page)
        return Page(
            items=[UserResult.from_entity(u) for u in result.items],
            offset=result.offset,
            limit=result.limit,
            total=result.total,
        )
