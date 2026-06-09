"""Schemas Pydantic da API de empresas (camada de apresentação)."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.companies.application.dto.results import CompanyResult


class AddressSchema(BaseModel):
    street: str
    number: str
    complement: str | None = None
    district: str
    city: str
    state: str = Field(..., min_length=2, max_length=2, description="UF com 2 letras.")
    postal_code: str = Field(..., description="CEP (será normalizado para 8 dígitos).")
    country: str | None = Field(default="Brasil")


class CreateCompanyRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "legal_name": "TK Global Technology LTDA",
                "trade_name": "TK Global",
                "cnpj": "11.222.333/0001-81",
                "state_registration": "123456789",
                "municipal_registration": "987654321",
                "email": "contato@tkglobal.com.br",
                "phone": "+55 74 99999-9999",
                "website": "https://tkglobal.com.br",
                "address": {
                    "street": "Rua Exemplo",
                    "number": "100",
                    "complement": "Sala 10",
                    "district": "Centro",
                    "city": "Jacobina",
                    "state": "BA",
                    "postal_code": "44700-000",
                    "country": "Brasil",
                },
            }
        }
    )

    legal_name: str = Field(..., min_length=1, description="Razão social.")
    cnpj: str = Field(..., description="CNPJ com ou sem pontuação.")
    trade_name: str | None = Field(default=None, description="Nome fantasia (opcional).")
    state_registration: str | None = None
    municipal_registration: str | None = None
    email: str | None = None
    phone: str | None = None
    website: str | None = None
    address: AddressSchema | None = None


class UpdateCompanyRequest(BaseModel):
    legal_name: str | None = Field(default=None, min_length=1)
    trade_name: str | None = None
    email: str | None = None
    phone: str | None = None
    website: str | None = None
    address: AddressSchema | None = None


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    legal_name: str
    trade_name: str | None
    cnpj: str
    email: str | None
    phone: str | None
    website: str | None
    state_registration: str | None
    municipal_registration: str | None
    address: AddressSchema | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_result(cls, result: CompanyResult) -> CompanyResponse:
        return cls.model_validate(result)
