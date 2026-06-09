"""DTOs de resultado dos casos de uso de empresa."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.companies.domain.entities.company import Company
from app.shared.application.result import UseCaseResult


@dataclass(frozen=True, slots=True)
class AddressResult(UseCaseResult):
    street: str
    number: str
    district: str
    city: str
    state: str
    postal_code: str
    complement: str | None
    country: str


@dataclass(frozen=True, slots=True)
class CompanyResult(UseCaseResult):
    id: UUID
    legal_name: str
    trade_name: str | None
    cnpj: str
    email: str | None
    phone: str | None
    website: str | None
    state_registration: str | None
    municipal_registration: str | None
    address: AddressResult | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_entity(cls, company: Company) -> CompanyResult:
        address = company.address
        address_result = (
            AddressResult(
                street=address.street,
                number=address.number,
                district=address.district,
                city=address.city,
                state=address.state,
                postal_code=address.postal_code,
                complement=address.complement,
                country=address.country,
            )
            if address is not None
            else None
        )
        return cls(
            id=company.id,
            legal_name=str(company.legal_name),
            trade_name=company.trade_name,
            cnpj=str(company.cnpj),
            email=str(company.email) if company.email else None,
            phone=str(company.phone) if company.phone else None,
            website=company.website,
            state_registration=company.state_registration,
            municipal_registration=company.municipal_registration,
            address=address_result,
            is_active=company.is_active,
            created_at=company.created_at,
            updated_at=company.updated_at,
        )
