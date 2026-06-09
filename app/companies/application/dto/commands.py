"""Comandos (DTOs de entrada) dos casos de uso de empresa."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class AddressData:
    street: str
    number: str
    district: str
    city: str
    state: str
    postal_code: str
    complement: str | None = None
    country: str | None = None


@dataclass(frozen=True, slots=True)
class CreateCompanyCommand:
    legal_name: str
    cnpj: str
    trade_name: str | None = None
    email: str | None = None
    phone: str | None = None
    website: str | None = None
    state_registration: str | None = None
    municipal_registration: str | None = None
    address: AddressData | None = None


@dataclass(frozen=True, slots=True)
class UpdateCompanyCommand:
    company_id: UUID
    legal_name: str | None = None
    trade_name: str | None = None
    email: str | None = None
    phone: str | None = None
    website: str | None = None
    address: AddressData | None = None
