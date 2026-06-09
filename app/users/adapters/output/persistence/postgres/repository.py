"""Adaptador de saída PostgreSQL para usuários.

Implementa ``UserRepositoryPort`` com SQLAlchemy 2.0 assíncrono. Aqui — e só
aqui — moram queries, ``flush`` e detalhes do ORM. O caso de uso não controla a
transação: a sessão e o ``commit`` são geridos pelo middleware/unit-of-work no
adaptador de entrada (ver ``dependencies.py``).
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.shared.application.pagination import Page, PageRequest
from app.users.adapters.output.persistence.postgres.mapper import UserDomainMapper
from app.users.adapters.output.persistence.postgres.models import UserModel
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.entities.user import User


class SQLAlchemyUserRepository(UserRepositoryPort):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, user: User) -> User:
        model = UserDomainMapper.to_model(user)
        self._session.add(model)
        await self._session.flush()
        return UserDomainMapper.to_entity(model)

    async def get_by_id(self, user_id: UUID) -> User | None:
        model = await self._session.get(UserModel, user_id)
        return UserDomainMapper.to_entity(model) if model else None

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(UserModel).where(UserModel.email == email.lower())
        model = (await self._session.execute(stmt)).scalar_one_or_none()
        return UserDomainMapper.to_entity(model) if model else None

    async def get_by_cpf(self, cpf: str) -> User | None:
        stmt = select(UserModel).where(UserModel.cpf == cpf)
        model = (await self._session.execute(stmt)).scalar_one_or_none()
        return UserDomainMapper.to_entity(model) if model else None

    async def list(self, page: PageRequest) -> Page[User]:
        total = (await self._session.execute(select(func.count(UserModel.id)))).scalar_one()
        stmt = (
            select(UserModel).order_by(UserModel.created_at).offset(page.offset).limit(page.limit)
        )
        rows = (await self._session.execute(stmt)).scalars().all()
        return Page(
            items=[UserDomainMapper.to_entity(m) for m in rows],
            offset=page.offset,
            limit=page.limit,
            total=total,
        )

    async def list_by_company(self, company_id: UUID, page: PageRequest) -> Page[User]:
        count_stmt = select(func.count(UserModel.id)).where(UserModel.company_id == company_id)
        total = (await self._session.execute(count_stmt)).scalar_one()
        stmt = (
            select(UserModel)
            .where(UserModel.company_id == company_id)
            .order_by(UserModel.created_at)
            .offset(page.offset)
            .limit(page.limit)
        )
        rows = (await self._session.execute(stmt)).scalars().all()
        return Page(
            items=[UserDomainMapper.to_entity(m) for m in rows],
            offset=page.offset,
            limit=page.limit,
            total=total,
        )

    async def update(self, user: User) -> User:
        model = await self._session.get(UserModel, user.id)
        if model is None:
            # Não deveria ocorrer: o caso de uso já buscou a entidade antes.
            model = UserDomainMapper.to_model(user)
            self._session.add(model)
        else:
            UserDomainMapper.update_model(model, user)
        await self._session.flush()
        return UserDomainMapper.to_entity(model)

    async def delete(self, user_id: UUID) -> None:
        await self._session.execute(delete(UserModel).where(UserModel.id == user_id))
        await self._session.flush()

    async def exists_by_email(self, email: str) -> bool:
        stmt = select(func.count(UserModel.id)).where(UserModel.email == email.lower())
        return (await self._session.execute(stmt)).scalar_one() > 0

    async def exists_by_cpf(self, cpf: str) -> bool:
        stmt = select(func.count(UserModel.id)).where(UserModel.cpf == cpf)
        return (await self._session.execute(stmt)).scalar_one() > 0
