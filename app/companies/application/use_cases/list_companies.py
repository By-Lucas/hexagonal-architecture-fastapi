"""Caso de uso: listar empresas de forma paginada."""

from __future__ import annotations

from app.companies.application.dto.results import CompanyResult
from app.companies.application.ports.input.company_use_cases import ListCompaniesInputPort
from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.shared.application.pagination import Page, PageRequest


class ListCompaniesUseCase(ListCompaniesInputPort):
    def __init__(self, company_repository: CompanyRepositoryPort) -> None:
        self._companies = company_repository

    async def execute(self, page: PageRequest) -> Page[CompanyResult]:
        result = await self._companies.list(page)
        return Page(
            items=[CompanyResult.from_entity(c) for c in result.items],
            offset=result.offset,
            limit=result.limit,
            total=result.total,
        )
