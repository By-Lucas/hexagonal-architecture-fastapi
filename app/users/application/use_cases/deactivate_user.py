"""Caso de uso: desativar usuário."""

from __future__ import annotations

from uuid import UUID

from app.users.application.dto.results import UserResult
from app.users.application.ports.input.user_use_cases import DeactivateUserInputPort
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.exceptions import UserNotFoundError


class DeactivateUserUseCase(DeactivateUserInputPort):
    def __init__(self, user_repository: UserRepositoryPort) -> None:
        self._users = user_repository

    async def execute(self, user_id: UUID) -> UserResult:
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(str(user_id))
        user.deactivate()
        updated = await self._users.update(user)
        return UserResult.from_entity(updated)
