"""Exceções específicas do domínio de usuários.

Especializam a hierarquia compartilhada com códigos e status próprios.
"""

from __future__ import annotations

from app.shared.domain.exceptions import (
    BusinessRuleViolationError,
    ConflictError,
    DomainError,
    NotFoundError,
)


class InvalidCPFError(DomainError):
    code = "INVALID_CPF"


class InvalidUserNameError(DomainError):
    code = "INVALID_USER_NAME"


class InvalidBirthDateError(DomainError):
    code = "INVALID_BIRTH_DATE"


class UserNotFoundError(NotFoundError):
    code = "USER_NOT_FOUND"

    def __init__(self, identifier: str) -> None:
        super().__init__(
            f"Usuário não encontrado: {identifier}.",
            field="user_id",
            details={"identifier": identifier},
        )


class EmailAlreadyExistsError(ConflictError):
    code = "EMAIL_ALREADY_EXISTS"

    def __init__(self, email: str) -> None:
        super().__init__(
            "Já existe um usuário com este e-mail.",
            field="email",
            details={"email": email},
        )


class CPFAlreadyExistsError(ConflictError):
    code = "CPF_ALREADY_EXISTS"

    def __init__(self) -> None:
        super().__init__(
            "Já existe um usuário com este CPF.",
            field="cpf",
        )


class InactiveUserError(BusinessRuleViolationError):
    code = "INACTIVE_USER"

    def __init__(self) -> None:
        super().__init__(
            "A operação não é permitida para um usuário inativo.",
            field="is_active",
        )
