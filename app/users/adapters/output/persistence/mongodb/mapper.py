"""Mapper explícito entre a entidade ``User`` e o documento MongoDB.

Datas são tratadas em UTC; o UUID é serializado como string em ``_id``.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any
from uuid import UUID

from app.shared.domain.value_objects import Email, PhoneNumber
from app.users.domain.entities.user import User
from app.users.domain.value_objects.cpf import CPF


def _to_utc(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=UTC)


class UserMongoMapper:
    @staticmethod
    def to_document(user: User) -> dict[str, Any]:
        return {
            "_id": str(user.id),
            "full_name": user.full_name,
            "email": str(user.email),
            "cpf": str(user.cpf),
            "phone": str(user.phone) if user.phone else None,
            "birth_date": user.birth_date.isoformat() if user.birth_date else None,
            "is_active": user.is_active,
            "company_id": str(user.company_id) if user.company_id else None,
            "created_at": user.created_at,
            "updated_at": user.updated_at,
        }

    @staticmethod
    def to_entity(doc: dict[str, Any]) -> User:
        birth = doc.get("birth_date")
        company_id = doc.get("company_id")
        return User(
            id=UUID(doc["_id"]),
            full_name=doc["full_name"],
            email=Email(doc["email"]),
            cpf=CPF(doc["cpf"]),
            phone=PhoneNumber(doc["phone"]) if doc.get("phone") else None,
            birth_date=date.fromisoformat(birth) if birth else None,
            is_active=doc["is_active"],
            company_id=UUID(company_id) if company_id else None,
            created_at=_to_utc(doc["created_at"]),
            updated_at=_to_utc(doc["updated_at"]),
        )
