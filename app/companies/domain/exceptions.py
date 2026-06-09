"""Exceções específicas do domínio de empresas."""

from __future__ import annotations

from app.shared.domain.exceptions import (
    BusinessRuleViolationError,
    ConflictError,
    DomainError,
    NotFoundError,
)


class InvalidCNPJError(DomainError):
    code = "INVALID_CNPJ"


class InvalidCompanyNameError(DomainError):
    code = "INVALID_COMPANY_NAME"


class InvalidAddressError(DomainError):
    code = "INVALID_ADDRESS"


class CompanyNotFoundError(NotFoundError):
    code = "COMPANY_NOT_FOUND"

    def __init__(self, identifier: str) -> None:
        super().__init__(
            f"Empresa não encontrada: {identifier}.",
            field="company_id",
            details={"identifier": identifier},
        )


class CNPJAlreadyExistsError(ConflictError):
    code = "CNPJ_ALREADY_EXISTS"

    def __init__(self) -> None:
        super().__init__(
            "Já existe uma empresa com este CNPJ.",
            field="cnpj",
        )


class InactiveCompanyError(BusinessRuleViolationError):
    code = "INACTIVE_COMPANY"

    def __init__(self) -> None:
        super().__init__(
            "A empresa está inativa e não pode receber novos usuários.",
            field="is_active",
        )
