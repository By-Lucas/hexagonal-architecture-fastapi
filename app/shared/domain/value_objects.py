"""Objetos de valor compartilhados entre domínios.

Um objeto de valor é imutável, não possui identidade própria e valida o próprio
conteúdo no momento da construção. Aqui mora ``Email``, reutilizado por usuários
e empresas.

Nota arquitetural: nada neste arquivo importa Pydantic, SQLAlchemy ou MongoDB.
São apenas classes Python puras.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.shared.domain.exceptions import DomainError

_EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")


class InvalidEmailError(DomainError):
    """E-mail com formato inválido."""

    code = "INVALID_EMAIL"


@dataclass(frozen=True, slots=True)
class Email:
    """E-mail validado e normalizado (sempre em minúsculas)."""

    value: str

    def __init__(self, raw: str) -> None:
        if not raw or not raw.strip():
            raise InvalidEmailError("O e-mail é obrigatório.", field="email")
        normalized = raw.strip().lower()
        if not _EMAIL_REGEX.match(normalized):
            raise InvalidEmailError(
                "O e-mail informado é inválido.",
                field="email",
                details={"email": raw},
            )
        # frozen dataclass: usamos object.__setattr__ para definir o atributo.
        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True, slots=True)
class PhoneNumber:
    """Telefone normalizado (apenas dígitos, opcionalmente com ``+``)."""

    value: str

    def __init__(self, raw: str) -> None:
        if raw is None or not raw.strip():
            raise DomainError(
                "O telefone informado é inválido.",
                code="INVALID_PHONE",
                field="phone",
            )
        digits = re.sub(r"[^\d]", "", raw)
        if not (8 <= len(digits) <= 15):
            raise DomainError(
                "O telefone deve conter entre 8 e 15 dígitos.",
                code="INVALID_PHONE",
                field="phone",
            )
        object.__setattr__(self, "value", digits)

    def __str__(self) -> str:
        return self.value
