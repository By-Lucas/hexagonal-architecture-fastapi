"""Mapper explícito entre a entidade ``User`` e o modelo ``UserModel``.

Responsabilidade única: traduzir domínio <-> ORM, preservando UUIDs e datas.
Mantém a entidade de domínio livre do SQLAlchemy.
"""

from __future__ import annotations

from app.shared.domain.value_objects import Email, PhoneNumber
from app.users.adapters.output.persistence.postgres.models import UserModel
from app.users.domain.entities.user import User
from app.users.domain.value_objects.cpf import CPF


class UserDomainMapper:
    @staticmethod
    def to_model(user: User) -> UserModel:
        return UserModel(
            id=user.id,
            full_name=user.full_name,
            email=str(user.email),
            cpf=str(user.cpf),
            phone=str(user.phone) if user.phone else None,
            birth_date=user.birth_date,
            is_active=user.is_active,
            company_id=user.company_id,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    @staticmethod
    def update_model(model: UserModel, user: User) -> None:
        model.full_name = user.full_name
        model.email = str(user.email)
        model.cpf = str(user.cpf)
        model.phone = str(user.phone) if user.phone else None
        model.birth_date = user.birth_date
        model.is_active = user.is_active
        model.company_id = user.company_id
        model.updated_at = user.updated_at

    @staticmethod
    def to_entity(model: UserModel) -> User:
        # Reconstrói a entidade sem reexecutar as validações de *criação*
        # (os dados já são válidos por terem sido persistidos).
        return User(
            id=model.id,
            full_name=model.full_name,
            email=Email(model.email),
            cpf=CPF(model.cpf),
            phone=PhoneNumber(model.phone) if model.phone else None,
            birth_date=model.birth_date,
            is_active=model.is_active,
            company_id=model.company_id,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
