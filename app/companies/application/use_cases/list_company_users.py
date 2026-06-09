"""Caso de uso: listar usuários de uma empresa.

Cruza dois contextos: valida a empresa pela porta de empresas e busca os
usuários pela porta de usuários. Demonstra orquestração de múltiplos
repositórios em um caso de uso.
"""

from __future__ import annotations

from uuid import UUID

from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.exceptions import CompanyNotFoundError
from app.shared.application.pagination import Page, PageRequest
from app.users.application.dto.results import UserResult
from app.users.application.ports.output.user_repository import UserRepositoryPort


class ListCompanyUsersUseCase:
    def __init__(
        self,
        company_repository: CompanyRepositoryPort,
        user_repository: UserRepositoryPort,
    ) -> None:
        self._companies = company_repository
        self._users = user_repository

    async def execute(self, company_id: UUID, page: PageRequest) -> Page[UserResult]:
        company = await self._companies.get_by_id(company_id)
        if company is None:
            raise CompanyNotFoundError(str(company_id))

        result = await self._users.list_by_company(company_id, page)
        return Page(
            items=[UserResult.from_entity(u) for u in result.items],
            offset=result.offset,
            limit=result.limit,
            total=result.total,
        )
