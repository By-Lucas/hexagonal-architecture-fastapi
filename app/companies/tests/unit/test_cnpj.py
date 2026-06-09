"""Testes unitários do objeto de valor CNPJ."""

from __future__ import annotations

import pytest

from app.companies.domain.exceptions import InvalidCNPJError
from app.companies.domain.value_objects.cnpj import CNPJ


@pytest.mark.unit
class TestCNPJ:
    def test_accepts_valid_cnpj_with_punctuation(self) -> None:
        cnpj = CNPJ("11.222.333/0001-81")
        assert cnpj.value == "11222333000181"
        assert cnpj.formatted() == "11.222.333/0001-81"

    def test_accepts_valid_cnpj_without_punctuation(self) -> None:
        assert CNPJ("11222333000181").value == "11222333000181"

    def test_rejects_wrong_length(self) -> None:
        with pytest.raises(InvalidCNPJError):
            CNPJ("123")

    def test_rejects_repeated_digits(self) -> None:
        with pytest.raises(InvalidCNPJError):
            CNPJ("11.111.111/1111-11")

    def test_rejects_invalid_check_digits(self) -> None:
        with pytest.raises(InvalidCNPJError):
            CNPJ("11.222.333/0001-82")
