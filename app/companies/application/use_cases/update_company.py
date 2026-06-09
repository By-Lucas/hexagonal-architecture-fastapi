"""Caso de uso: atualizar dados editáveis da empresa.

Nota: razão social e CNPJ são protegidos por regras explícitas de domínio. O
CNPJ não é alterável por este caso de uso (decisão de negócio); a razão social
é alterada apenas pelo método de domínio ``change_legal_name``.
"""

from __future__ import annotations

from app.companies.application.dto.commands import UpdateCompanyCommand
from app.companies.application.dto.results import CompanyResult
from app.companies.application.ports.input.company_use_cases import UpdateCompanyInputPort
from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.application.use_cases.create_company import build_address
from app.companies.domain.exceptions import CompanyNotFoundError


class UpdateCompanyUseCase(UpdateCompanyInputPort):
    def __init__(self, company_repository: CompanyRepositoryPort) -> None:
        self._companies = company_repository

    async def execute(self, command: UpdateCompanyCommand) -> CompanyResult:
        company = await self._companies.get_by_id(command.company_id)
        if company is None:
            raise CompanyNotFoundError(str(command.company_id))

        if command.legal_name is not None:
            company.change_legal_name(command.legal_name)

        if command.trade_name is not None:
            company.change_trade_name(command.trade_name)

        if any(v is not None for v in (command.email, command.phone, command.website)):
            company.change_contact(
                email=command.email,
                phone=command.phone,
                website=command.website,
            )

        if command.address is not None:
            address = build_address(command.address)
            if address is not None:
                company.change_address(address)

        updated = await self._companies.update(company)
        return CompanyResult.from_entity(updated)
