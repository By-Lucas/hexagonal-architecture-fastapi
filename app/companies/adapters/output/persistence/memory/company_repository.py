"""Adaptador de saída em memória para empresas (implementa a porta)."""

from __future__ import annotations

from uuid import UUID

from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.entities.company import Company
from app.shared.application.pagination import Page, PageRequest


class InMemoryCompanyRepository(CompanyRepositoryPort):
    def __init__(self) -> None:
        self._storage: dict[UUID, Company] = {}

    async def save(self, company: Company) -> Company:
        self._storage[company.id] = company
        return company

    async def get_by_id(self, company_id: UUID) -> Company | None:
        return self._storage.get(company_id)

    async def get_by_cnpj(self, cnpj: str) -> Company | None:
        return next((c for c in self._storage.values() if str(c.cnpj) == cnpj), None)

    async def list(self, page: PageRequest) -> Page[Company]:
        items = sorted(self._storage.values(), key=lambda c: c.created_at)
        window = items[page.offset : page.offset + page.limit]
        return Page(items=window, offset=page.offset, limit=page.limit, total=len(items))

    async def update(self, company: Company) -> Company:
        self._storage[company.id] = company
        return company

    async def delete(self, company_id: UUID) -> None:
        self._storage.pop(company_id, None)

    async def exists_by_cnpj(self, cnpj: str) -> bool:
        return await self.get_by_cnpj(cnpj) is not None
