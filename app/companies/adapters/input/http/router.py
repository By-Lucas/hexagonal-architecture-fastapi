"""Adaptador de ENTRADA HTTP para empresas."""

from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.companies.adapters.input.http import dependencies as deps
from app.companies.adapters.input.http.schemas import (
    CompanyResponse,
    CreateCompanyRequest,
    UpdateCompanyRequest,
)
from app.companies.application.dto.commands import (
    AddressData,
    CreateCompanyCommand,
    UpdateCompanyCommand,
)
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
from app.shared.application.pagination import PageRequest
from app.shared.presentation.responses import paginated, success
from app.shared.presentation.schemas import ResponseEnvelope
from app.users.adapters.input.http.schemas import UserResponse

router = APIRouter(prefix="/companies", tags=["Empresas"])

_COMMON_ERRORS: dict[int | str, dict[str, Any]] = {
    404: {"description": "Recurso não encontrado"},
    409: {"description": "Conflito de unicidade"},
    422: {"description": "Regra de negócio ou payload inválido"},
    500: {"description": "Erro interno"},
}


def _to_address_data(schema: object) -> AddressData | None:
    if schema is None:
        return None
    s = schema  # AddressSchema
    return AddressData(
        street=s.street,  # type: ignore[attr-defined]
        number=s.number,  # type: ignore[attr-defined]
        district=s.district,  # type: ignore[attr-defined]
        city=s.city,  # type: ignore[attr-defined]
        state=s.state,  # type: ignore[attr-defined]
        postal_code=s.postal_code,  # type: ignore[attr-defined]
        complement=s.complement,  # type: ignore[attr-defined]
        country=s.country,  # type: ignore[attr-defined]
    )


@router.post(
    "",
    response_model=ResponseEnvelope[CompanyResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Criar empresa",
    description="Cria uma nova empresa. Valida CNPJ, razão social e endereço.",
    responses={**_COMMON_ERRORS},
)
async def create_company(
    payload: CreateCompanyRequest,
    use_case: Annotated[CreateCompanyUseCase, Depends(deps.get_create_company_use_case)],
) -> ResponseEnvelope[CompanyResponse]:
    command = CreateCompanyCommand(
        legal_name=payload.legal_name,
        cnpj=payload.cnpj,
        trade_name=payload.trade_name,
        email=payload.email,
        phone=payload.phone,
        website=payload.website,
        state_registration=payload.state_registration,
        municipal_registration=payload.municipal_registration,
        address=_to_address_data(payload.address),
    )
    result = await use_case.execute(command)
    return success(CompanyResponse.from_result(result), message="Empresa criada com sucesso.")


@router.get(
    "",
    response_model=ResponseEnvelope[list[CompanyResponse]],
    summary="Listar empresas",
)
async def list_companies(
    use_case: Annotated[ListCompaniesUseCase, Depends(deps.get_list_companies_use_case)],
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> ResponseEnvelope[list[CompanyResponse]]:
    page = await use_case.execute(PageRequest(offset=offset, limit=limit))
    items = [CompanyResponse.from_result(r) for r in page.items]
    return paginated(items, page, message="Empresas listadas com sucesso.")


@router.get(
    "/{company_id}",
    response_model=ResponseEnvelope[CompanyResponse],
    summary="Consultar empresa por ID",
    responses={**_COMMON_ERRORS},
)
async def get_company(
    company_id: UUID,
    use_case: Annotated[GetCompanyUseCase, Depends(deps.get_get_company_use_case)],
) -> ResponseEnvelope[CompanyResponse]:
    result = await use_case.by_id(company_id)
    return success(CompanyResponse.from_result(result), message="Empresa encontrada.")


@router.patch(
    "/{company_id}",
    response_model=ResponseEnvelope[CompanyResponse],
    summary="Atualizar empresa",
    responses={**_COMMON_ERRORS},
)
async def update_company(
    company_id: UUID,
    payload: UpdateCompanyRequest,
    use_case: Annotated[UpdateCompanyUseCase, Depends(deps.get_update_company_use_case)],
) -> ResponseEnvelope[CompanyResponse]:
    command = UpdateCompanyCommand(
        company_id=company_id,
        legal_name=payload.legal_name,
        trade_name=payload.trade_name,
        email=payload.email,
        phone=payload.phone,
        website=payload.website,
        address=_to_address_data(payload.address),
    )
    result = await use_case.execute(command)
    return success(CompanyResponse.from_result(result), message="Empresa atualizada com sucesso.")


@router.delete(
    "/{company_id}",
    response_model=ResponseEnvelope[None],
    summary="Excluir empresa",
    responses={**_COMMON_ERRORS},
)
async def delete_company(
    company_id: UUID,
    use_case: Annotated[DeleteCompanyUseCase, Depends(deps.get_delete_company_use_case)],
) -> ResponseEnvelope[None]:
    await use_case.execute(company_id)
    return success(None, message="Empresa excluída com sucesso.")


@router.post(
    "/{company_id}/activate",
    response_model=ResponseEnvelope[CompanyResponse],
    summary="Ativar empresa",
    responses={**_COMMON_ERRORS},
)
async def activate_company(
    company_id: UUID,
    use_case: Annotated[ActivateCompanyUseCase, Depends(deps.get_activate_company_use_case)],
) -> ResponseEnvelope[CompanyResponse]:
    result = await use_case.execute(company_id)
    return success(CompanyResponse.from_result(result), message="Empresa ativada com sucesso.")


@router.post(
    "/{company_id}/deactivate",
    response_model=ResponseEnvelope[CompanyResponse],
    summary="Desativar empresa",
    responses={**_COMMON_ERRORS},
)
async def deactivate_company(
    company_id: UUID,
    use_case: Annotated[DeactivateCompanyUseCase, Depends(deps.get_deactivate_company_use_case)],
) -> ResponseEnvelope[CompanyResponse]:
    result = await use_case.execute(company_id)
    return success(CompanyResponse.from_result(result), message="Empresa desativada com sucesso.")


@router.get(
    "/{company_id}/users",
    response_model=ResponseEnvelope[list[UserResponse]],
    summary="Listar usuários de uma empresa",
    responses={**_COMMON_ERRORS},
)
async def list_company_users(
    company_id: UUID,
    use_case: Annotated[ListCompanyUsersUseCase, Depends(deps.get_list_company_users_use_case)],
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> ResponseEnvelope[list[UserResponse]]:
    page = await use_case.execute(company_id, PageRequest(offset=offset, limit=limit))
    items = [UserResponse.from_result(r) for r in page.items]
    return paginated(items, page, message="Usuários da empresa listados com sucesso.")
