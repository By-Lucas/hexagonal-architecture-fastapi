"""Adaptador de saída PostgreSQL para empresas (implementa a porta)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.companies.adapters.output.persistence.postgres.mapper import CompanyDomainMapper
from app.companies.adapters.output.persistence.postgres.models import CompanyModel
from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.entities.company import Company
from app.shared.application.pagination import Page, PageRequest


class SQLAlchemyCompanyRepository(CompanyRepositoryPort):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, company: Company) -> Company:
        model = CompanyDomainMapper.to_model(company)
        self._session.add(model)
        await self._session.flush()
        return CompanyDomainMapper.to_entity(model)

    async def get_by_id(self, company_id: UUID) -> Company | None:
        model = await self._session.get(CompanyModel, company_id)
        return CompanyDomainMapper.to_entity(model) if model else None

    async def get_by_cnpj(self, cnpj: str) -> Company | None:
        stmt = select(CompanyModel).where(CompanyModel.cnpj == cnpj)
        model = (await self._session.execute(stmt)).scalar_one_or_none()
        return CompanyDomainMapper.to_entity(model) if model else None

    async def list(self, page: PageRequest) -> Page[Company]:
        total = (await self._session.execute(select(func.count(CompanyModel.id)))).scalar_one()
        stmt = (
            select(CompanyModel)
            .order_by(CompanyModel.created_at)
            .offset(page.offset)
            .limit(page.limit)
        )
        rows = (await self._session.execute(stmt)).scalars().all()
        return Page(
            items=[CompanyDomainMapper.to_entity(m) for m in rows],
            offset=page.offset,
            limit=page.limit,
            total=total,
        )

    async def update(self, company: Company) -> Company:
        model = await self._session.get(CompanyModel, company.id)
        if model is None:
            model = CompanyDomainMapper.to_model(company)
            self._session.add(model)
        else:
            CompanyDomainMapper.update_model(model, company)
        await self._session.flush()
        return CompanyDomainMapper.to_entity(model)

    async def delete(self, company_id: UUID) -> None:
        await self._session.execute(delete(CompanyModel).where(CompanyModel.id == company_id))
        await self._session.flush()

    async def exists_by_cnpj(self, cnpj: str) -> bool:
        stmt = select(func.count(CompanyModel.id)).where(CompanyModel.cnpj == cnpj)
        return (await self._session.execute(stmt)).scalar_one() > 0
