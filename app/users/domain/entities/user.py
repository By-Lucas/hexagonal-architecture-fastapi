"""Entidade de domínio ``User``.

Classe Python PURA: não herda de Pydantic, SQLAlchemy ou Document. Não importa
framework algum. Toda invariante do usuário é garantida aqui, por meio de
métodos de domínio explícitos — não há setters públicos para campos críticos.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from app.shared.domain.value_objects import PhoneNumber
from app.users.domain.exceptions import (
    InactiveUserError,
    InvalidBirthDateError,
    InvalidUserNameError,
)
from app.users.domain.value_objects.cpf import CPF
from app.users.domain.value_objects.email import Email

_MIN_NAME_LENGTH = 3


def _now() -> datetime:
    return datetime.now(UTC)


def _normalize_name(raw: str) -> str:
    if raw is None or not raw.strip():
        raise InvalidUserNameError("O nome completo é obrigatório.", field="full_name")
    name = " ".join(raw.split())
    if len(name) < _MIN_NAME_LENGTH:
        raise InvalidUserNameError(
            "O nome completo deve possuir ao menos 3 caracteres.",
            field="full_name",
        )
    return name


def _validate_birth_date(birth_date: date | None, min_age_enabled: bool, min_age: int) -> None:
    if birth_date is None:
        return
    today = _now().date()
    if birth_date > today:
        raise InvalidBirthDateError(
            "A data de nascimento não pode estar no futuro.",
            field="birth_date",
        )
    if min_age_enabled:
        age = (
            today.year
            - birth_date.year
            - ((today.month, today.day) < (birth_date.month, birth_date.day))
        )
        if age < min_age:
            raise InvalidBirthDateError(
                f"O usuário deve possuir ao menos {min_age} anos.",
                field="birth_date",
            )


class User:
    """Usuário do sistema, com suas regras de negócio."""

    def __init__(
        self,
        *,
        id: UUID,
        full_name: str,
        email: Email,
        cpf: CPF,
        phone: PhoneNumber | None,
        birth_date: date | None,
        is_active: bool,
        company_id: UUID | None,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        # Atribuição direta apenas no construtor controlado / fábrica / mapper.
        self._id = id
        self._full_name = full_name
        self._email = email
        self._cpf = cpf
        self._phone = phone
        self._birth_date = birth_date
        self._is_active = is_active
        self._company_id = company_id
        self._created_at = created_at
        self._updated_at = updated_at

    # ------------------------------------------------------------------
    # Fábrica de criação (aplica todas as validações de criação)
    # ------------------------------------------------------------------
    @classmethod
    def create(
        cls,
        *,
        full_name: str,
        email: str,
        cpf: str,
        phone: str | None = None,
        birth_date: date | None = None,
        company_id: UUID | None = None,
        min_age_enabled: bool = False,
        min_age: int = 18,
    ) -> User:
        """Cria um novo usuário válido e ativo."""
        _validate_birth_date(birth_date, min_age_enabled, min_age)
        now = _now()
        return cls(
            id=uuid4(),
            full_name=_normalize_name(full_name),
            email=Email(email),
            cpf=CPF(cpf),
            phone=PhoneNumber(phone) if phone else None,
            birth_date=birth_date,
            is_active=True,
            company_id=company_id,
            created_at=now,
            updated_at=now,
        )

    # ------------------------------------------------------------------
    # Propriedades de leitura (sem setters públicos)
    # ------------------------------------------------------------------
    @property
    def id(self) -> UUID:
        return self._id

    @property
    def full_name(self) -> str:
        return self._full_name

    @property
    def email(self) -> Email:
        return self._email

    @property
    def cpf(self) -> CPF:
        return self._cpf

    @property
    def phone(self) -> PhoneNumber | None:
        return self._phone

    @property
    def birth_date(self) -> date | None:
        return self._birth_date

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def company_id(self) -> UUID | None:
        return self._company_id

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    # ------------------------------------------------------------------
    # Métodos de domínio (única forma de mutar a entidade)
    # ------------------------------------------------------------------
    def _touch(self) -> None:
        self._updated_at = _now()

    def _ensure_active(self) -> None:
        if not self._is_active:
            raise InactiveUserError()

    def change_name(self, full_name: str) -> None:
        self._ensure_active()
        self._full_name = _normalize_name(full_name)
        self._touch()

    def change_email(self, email: str) -> None:
        self._ensure_active()
        self._email = Email(email)
        self._touch()

    def change_phone(self, phone: str | None) -> None:
        self._ensure_active()
        self._phone = PhoneNumber(phone) if phone else None
        self._touch()

    def activate(self) -> None:
        if self._is_active:
            return
        self._is_active = True
        self._touch()

    def deactivate(self) -> None:
        if not self._is_active:
            return
        self._is_active = False
        self._touch()

    def assign_company(self, company_id: UUID) -> None:
        """Associa o usuário a uma empresa (deve estar ativo)."""
        self._ensure_active()
        self._company_id = company_id
        self._touch()

    def remove_company(self) -> None:
        """Remove a associação do usuário com qualquer empresa."""
        self._company_id = None
        self._touch()

    def __eq__(self, other: object) -> bool:
        return isinstance(other, User) and other._id == self._id

    def __hash__(self) -> int:
        return hash(self._id)
