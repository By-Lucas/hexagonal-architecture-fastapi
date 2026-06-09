"""Caso de uso: consultar empresa por ID ou por CNPJ."""

from __future__ import annotations

from uuid import UUID

from app.companies.application.dto.results import CompanyResult
from app.companies.application.ports.input.company_use_cases import GetCompanyInputPort
from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.exceptions import CompanyNotFoundError
from app.companies.domain.value_objects.cnpj import CNPJ


class GetCompanyUseCase(GetCompanyInputPort):
    def __init__(self, company_repository: CompanyRepositoryPort) -> None:
        self._companies = company_repository

    async def by_id(self, company_id: UUID) -> CompanyResult:
        company = await self._companies.get_by_id(company_id)
        if company is None:
            raise CompanyNotFoundError(str(company_id))
        return CompanyResult.from_entity(company)

    async def by_cnpj(self, cnpj: str) -> CompanyResult:
        normalized = str(CNPJ(cnpj))
        company = await self._companies.get_by_cnpj(normalized)
        if company is None:
            raise CompanyNotFoundError(normalized)
        return CompanyResult.from_entity(company)
