"""Objeto de valor ``CompanyName`` (razão social)."""

from __future__ import annotations

from dataclasses import dataclass

from app.companies.domain.exceptions import InvalidCompanyNameError

_MIN_LENGTH = 3


@dataclass(frozen=True, slots=True)
class CompanyName:
    """Razão social validada e normalizada."""

    value: str

    def __init__(self, raw: str) -> None:
        if raw is None or not raw.strip():
            raise InvalidCompanyNameError("A razão social é obrigatória.", field="legal_name")
        name = " ".join(raw.split())
        if len(name) < _MIN_LENGTH:
            raise InvalidCompanyNameError(
                "A razão social deve possuir ao menos 3 caracteres.",
                field="legal_name",
            )
        object.__setattr__(self, "value", name)

    def __str__(self) -> str:
        return self.value
