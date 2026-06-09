"""Comandos (DTOs de entrada) dos casos de uso de usuário.

São dataclasses puras. A camada HTTP converte o payload Pydantic em um destes
comandos antes de chamar o caso de uso. Assim, o caso de uso não conhece o
formato do request HTTP.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass(frozen=True, slots=True)
class CreateUserCommand:
    full_name: str
    email: str
    cpf: str
    phone: str | None = None
    birth_date: date | None = None
    company_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class UpdateUserCommand:
    user_id: UUID
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
