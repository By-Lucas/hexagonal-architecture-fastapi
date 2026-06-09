"""Mapper explícito entre a entidade ``Company`` e o documento MongoDB."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from app.companies.domain.entities.company import Company
from app.companies.domain.value_objects.address import Address
from app.companies.domain.value_objects.cnpj import CNPJ
from app.companies.domain.value_objects.company_name import CompanyName
from app.shared.domain.value_objects import Email, PhoneNumber


def _to_utc(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def _address_to_doc(address: Address | None) -> dict[str, Any] | None:
    if address is None:
        return None
    return {
        "street": address.street,
        "number": address.number,
        "complement": address.complement,
        "district": address.district,
        "city": address.city,
        "state": address.state,
        "postal_code": address.postal_code,
        "country": address.country,
    }


def _doc_to_address(data: dict[str, Any] | None) -> Address | None:
    if not data:
        return None
    return Address(
        street=data["street"],
        number=data["number"],
        district=data["district"],
        city=data["city"],
        state=data["state"],
        postal_code=data["postal_code"],
        complement=data.get("complement"),
        country=data.get("country"),
    )


class CompanyMongoMapper:
    @staticmethod
    def to_document(company: Company) -> dict[str, Any]:
        return {
            "_id": str(company.id),
            "legal_name": str(company.legal_name),
            "trade_name": company.trade_name,
            "cnpj": str(company.cnpj),
            "state_registration": company.state_registration,
            "municipal_registration": company.municipal_registration,
            "email": str(company.email) if company.email else None,
            "phone": str(company.phone) if company.phone else None,
            "website": company.website,
            "address": _address_to_doc(company.address),
            "is_active": company.is_active,
            "created_at": company.created_at,
            "updated_at": company.updated_at,
        }

    @staticmethod
    def to_entity(doc: dict[str, Any]) -> Company:
        return Company(
            id=UUID(doc["_id"]),
            legal_name=CompanyName(doc["legal_name"]),
            trade_name=doc.get("trade_name"),
            cnpj=CNPJ(doc["cnpj"]),
            email=Email(doc["email"]) if doc.get("email") else None,
            phone=PhoneNumber(doc["phone"]) if doc.get("phone") else None,
            website=doc.get("website"),
            address=_doc_to_address(doc.get("address")),
            state_registration=doc.get("state_registration"),
            municipal_registration=doc.get("municipal_registration"),
            is_active=doc["is_active"],
            created_at=_to_utc(doc["created_at"]),
            updated_at=_to_utc(doc["updated_at"]),
        )
