"""Casos de uso de associação usuário<->empresa.

Regra de negócio chave: um usuário só pode ser associado a uma empresa que
exista e esteja ativa. Empresa inativa não recebe novos usuários.
"""

from __future__ import annotations

from uuid import UUID

from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.exceptions import CompanyNotFoundError, InactiveCompanyError
from app.users.application.dto.results import UserResult
from app.users.application.ports.input.user_use_cases import (
    AssignUserToCompanyInputPort,
    RemoveUserFromCompanyInputPort,
)
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.exceptions import UserNotFoundError


class AssignUserToCompanyUseCase(AssignUserToCompanyInputPort):
    def __init__(
        self,
        user_repository: UserRepositoryPort,
        company_repository: CompanyRepositoryPort,
    ) -> None:
        self._users = user_repository
        self._companies = company_repository

    async def execute(self, user_id: UUID, company_id: UUID) -> UserResult:
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(str(user_id))

        company = await self._companies.get_by_id(company_id)
        if company is None:
            raise CompanyNotFoundError(str(company_id))
        if not company.is_active:
            raise InactiveCompanyError()

        # Regra de domínio: a entidade impede associação se o usuário estiver inativo.
        user.assign_company(company_id)
        updated = await self._users.update(user)
        return UserResult.from_entity(updated)


class RemoveUserFromCompanyUseCase(RemoveUserFromCompanyInputPort):
    def __init__(self, user_repository: UserRepositoryPort) -> None:
        self._users = user_repository

    async def execute(self, user_id: UUID) -> UserResult:
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(str(user_id))
        user.remove_company()
        updated = await self._users.update(user)
        return UserResult.from_entity(updated)
