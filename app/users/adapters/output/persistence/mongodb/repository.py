"""Adaptador de saída MongoDB para usuários (implementa a mesma porta)."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from app.shared.application.pagination import Page, PageRequest
from app.users.adapters.output.persistence.mongodb.documents import COLLECTION
from app.users.adapters.output.persistence.mongodb.mapper import UserMongoMapper
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.entities.user import User


class MongoUserRepository(UserRepositoryPort):
    def __init__(self, database: Any) -> None:
        self._collection = database[COLLECTION]

    async def save(self, user: User) -> User:
        await self._collection.insert_one(UserMongoMapper.to_document(user))
        return user

    async def get_by_id(self, user_id: UUID) -> User | None:
        doc = await self._collection.find_one({"_id": str(user_id)})
        return UserMongoMapper.to_entity(doc) if doc else None

    async def get_by_email(self, email: str) -> User | None:
        doc = await self._collection.find_one({"email": email.lower()})
        return UserMongoMapper.to_entity(doc) if doc else None

    async def get_by_cpf(self, cpf: str) -> User | None:
        doc = await self._collection.find_one({"cpf": cpf})
        return UserMongoMapper.to_entity(doc) if doc else None

    async def list(self, page: PageRequest) -> Page[User]:
        total = await self._collection.count_documents({})
        cursor = self._collection.find({}).sort("created_at", 1).skip(page.offset).limit(page.limit)
        docs = await cursor.to_list(length=page.limit)
        return Page(
            items=[UserMongoMapper.to_entity(d) for d in docs],
            offset=page.offset,
            limit=page.limit,
            total=total,
        )

    async def list_by_company(self, company_id: UUID, page: PageRequest) -> Page[User]:
        query = {"company_id": str(company_id)}
        total = await self._collection.count_documents(query)
        cursor = (
            self._collection.find(query).sort("created_at", 1).skip(page.offset).limit(page.limit)
        )
        docs = await cursor.to_list(length=page.limit)
        return Page(
            items=[UserMongoMapper.to_entity(d) for d in docs],
            offset=page.offset,
            limit=page.limit,
            total=total,
        )

    async def update(self, user: User) -> User:
        await self._collection.replace_one({"_id": str(user.id)}, UserMongoMapper.to_document(user))
        return user

    async def delete(self, user_id: UUID) -> None:
        await self._collection.delete_one({"_id": str(user_id)})

    async def exists_by_email(self, email: str) -> bool:
        count = await self._collection.count_documents({"email": email.lower()}, limit=1)
        return bool(count > 0)

    async def exists_by_cpf(self, cpf: str) -> bool:
        count = await self._collection.count_documents({"cpf": cpf}, limit=1)
        return bool(count > 0)
