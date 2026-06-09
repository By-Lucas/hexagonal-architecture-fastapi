"""Testes dos casos de uso de empresa com repositório em memória."""

from __future__ import annotations

import pytest

from app.companies.adapters.output.persistence.memory.company_repository import (
    InMemoryCompanyRepository,
)
from app.companies.application.dto.commands import AddressData, CreateCompanyCommand
from app.companies.application.use_cases.create_company import CreateCompanyUseCase
from app.companies.domain.exceptions import CNPJAlreadyExistsError, InvalidAddressError


@pytest.fixture
def repo() -> InMemoryCompanyRepository:
    return InMemoryCompanyRepository()


@pytest.fixture
def use_case(repo: InMemoryCompanyRepository) -> CreateCompanyUseCase:
    return CreateCompanyUseCase(repo)


@pytest.mark.unit
class TestCreateCompanyUseCase:
    async def test_creates_company(self, use_case: CreateCompanyUseCase) -> None:
        result = await use_case.execute(
            CreateCompanyCommand(
                legal_name="TK Global Technology LTDA",
                cnpj="11.222.333/0001-81",
                trade_name="TK Global",
                email="contato@tk.com.br",
                address=AddressData(
                    street="Rua Exemplo",
                    number="100",
                    district="Centro",
                    city="Jacobina",
                    state="BA",
                    postal_code="44700-000",
                ),
            )
        )
        assert result.cnpj == "11222333000181"
        assert result.is_active is True
        assert result.address is not None
        assert result.address.postal_code == "44700000"

    async def test_rejects_duplicate_cnpj(self, use_case: CreateCompanyUseCase) -> None:
        cmd = CreateCompanyCommand(legal_name="TK Global LTDA", cnpj="11.222.333/0001-81")
        await use_case.execute(cmd)
        with pytest.raises(CNPJAlreadyExistsError):
            await use_case.execute(cmd)

    async def test_rejects_invalid_state(self, use_case: CreateCompanyUseCase) -> None:
        with pytest.raises(InvalidAddressError):
            await use_case.execute(
                CreateCompanyCommand(
                    legal_name="TK Global LTDA",
                    cnpj="11.222.333/0001-81",
                    address=AddressData(
                        street="Rua X",
                        number="1",
                        district="Centro",
                        city="Jacobina",
                        state="BAHIA",
                        postal_code="44700-000",
                    ),
                )
            )
