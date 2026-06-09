"""Adaptador de saída MongoDB para empresas (implementa a mesma porta)."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from app.companies.adapters.output.persistence.mongodb.documents import COLLECTION
from app.companies.adapters.output.persistence.mongodb.mapper import CompanyMongoMapper
from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.entities.company import Company
from app.shared.application.pagination import Page, PageRequest


class MongoCompanyRepository(CompanyRepositoryPort):
    def __init__(self, database: Any) -> None:
        self._collection = database[COLLECTION]

    async def save(self, company: Company) -> Company:
        await self._collection.insert_one(CompanyMongoMapper.to_document(company))
        return company

    async def get_by_id(self, company_id: UUID) -> Company | None:
        doc = await self._collection.find_one({"_id": str(company_id)})
        return CompanyMongoMapper.to_entity(doc) if doc else None

    async def get_by_cnpj(self, cnpj: str) -> Company | None:
        doc = await self._collection.find_one({"cnpj": cnpj})
        return CompanyMongoMapper.to_entity(doc) if doc else None

    async def list(self, page: PageRequest) -> Page[Company]:
        total = await self._collection.count_documents({})
        cursor = self._collection.find({}).sort("created_at", 1).skip(page.offset).limit(page.limit)
        docs = await cursor.to_list(length=page.limit)
        return Page(
            items=[CompanyMongoMapper.to_entity(d) for d in docs],
            offset=page.offset,
            limit=page.limit,
            total=total,
        )

    async def update(self, company: Company) -> Company:
        await self._collection.replace_one(
            {"_id": str(company.id)}, CompanyMongoMapper.to_document(company)
        )
        return company

    async def delete(self, company_id: UUID) -> None:
        await self._collection.delete_one({"_id": str(company_id)})

    async def exists_by_cnpj(self, cnpj: str) -> bool:
        count = await self._collection.count_documents({"cnpj": cnpj}, limit=1)
        return bool(count > 0)
