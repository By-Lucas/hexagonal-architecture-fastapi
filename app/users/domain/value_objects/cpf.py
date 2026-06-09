"""Objeto de valor ``CPF`` com validação dos dígitos verificadores.

Regra de DOMÍNIO pura: não conhece banco, HTTP nem Pydantic. Valida formato,
quantidade de dígitos, rejeita sequências repetidas e confere os dois dígitos
verificadores. Armazena o valor normalizado (apenas dígitos).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.users.domain.exceptions import InvalidCPFError

_NON_DIGITS = re.compile(r"\D")


def _calculate_check_digit(digits: str, weight_start: int) -> int:
    """Calcula um dígito verificador de CPF a partir dos pesos decrescentes."""
    total = sum(int(d) * w for d, w in zip(digits, range(weight_start, 1, -1), strict=True))
    remainder = (total * 10) % 11
    return 0 if remainder == 10 else remainder


@dataclass(frozen=True, slots=True)
class CPF:
    """CPF brasileiro validado e normalizado (11 dígitos)."""

    value: str

    def __init__(self, raw: str) -> None:
        if raw is None or not str(raw).strip():
            raise InvalidCPFError("O CPF é obrigatório.", field="cpf")

        digits = _NON_DIGITS.sub("", str(raw))

        if len(digits) != 11:
            raise InvalidCPFError(
                "O CPF deve conter exatamente 11 dígitos.",
                field="cpf",
            )

        if digits == digits[0] * 11:
            raise InvalidCPFError(
                "O CPF informado é inválido.",
                field="cpf",
            )

        first = _calculate_check_digit(digits[:9], 10)
        second = _calculate_check_digit(digits[:10], 11)

        if digits[9] != str(first) or digits[10] != str(second):
            raise InvalidCPFError(
                "O CPF informado é inválido.",
                field="cpf",
            )

        object.__setattr__(self, "value", digits)

    def formatted(self) -> str:
        """Retorna o CPF no formato ``000.000.000-00``."""
        d = self.value
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"

    def __str__(self) -> str:
        return self.value
