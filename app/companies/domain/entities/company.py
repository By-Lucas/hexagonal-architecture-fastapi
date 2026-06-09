"""Entidade de domínio ``Company``.

Classe Python pura. Encapsula as invariantes da empresa e expõe mutações apenas
por métodos de domínio.
"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.companies.domain.value_objects.address import Address
from app.companies.domain.value_objects.cnpj import CNPJ
from app.companies.domain.value_objects.company_name import CompanyName
from app.shared.domain.value_objects import Email, PhoneNumber


def _now() -> datetime:
    return datetime.now(UTC)


class Company:
    """Empresa cadastrada no sistema."""

    def __init__(
        self,
        *,
        id: UUID,
        legal_name: CompanyName,
        trade_name: str | None,
        cnpj: CNPJ,
        email: Email | None,
        phone: PhoneNumber | None,
        website: str | None,
        address: Address | None,
        state_registration: str | None,
        municipal_registration: str | None,
        is_active: bool,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self._id = id
        self._legal_name = legal_name
        self._trade_name = trade_name
        self._cnpj = cnpj
        self._email = email
        self._phone = phone
        self._website = website
        self._address = address
        self._state_registration = state_registration
        self._municipal_registration = municipal_registration
        self._is_active = is_active
        self._created_at = created_at
        self._updated_at = updated_at

    @classmethod
    def create(
        cls,
        *,
        legal_name: str,
        cnpj: str,
        trade_name: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        website: str | None = None,
        address: Address | None = None,
        state_registration: str | None = None,
        municipal_registration: str | None = None,
    ) -> Company:
        """Cria uma nova empresa válida e ativa."""
        now = _now()
        return cls(
            id=uuid4(),
            legal_name=CompanyName(legal_name),
            trade_name=trade_name.strip() if trade_name else None,
            cnpj=CNPJ(cnpj),
            email=Email(email) if email else None,
            phone=PhoneNumber(phone) if phone else None,
            website=website.strip() if website else None,
            address=address,
            state_registration=state_registration.strip() if state_registration else None,
            municipal_registration=(
                municipal_registration.strip() if municipal_registration else None
            ),
            is_active=True,
            created_at=now,
            updated_at=now,
        )

    # Propriedades de leitura -------------------------------------------------
    @property
    def id(self) -> UUID:
        return self._id

    @property
    def legal_name(self) -> CompanyName:
        return self._legal_name

    @property
    def trade_name(self) -> str | None:
        return self._trade_name

    @property
    def cnpj(self) -> CNPJ:
        return self._cnpj

    @property
    def email(self) -> Email | None:
        return self._email

    @property
    def phone(self) -> PhoneNumber | None:
        return self._phone

    @property
    def website(self) -> str | None:
        return self._website

    @property
    def address(self) -> Address | None:
        return self._address

    @property
    def state_registration(self) -> str | None:
        return self._state_registration

    @property
    def municipal_registration(self) -> str | None:
        return self._municipal_registration

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    # Métodos de domínio ------------------------------------------------------
    def _touch(self) -> None:
        self._updated_at = _now()

    def change_legal_name(self, legal_name: str) -> None:
        self._legal_name = CompanyName(legal_name)
        self._touch()

    def change_trade_name(self, trade_name: str | None) -> None:
        self._trade_name = trade_name.strip() if trade_name else None
        self._touch()

    def change_contact(self, *, email: str | None, phone: str | None, website: str | None) -> None:
        if email is not None:
            self._email = Email(email)
        if phone is not None:
            self._phone = PhoneNumber(phone)
        if website is not None:
            self._website = website.strip() or None
        self._touch()

    def change_address(self, address: Address) -> None:
        self._address = address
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

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Company) and other._id == self._id

    def __hash__(self) -> int:
        return hash(self._id)
