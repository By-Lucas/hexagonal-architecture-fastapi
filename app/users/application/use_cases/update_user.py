"""Caso de uso: atualizar dados editáveis do usuário."""

from __future__ import annotations

from app.users.application.dto.commands import UpdateUserCommand
from app.users.application.dto.results import UserResult
from app.users.application.ports.input.user_use_cases import UpdateUserInputPort
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.exceptions import EmailAlreadyExistsError, UserNotFoundError
from app.users.domain.value_objects.email import Email


class UpdateUserUseCase(UpdateUserInputPort):
    def __init__(self, user_repository: UserRepositoryPort) -> None:
        self._users = user_repository

    async def execute(self, command: UpdateUserCommand) -> UserResult:
        user = await self._users.get_by_id(command.user_id)
        if user is None:
            raise UserNotFoundError(str(command.user_id))

        if command.email is not None:
            normalized = str(Email(command.email))
            if normalized != str(user.email):
                existing = await self._users.get_by_email(normalized)
                if existing is not None and existing.id != user.id:
                    raise EmailAlreadyExistsError(normalized)
            # Regra de domínio aplicada pelo método da entidade.
            user.change_email(command.email)

        if command.full_name is not None:
            user.change_name(command.full_name)

        if command.phone is not None:
            user.change_phone(command.phone)

        updated = await self._users.update(user)
        return UserResult.from_entity(updated)
