"""Testes unitários do objeto de valor Email."""

from __future__ import annotations

import pytest

from app.shared.domain.value_objects import Email, InvalidEmailError


@pytest.mark.unit
class TestEmail:
    def test_normalizes_to_lowercase(self) -> None:
        assert str(Email("USER@EXAMPLE.COM")) == "user@example.com"

    def test_strips_whitespace(self) -> None:
        assert str(Email("  user@example.com  ")) == "user@example.com"

    @pytest.mark.parametrize("value", ["invalid", "a@b", "@example.com", "", "user@.com"])
    def test_rejects_invalid(self, value: str) -> None:
        with pytest.raises(InvalidEmailError):
            Email(value)
