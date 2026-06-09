"""Testes do caso de uso CreateUserUseCase SEM banco de dados real.

Demonstra o ponto central da Arquitetura Hexagonal: o mesmo caso de uso roda
contra um repositório em memória, porque depende apenas da PORTA.
"""

from __future__ import annotations

import pytest

from app.companies.adapters.output.persistence.memory.company_repository import (
    InMemoryCompanyRepository,
)
from app.companies.domain.entities.company import Company
from app.companies.domain.exceptions import CompanyNotFoundError, InactiveCompanyError
from app.config.settings import Settings
from app.users.adapters.output.persistence.memory.user_repository import InMemoryUserRepository
from app.users.application.dto.commands import CreateUserCommand
from app.users.application.use_cases.create_user import CreateUserUseCase
from app.users.domain.exceptions import CPFAlreadyExistsError, EmailAlreadyExistsError


@pytest.fixture
def settings() -> Settings:
    return Settings(database_provider="memory", user_min_age_enabled=False)


@pytest.fixture
def users() -> InMemoryUserRepository:
    return InMemoryUserRepository()


@pytest.fixture
def companies() -> InMemoryCompanyRepository:
    return InMemoryCompanyRepository()


@pytest.fixture
def use_case(
    users: InMemoryUserRepository,
    companies: InMemoryCompanyRepository,
    settings: Settings,
) -> CreateUserUseCase:
    return CreateUserUseCase(users, companies, settings)


@pytest.mark.unit
class TestCreateUserUseCase:
    async def test_creates_user(self, use_case: CreateUserUseCase) -> None:
        result = await use_case.execute(
            CreateUserCommand(
                full_name="Lucas Silva",
                email="LUCAS@EXAMPLE.COM",
                cpf="529.982.247-25",
            )
        )
        assert result.email == "lucas@example.com"
        assert result.cpf == "52998224725"
        assert result.is_active is True

    async def test_rejects_duplicate_email(self, use_case: CreateUserUseCase) -> None:
        await use_case.execute(
            CreateUserCommand(full_name="Lucas Silva", email="a@b.com", cpf="529.982.247-25")
        )
        with pytest.raises(EmailAlreadyExistsError):
            await use_case.execute(
                CreateUserCommand(full_name="Outro Nome", email="a@b.com", cpf="168.995.350-09")
            )

    async def test_rejects_duplicate_cpf(self, use_case: CreateUserUseCase) -> None:
        await use_case.execute(
            CreateUserCommand(full_name="Lucas Silva", email="a@b.com", cpf="529.982.247-25")
        )
        with pytest.raises(CPFAlreadyExistsError):
            await use_case.execute(
                CreateUserCommand(full_name="Outro Nome", email="c@d.com", cpf="52998224725")
            )

    async def test_rejects_nonexistent_company(self, use_case: CreateUserUseCase) -> None:
        from uuid import uuid4

        with pytest.raises(CompanyNotFoundError):
            await use_case.execute(
                CreateUserCommand(
                    full_name="Lucas Silva",
                    email="a@b.com",
                    cpf="529.982.247-25",
                    company_id=uuid4(),
                )
            )

    async def test_rejects_inactive_company(
        self,
        use_case: CreateUserUseCase,
        companies: InMemoryCompanyRepository,
    ) -> None:
        company = Company.create(legal_name="TK Global LTDA", cnpj="11.222.333/0001-81")
        company.deactivate()
        await companies.save(company)
        with pytest.raises(InactiveCompanyError):
            await use_case.execute(
                CreateUserCommand(
                    full_name="Lucas Silva",
                    email="a@b.com",
                    cpf="529.982.247-25",
                    company_id=company.id,
                )
            )
