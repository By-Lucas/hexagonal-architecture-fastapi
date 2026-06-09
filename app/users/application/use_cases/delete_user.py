"""Caso de uso: excluir usuário."""

from __future__ import annotations

from uuid import UUID

from app.users.application.ports.input.user_use_cases import DeleteUserInputPort
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.exceptions import UserNotFoundError


class DeleteUserUseCase(DeleteUserInputPort):
    def __init__(self, user_repository: UserRepositoryPort) -> None:
        self._users = user_repository

    async def execute(self, user_id: UUID) -> None:
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(str(user_id))
        await self._users.delete(user_id)
