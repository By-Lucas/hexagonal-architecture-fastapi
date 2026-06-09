"""Fábricas de casos de uso de usuário para injeção no FastAPI.

Cada função monta um caso de uso a partir dos repositórios resolvidos pela
unidade de trabalho. É aqui que a porta encontra a implementação concreta —
mas a escolha de qual implementação foi feita no ``Container`` (bootstrap).
"""

from __future__ import annotations

from fastapi import Depends

from app.bootstrap import Repositories
from app.config.settings import Settings
from app.shared.presentation.dependencies import get_repositories, get_settings_dep
from app.users.application.use_cases.activate_user import ActivateUserUseCase
from app.users.application.use_cases.assign_company import (
    AssignUserToCompanyUseCase,
    RemoveUserFromCompanyUseCase,
)
from app.users.application.use_cases.create_user import CreateUserUseCase
from app.users.application.use_cases.deactivate_user import DeactivateUserUseCase
from app.users.application.use_cases.delete_user import DeleteUserUseCase
from app.users.application.use_cases.get_user import GetUserUseCase
from app.users.application.use_cases.list_users import ListUsersUseCase
from app.users.application.use_cases.update_user import UpdateUserUseCase


def get_create_user_use_case(
    repos: Repositories = Depends(get_repositories),
    settings: Settings = Depends(get_settings_dep),
) -> CreateUserUseCase:
    return CreateUserUseCase(repos.users, repos.companies, settings)


def get_get_user_use_case(
    repos: Repositories = Depends(get_repositories),
) -> GetUserUseCase:
    return GetUserUseCase(repos.users)


def get_list_users_use_case(
    repos: Repositories = Depends(get_repositories),
) -> ListUsersUseCase:
    return ListUsersUseCase(repos.users)


def get_update_user_use_case(
    repos: Repositories = Depends(get_repositories),
) -> UpdateUserUseCase:
    return UpdateUserUseCase(repos.users)


def get_activate_user_use_case(
    repos: Repositories = Depends(get_repositories),
) -> ActivateUserUseCase:
    return ActivateUserUseCase(repos.users)


def get_deactivate_user_use_case(
    repos: Repositories = Depends(get_repositories),
) -> DeactivateUserUseCase:
    return DeactivateUserUseCase(repos.users)


def get_delete_user_use_case(
    repos: Repositories = Depends(get_repositories),
) -> DeleteUserUseCase:
    return DeleteUserUseCase(repos.users)


def get_assign_company_use_case(
    repos: Repositories = Depends(get_repositories),
) -> AssignUserToCompanyUseCase:
    return AssignUserToCompanyUseCase(repos.users, repos.companies)


def get_remove_company_use_case(
    repos: Repositories = Depends(get_repositories),
) -> RemoveUserFromCompanyUseCase:
    return RemoveUserFromCompanyUseCase(repos.users)
