"""Schemas Pydantic da API de usuários (camada de apresentação).

Estes schemas existem SOMENTE aqui, na borda HTTP. Eles validam a estrutura do
payload e formatam a resposta — nunca são usados como entidade de domínio.
"""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.users.application.dto.results import UserResult


class CreateUserRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "full_name": "Lucas Silva",
                "email": "lucas@example.com",
                "cpf": "529.982.247-25",
                "phone": "+55 74 99999-9999",
                "birth_date": "1999-05-20",
                "company_id": None,
            }
        }
    )

    full_name: str = Field(..., min_length=1, description="Nome completo do usuário.")
    email: str = Field(..., description="E-mail (será normalizado para minúsculas).")
    cpf: str = Field(..., description="CPF com ou sem pontuação.")
    phone: str | None = Field(default=None, description="Telefone (será normalizado).")
    birth_date: date | None = Field(default=None, description="Data de nascimento.")
    company_id: UUID | None = Field(default=None, description="Empresa associada (opcional).")


class UpdateUserRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=1)
    email: str | None = None
    phone: str | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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
    def from_result(cls, result: UserResult) -> UserResponse:
        return cls.model_validate(result)
