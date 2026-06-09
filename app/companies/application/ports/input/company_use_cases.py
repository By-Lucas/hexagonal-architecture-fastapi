"""Portas de ENTRADA do contexto de empresas (uma interface por caso de uso)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from app.companies.application.dto.commands import (
    CreateCompanyCommand,
    UpdateCompanyCommand,
)
from app.companies.application.dto.results import CompanyResult
from app.shared.application.pagination import Page, PageRequest


class CreateCompanyInputPort(ABC):
    @abstractmethod
    async def execute(self, command: CreateCompanyCommand) -> CompanyResult: ...


class GetCompanyInputPort(ABC):
    @abstractmethod
    async def by_id(self, company_id: UUID) -> CompanyResult: ...

    @abstractmethod
    async def by_cnpj(self, cnpj: str) -> CompanyResult: ...


class ListCompaniesInputPort(ABC):
    @abstractmethod
    async def execute(self, page: PageRequest) -> Page[CompanyResult]: ...


class UpdateCompanyInputPort(ABC):
    @abstractmethod
    async def execute(self, command: UpdateCompanyCommand) -> CompanyResult: ...


class ActivateCompanyInputPort(ABC):
    @abstractmethod
    async def execute(self, company_id: UUID) -> CompanyResult: ...


class DeactivateCompanyInputPort(ABC):
    @abstractmethod
    async def execute(self, company_id: UUID) -> CompanyResult: ...


class DeleteCompanyInputPort(ABC):
    @abstractmethod
    async def execute(self, company_id: UUID) -> None: ...
