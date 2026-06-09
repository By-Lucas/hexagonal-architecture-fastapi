"""Porta de SAÍDA do contexto de empresas: contrato de persistência.

Como toda porta da Arquitetura Hexagonal, define **o que** sem **como**. Os
adaptadores PostgreSQL, MongoDB e memória implementam este contrato. Nenhuma
importação de tecnologia de banco aqui.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from app.companies.domain.entities.company import Company
from app.shared.application.pagination import Page, PageRequest


class CompanyRepositoryPort(ABC):
    """Contrato de persistência para a entidade ``Company``."""

    @abstractmethod
    async def save(self, company: Company) -> Company:
        """Persiste uma nova empresa e a retorna."""

    @abstractmethod
    async def get_by_id(self, company_id: UUID) -> Company | None:
        """Busca uma empresa pelo identificador, ou ``None``."""

    @abstractmethod
    async def get_by_cnpj(self, cnpj: str) -> Company | None:
        """Busca uma empresa pelo CNPJ normalizado, ou ``None``."""

    @abstractmethod
    async def list(self, page: PageRequest) -> Page[Company]:
        """Lista empresas de forma paginada."""

    @abstractmethod
    async def update(self, company: Company) -> Company:
        """Atualiza uma empresa existente e a retorna."""

    @abstractmethod
    async def delete(self, company_id: UUID) -> None:
        """Remove uma empresa pelo identificador."""

    @abstractmethod
    async def exists_by_cnpj(self, cnpj: str) -> bool:
        """Indica se já existe empresa com o CNPJ informado."""
