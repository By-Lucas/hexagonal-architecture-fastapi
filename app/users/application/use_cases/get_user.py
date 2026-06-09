"""Caso de uso: consultar usuário por ID ou por e-mail."""

from __future__ import annotations

from uuid import UUID

from app.users.application.dto.results import UserResult
from app.users.application.ports.input.user_use_cases import GetUserInputPort
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.exceptions import UserNotFoundError
from app.users.domain.value_objects.email import Email


class GetUserUseCase(GetUserInputPort):
    def __init__(self, user_repository: UserRepositoryPort) -> None:
        self._users = user_repository

    async def by_id(self, user_id: UUID) -> UserResult:
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(str(user_id))
        return UserResult.from_entity(user)

    async def by_email(self, email: str) -> UserResult:
        normalized = str(Email(email))
        user = await self._users.get_by_email(normalized)
        if user is None:
            raise UserNotFoundError(normalized)
        return UserResult.from_entity(user)
