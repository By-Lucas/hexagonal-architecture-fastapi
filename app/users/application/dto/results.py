"""DTOs de resultado dos casos de uso de usuário.

Os casos de uso devolvem ``UserResult`` — nunca a entidade de domínio crua nem
um modelo de banco. Isso isola a API de mudanças internas do domínio.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from app.shared.application.result import UseCaseResult
from app.users.domain.entities.user import User


@dataclass(frozen=True, slots=True)
class UserResult(UseCaseResult):
    id: UUID
    full_name: str
    email: str
    cpf: str
    phone: str | None
    birth_date: date | None
    is_active: bool
    company_id: UUID | None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_entity(cls, user: User) -> UserResult:
        """Converte a entidade de domínio em DTO de resultado."""
        return cls(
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
