"""Testes unitários do objeto de valor CPF (regra de domínio pura)."""

from __future__ import annotations

import pytest

from app.users.domain.exceptions import InvalidCPFError
from app.users.domain.value_objects.cpf import CPF


@pytest.mark.unit
class TestCPF:
    def test_accepts_valid_cpf_with_punctuation(self) -> None:
        cpf = CPF("529.982.247-25")
        assert cpf.value == "52998224725"
        assert cpf.formatted() == "529.982.247-25"

    def test_accepts_valid_cpf_without_punctuation(self) -> None:
        assert CPF("52998224725").value == "52998224725"

    def test_rejects_wrong_length(self) -> None:
        with pytest.raises(InvalidCPFError):
            CPF("123")

    def test_rejects_repeated_digits(self) -> None:
        with pytest.raises(InvalidCPFError):
            CPF("111.111.111-11")

    def test_rejects_invalid_check_digits(self) -> None:
        with pytest.raises(InvalidCPFError):
            CPF("529.982.247-26")

    def test_rejects_empty(self) -> None:
        with pytest.raises(InvalidCPFError):
            CPF("")
