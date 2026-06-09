"""Objeto de valor ``Address`` (endereço da empresa)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.companies.domain.exceptions import InvalidAddressError

_NON_DIGITS = re.compile(r"\D")
_DEFAULT_COUNTRY = "Brasil"


@dataclass(frozen=True, slots=True)
class Address:
    """Endereço validado. CEP normalizado para 8 dígitos; UF com 2 letras."""

    street: str
    number: str
    district: str
    city: str
    state: str
    postal_code: str
    complement: str | None = None
    country: str = _DEFAULT_COUNTRY

    def __init__(
        self,
        *,
        street: str,
        number: str,
        district: str,
        city: str,
        state: str,
        postal_code: str,
        complement: str | None = None,
        country: str | None = None,
    ) -> None:
        for field_name, value in (
            ("street", street),
            ("number", number),
            ("district", district),
            ("city", city),
        ):
            if not value or not value.strip():
                raise InvalidAddressError(
                    f"O campo de endereço '{field_name}' é obrigatório.",
                    field=field_name,
                )

        uf = (state or "").strip().upper()
        if len(uf) != 2 or not uf.isalpha():
            raise InvalidAddressError(
                "O estado (UF) deve possuir exatamente duas letras.",
                field="state",
            )

        cep = _NON_DIGITS.sub("", postal_code or "")
        if len(cep) != 8:
            raise InvalidAddressError(
                "O CEP deve possuir exatamente 8 dígitos.",
                field="postal_code",
            )

        object.__setattr__(self, "street", street.strip())
        object.__setattr__(self, "number", number.strip())
        object.__setattr__(self, "district", district.strip())
        object.__setattr__(self, "city", city.strip())
        object.__setattr__(self, "state", uf)
        object.__setattr__(self, "postal_code", cep)
        object.__setattr__(self, "complement", complement.strip() if complement else None)
        object.__setattr__(self, "country", (country or _DEFAULT_COUNTRY).strip())
