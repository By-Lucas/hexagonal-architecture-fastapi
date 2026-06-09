"""Caso de uso: criar empresa.

Regra de aplicação: o CNPJ deve ser único (consulta ao repositório).
Regra de domínio: validade do CNPJ, razão social e endereço (na entidade/VOs).
"""

from __future__ import annotations

from app.companies.application.dto.commands import AddressData, CreateCompanyCommand
from app.companies.application.dto.results import CompanyResult
from app.companies.application.ports.input.company_use_cases import CreateCompanyInputPort
from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.entities.company import Company
from app.companies.domain.exceptions import CNPJAlreadyExistsError
from app.companies.domain.value_objects.address import Address
from app.companies.domain.value_objects.cnpj import CNPJ


def build_address(data: AddressData | None) -> Address | None:
    if data is None:
        return None
    return Address(
        street=data.street,
        number=data.number,
        district=data.district,
        city=data.city,
        state=data.state,
        postal_code=data.postal_code,
        complement=data.complement,
        country=data.country,
    )


class CreateCompanyUseCase(CreateCompanyInputPort):
    def __init__(self, company_repository: CompanyRepositoryPort) -> None:
        self._companies = company_repository

    async def execute(self, command: CreateCompanyCommand) -> CompanyResult:
        cnpj = CNPJ(command.cnpj)
        if await self._companies.exists_by_cnpj(str(cnpj)):
            raise CNPJAlreadyExistsError()

        company = Company.create(
            legal_name=command.legal_name,
            cnpj=command.cnpj,
            trade_name=command.trade_name,
            email=command.email,
            phone=command.phone,
            website=command.website,
            address=build_address(command.address),
            state_registration=command.state_registration,
            municipal_registration=command.municipal_registration,
        )
        saved = await self._companies.save(company)
        return CompanyResult.from_entity(saved)
