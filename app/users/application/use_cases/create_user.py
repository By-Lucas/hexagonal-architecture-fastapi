"""Caso de uso: criar usuário.

Demonstra a diferença entre regra de DOMÍNIO e regra de APLICAÇÃO:

* Domínio (na entidade/objetos de valor): CPF válido, e-mail válido, nome
  mínimo, data de nascimento não futura.
* Aplicação (aqui): unicidade de e-mail/CPF consultando o repositório,
  existência e estado da empresa, orquestração e montagem do resultado.

O caso de uso depende apenas de PORTAS (abstrações). Não conhece banco, sessão,
``commit`` nem FastAPI.
"""

from __future__ import annotations

from app.companies.application.ports.output.company_repository import CompanyRepositoryPort
from app.companies.domain.exceptions import CompanyNotFoundError, InactiveCompanyError
from app.config.settings import Settings
from app.users.application.dto.commands import CreateUserCommand
from app.users.application.dto.results import UserResult
from app.users.application.ports.input.user_use_cases import CreateUserInputPort
from app.users.application.ports.output.user_repository import UserRepositoryPort
from app.users.domain.entities.user import User
from app.users.domain.exceptions import CPFAlreadyExistsError, EmailAlreadyExistsError
from app.users.domain.value_objects.cpf import CPF
from app.users.domain.value_objects.email import Email


class CreateUserUseCase(CreateUserInputPort):
    """Orquestra a criação de um usuário."""

    def __init__(
        self,
        user_repository: UserRepositoryPort,
        company_repository: CompanyRepositoryPort,
        settings: Settings,
    ) -> None:
        self._users = user_repository
        self._companies = company_repository
        self._settings = settings

    async def execute(self, command: CreateUserCommand) -> UserResult:
        # Normaliza pelos objetos de valor antes de consultar o repositório.
        email = Email(command.email)
        cpf = CPF(command.cpf)

        # Regra de aplicação: unicidade.
        if await self._users.exists_by_email(str(email)):
            raise EmailAlreadyExistsError(str(email))
        if await self._users.exists_by_cpf(str(cpf)):
            raise CPFAlreadyExistsError()

        # Regra de aplicação: empresa deve existir e estar ativa.
        if command.company_id is not None:
            company = await self._companies.get_by_id(command.company_id)
            if company is None:
                raise CompanyNotFoundError(str(command.company_id))
            if not company.is_active:
                raise InactiveCompanyError()

        # Regra de domínio: a entidade valida a si mesma na criação.
        user = User.create(
            full_name=command.full_name,
            email=command.email,
            cpf=command.cpf,
            phone=command.phone,
            birth_date=command.birth_date,
            company_id=command.company_id,
            min_age_enabled=self._settings.user_min_age_enabled,
            min_age=self._settings.user_min_age,
        )

        saved = await self._users.save(user)
        return UserResult.from_entity(saved)
