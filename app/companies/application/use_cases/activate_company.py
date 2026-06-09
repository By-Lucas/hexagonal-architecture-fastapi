"""Casos de uso: ativar e desativar empresa."""

from __future__ import annotations

from uuid import UUID

from app.companies.application.dto.results import CompanyResult
from app.companies.application.ports.input.company_use_cases import (
    ActivateCompanyInputPort,
    DeactivateCompanyInputPort,
)
from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.exceptions import CompanyNotFoundError


class ActivateCompanyUseCase(ActivateCompanyInputPort):
    def __init__(self, company_repository: CompanyRepositoryPort) -> None:
        self._companies = company_repository

    async def execute(self, company_id: UUID) -> CompanyResult:
        company = await self._companies.get_by_id(company_id)
        if company is None:
            raise CompanyNotFoundError(str(company_id))
        company.activate()
        updated = await self._companies.update(company)
        return CompanyResult.from_entity(updated)


class DeactivateCompanyUseCase(DeactivateCompanyInputPort):
    def __init__(self, company_repository: CompanyRepositoryPort) -> None:
        self._companies = company_repository

    async def execute(self, company_id: UUID) -> CompanyResult:
        company = await self._companies.get_by_id(company_id)
        if company is None:
            raise CompanyNotFoundError(str(company_id))
        company.deactivate()
        updated = await self._companies.update(company)
        return CompanyResult.from_entity(updated)
