"""Portas de ENTRADA do contexto de usuários.

Uma porta de entrada é o contrato que o mundo externo (adaptadores de entrada
como o router FastAPI) usa para acionar a aplicação. Definimos uma interface
por caso de uso. Os adaptadores de entrada dependem destas abstrações, não das
classes concretas — facilitando substituição e teste.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from app.shared.application.pagination import Page, PageRequest
from app.users.application.dto.commands import CreateUserCommand, UpdateUserCommand
from app.users.application.dto.results import UserResult


class CreateUserInputPort(ABC):
    @abstractmethod
    async def execute(self, command: CreateUserCommand) -> UserResult: ...


class GetUserInputPort(ABC):
    @abstractmethod
    async def by_id(self, user_id: UUID) -> UserResult: ...

    @abstractmethod
    async def by_email(self, email: str) -> UserResult: ...


class ListUsersInputPort(ABC):
    @abstractmethod
    async def execute(self, page: PageRequest) -> Page[UserResult]: ...


class UpdateUserInputPort(ABC):
    @abstractmethod
    async def execute(self, command: UpdateUserCommand) -> UserResult: ...


class ActivateUserInputPort(ABC):
    @abstractmethod
    async def execute(self, user_id: UUID) -> UserResult: ...


class DeactivateUserInputPort(ABC):
    @abstractmethod
    async def execute(self, user_id: UUID) -> UserResult: ...


class DeleteUserInputPort(ABC):
    @abstractmethod
    async def execute(self, user_id: UUID) -> None: ...


class AssignUserToCompanyInputPort(ABC):
    @abstractmethod
    async def execute(self, user_id: UUID, company_id: UUID) -> UserResult: ...


class RemoveUserFromCompanyInputPort(ABC):
    @abstractmethod
    async def execute(self, user_id: UUID) -> UserResult: ...
