"""Mapper explícito entre a entidade ``Company`` e o modelo ``CompanyModel``."""

from __future__ import annotations

from app.companies.adapters.output.persistence.postgres.models import CompanyModel
from app.companies.domain.entities.company import Company
from app.companies.domain.value_objects.address import Address
from app.companies.domain.value_objects.cnpj import CNPJ
from app.companies.domain.value_objects.company_name import CompanyName
from app.shared.domain.value_objects import Email, PhoneNumber


class CompanyDomainMapper:
    @staticmethod
    def _apply(model: CompanyModel, company: Company) -> None:
        model.legal_name = str(company.legal_name)
        model.trade_name = company.trade_name
        model.cnpj = str(company.cnpj)
        model.state_registration = company.state_registration
        model.municipal_registration = company.municipal_registration
        model.email = str(company.email) if company.email else None
        model.phone = str(company.phone) if company.phone else None
        model.website = company.website
        model.is_active = company.is_active
        model.updated_at = company.updated_at

        address = company.address
        model.street = address.street if address else None
        model.number = address.number if address else None
        model.complement = address.complement if address else None
        model.district = address.district if address else None
        model.city = address.city if address else None
        model.state = address.state if address else None
        model.postal_code = address.postal_code if address else None
        model.country = address.country if address else None

    @staticmethod
    def to_model(company: Company) -> CompanyModel:
        model = CompanyModel(id=company.id, created_at=company.created_at)
        CompanyDomainMapper._apply(model, company)
        return model

    @staticmethod
    def update_model(model: CompanyModel, company: Company) -> None:
        CompanyDomainMapper._apply(model, company)

    @staticmethod
    def to_entity(model: CompanyModel) -> Company:
        address = None
        if model.street and model.number and model.district and model.city:
            address = Address(
                street=model.street,
                number=model.number,
                district=model.district,
                city=model.city,
                state=model.state or "",
                postal_code=model.postal_code or "",
                complement=model.complement,
                country=model.country,
            )
        return Company(
            id=model.id,
            legal_name=CompanyName(model.legal_name),
            trade_name=model.trade_name,
            cnpj=CNPJ(model.cnpj),
            email=Email(model.email) if model.email else None,
            phone=PhoneNumber(model.phone) if model.phone else None,
            website=model.website,
            address=address,
            state_registration=model.state_registration,
            municipal_registration=model.municipal_registration,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
