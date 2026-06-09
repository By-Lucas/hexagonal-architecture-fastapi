"""Objeto de valor ``CNPJ`` com validação dos dígitos verificadores."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.companies.domain.exceptions import InvalidCNPJError

_NON_DIGITS = re.compile(r"\D")
_FIRST_WEIGHTS = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
_SECOND_WEIGHTS = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]


def _check_digit(digits: str, weights: list[int]) -> int:
    total = sum(int(d) * w for d, w in zip(digits, weights, strict=True))
    remainder = total % 11
    return 0 if remainder < 2 else 11 - remainder


@dataclass(frozen=True, slots=True)
class CNPJ:
    """CNPJ brasileiro validado e normalizado (14 dígitos)."""

    value: str

    def __init__(self, raw: str) -> None:
        if raw is None or not str(raw).strip():
            raise InvalidCNPJError("O CNPJ é obrigatório.", field="cnpj")

        digits = _NON_DIGITS.sub("", str(raw))

        if len(digits) != 14:
            raise InvalidCNPJError(
                "O CNPJ deve conter exatamente 14 dígitos.",
                field="cnpj",
            )

        if digits == digits[0] * 14:
            raise InvalidCNPJError("O CNPJ informado é inválido.", field="cnpj")

        first = _check_digit(digits[:12], _FIRST_WEIGHTS)
        second = _check_digit(digits[:13], _SECOND_WEIGHTS)

        if digits[12] != str(first) or digits[13] != str(second):
            raise InvalidCNPJError("O CNPJ informado é inválido.", field="cnpj")

        object.__setattr__(self, "value", digits)

    def formatted(self) -> str:
        """Retorna o CNPJ no formato ``00.000.000/0000-00``."""
        d = self.value
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}"

    def __str__(self) -> str:
        return self.value
