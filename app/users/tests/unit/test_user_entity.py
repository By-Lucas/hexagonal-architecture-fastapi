"""Testes unitários da entidade de domínio User."""

from __future__ import annotations

from datetime import date, timedelta
from uuid import uuid4

import pytest

from app.users.domain.entities.user import User
from app.users.domain.exceptions import (
    InactiveUserError,
    InvalidBirthDateError,
    InvalidUserNameError,
)


def _make_user() -> User:
    return User.create(full_name="Lucas Silva", email="lucas@example.com", cpf="52998224725")


@pytest.mark.unit
class TestUserEntity:
    def test_create_is_active_by_default(self) -> None:
        user = _make_user()
        assert user.is_active is True
        assert str(user.email) == "lucas@example.com"

    def test_name_must_have_min_length(self) -> None:
        with pytest.raises(InvalidUserNameError):
            User.create(full_name="ab", email="a@b.com", cpf="52998224725")

    def test_name_cannot_be_only_spaces(self) -> None:
        with pytest.raises(InvalidUserNameError):
            User.create(full_name="     ", email="a@b.com", cpf="52998224725")

    def test_future_birth_date_is_rejected(self) -> None:
        future = date.today() + timedelta(days=1)
        with pytest.raises(InvalidBirthDateError):
            User.create(
                full_name="Lucas Silva",
                email="a@b.com",
                cpf="52998224725",
                birth_date=future,
            )

    def test_min_age_rule_when_enabled(self) -> None:
        young = date.today() - timedelta(days=365 * 10)
        with pytest.raises(InvalidBirthDateError):
            User.create(
                full_name="Lucas Silva",
                email="a@b.com",
                cpf="52998224725",
                birth_date=young,
                min_age_enabled=True,
                min_age=18,
            )

    def test_deactivate_and_activate(self) -> None:
        user = _make_user()
        user.deactivate()
        assert user.is_active is False
        user.activate()
        assert user.is_active is True

    def test_inactive_user_cannot_change_name(self) -> None:
        user = _make_user()
        user.deactivate()
        with pytest.raises(InactiveUserError):
            user.change_name("Outro Nome")

    def test_assign_and_remove_company(self) -> None:
        user = _make_user()
        company_id = uuid4()
        user.assign_company(company_id)
        assert user.company_id == company_id
        user.remove_company()
        assert user.company_id is None
