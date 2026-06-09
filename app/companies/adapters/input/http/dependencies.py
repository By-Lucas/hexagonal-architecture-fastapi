"""Fábricas de casos de uso de empresa para injeção no FastAPI."""

from __future__ import annotations

from fastapi import Depends

from app.bootstrap import Repositories
from app.companies.application.use_cases.activate_company import (
    ActivateCompanyUseCase,
    DeactivateCompanyUseCase,
)
from app.companies.application.use_cases.create_company import CreateCompanyUseCase
from app.companies.application.use_cases.delete_company import DeleteCompanyUseCase
from app.companies.application.use_cases.get_company import GetCompanyUseCase
from app.companies.application.use_cases.list_companies import ListCompaniesUseCase
from app.companies.application.use_cases.list_company_users import ListCompanyUsersUseCase
from app.companies.application.use_cases.update_company import UpdateCompanyUseCase
from app.shared.presentation.dependencies import get_repositories


def get_create_company_use_case(
    repos: Repositories = Depends(get_repositories),
) -> CreateCompanyUseCase:
    return CreateCompanyUseCase(repos.companies)


def get_get_company_use_case(
    repos: Repositories = Depends(get_repositories),
) -> GetCompanyUseCase:
    return GetCompanyUseCase(repos.companies)


def get_list_companies_use_case(
    repos: Repositories = Depends(get_repositories),
) -> ListCompaniesUseCase:
    return ListCompaniesUseCase(repos.companies)


def get_update_company_use_case(
    repos: Repositories = Depends(get_repositories),
) -> UpdateCompanyUseCase:
    return UpdateCompanyUseCase(repos.companies)


def get_activate_company_use_case(
    repos: Repositories = Depends(get_repositories),
) -> ActivateCompanyUseCase:
    return ActivateCompanyUseCase(repos.companies)


def get_deactivate_company_use_case(
    repos: Repositories = Depends(get_repositories),
) -> DeactivateCompanyUseCase:
    return DeactivateCompanyUseCase(repos.companies)


def get_delete_company_use_case(
    repos: Repositories = Depends(get_repositories),
) -> DeleteCompanyUseCase:
    return DeleteCompanyUseCase(repos.companies)


def get_list_company_users_use_case(
    repos: Repositories = Depends(get_repositories),
) -> ListCompanyUsersUseCase:
    return ListCompanyUsersUseCase(repos.companies, repos.users)
