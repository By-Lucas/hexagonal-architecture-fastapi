"""Caso de uso: excluir empresa."""

from __future__ import annotations

from uuid import UUID

from app.companies.application.ports.input.company_use_cases import DeleteCompanyInputPort
from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.exceptions import CompanyNotFoundError


class DeleteCompanyUseCase(DeleteCompanyInputPort):
    def __init__(self, company_repository: CompanyRepositoryPort) -> None:
        self._companies = company_repository

    async def execute(self, company_id: UUID) -> None:
        company = await self._companies.get_by_id(company_id)
        if company is None:
            raise CompanyNotFoundError(str(company_id))
        await self._companies.delete(company_id)
