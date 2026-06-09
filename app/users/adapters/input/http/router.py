"""Adaptador de ENTRADA HTTP para usuários.

Responsabilidades do router (e SOMENTE estas):
1. Receber a requisição e validar o payload (Pydantic).
2. Converter o payload em um *comando* de aplicação.
3. Chamar o caso de uso (porta de entrada).
4. Converter o resultado no envelope de resposta.

Não há regra de negócio aqui, nem acesso a banco, nem query.
"""

from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.shared.application.pagination import PageRequest
from app.shared.presentation.responses import paginated, success
from app.shared.presentation.schemas import ResponseEnvelope
from app.users.adapters.input.http import dependencies as deps
from app.users.adapters.input.http.schemas import (
    CreateUserRequest,
    UpdateUserRequest,
    UserResponse,
)
from app.users.application.dto.commands import CreateUserCommand, UpdateUserCommand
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

router = APIRouter(prefix="/users", tags=["Usuários"])

_COMMON_ERRORS: dict[int | str, dict[str, Any]] = {
    404: {"description": "Recurso não encontrado"},
    409: {"description": "Conflito de unicidade"},
    422: {"description": "Regra de negócio ou payload inválido"},
    500: {"description": "Erro interno"},
}


@router.post(
    "",
    response_model=ResponseEnvelope[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Criar usuário",
    description="Cria um novo usuário. Valida CPF, e-mail e unicidade.",
    responses={**_COMMON_ERRORS},
)
async def create_user(
    payload: CreateUserRequest,
    use_case: Annotated[CreateUserUseCase, Depends(deps.get_create_user_use_case)],
) -> ResponseEnvelope[UserResponse]:
    command = CreateUserCommand(
        full_name=payload.full_name,
        email=payload.email,
        cpf=payload.cpf,
        phone=payload.phone,
        birth_date=payload.birth_date,
        company_id=payload.company_id,
    )
    result = await use_case.execute(command)
    return success(
        UserResponse.from_result(result),
        message="Usuário criado com sucesso.",
    )


@router.get(
    "",
    response_model=ResponseEnvelope[list[UserResponse]],
    summary="Listar usuários",
    description="Lista usuários de forma paginada.",
)
async def list_users(
    use_case: Annotated[ListUsersUseCase, Depends(deps.get_list_users_use_case)],
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> ResponseEnvelope[list[UserResponse]]:
    page = await use_case.execute(PageRequest(offset=offset, limit=limit))
    items = [UserResponse.from_result(r) for r in page.items]
    return paginated(items, page, message="Usuários listados com sucesso.")


@router.get(
    "/{user_id}",
    response_model=ResponseEnvelope[UserResponse],
    summary="Consultar usuário por ID",
    responses={**_COMMON_ERRORS},
)
async def get_user(
    user_id: UUID,
    use_case: Annotated[GetUserUseCase, Depends(deps.get_get_user_use_case)],
) -> ResponseEnvelope[UserResponse]:
    result = await use_case.by_id(user_id)
    return success(UserResponse.from_result(result), message="Usuário encontrado.")


@router.patch(
    "/{user_id}",
    response_model=ResponseEnvelope[UserResponse],
    summary="Atualizar usuário",
    responses={**_COMMON_ERRORS},
)
async def update_user(
    user_id: UUID,
    payload: UpdateUserRequest,
    use_case: Annotated[UpdateUserUseCase, Depends(deps.get_update_user_use_case)],
) -> ResponseEnvelope[UserResponse]:
    command = UpdateUserCommand(
        user_id=user_id,
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
    )
    result = await use_case.execute(command)
    return success(UserResponse.from_result(result), message="Usuário atualizado com sucesso.")


@router.delete(
    "/{user_id}",
    response_model=ResponseEnvelope[None],
    summary="Excluir usuário",
    responses={**_COMMON_ERRORS},
)
async def delete_user(
    user_id: UUID,
    use_case: Annotated[DeleteUserUseCase, Depends(deps.get_delete_user_use_case)],
) -> ResponseEnvelope[None]:
    await use_case.execute(user_id)
    return success(None, message="Usuário excluído com sucesso.")


@router.post(
    "/{user_id}/activate",
    response_model=ResponseEnvelope[UserResponse],
    summary="Ativar usuário",
    responses={**_COMMON_ERRORS},
)
async def activate_user(
    user_id: UUID,
    use_case: Annotated[ActivateUserUseCase, Depends(deps.get_activate_user_use_case)],
) -> ResponseEnvelope[UserResponse]:
    result = await use_case.execute(user_id)
    return success(UserResponse.from_result(result), message="Usuário ativado com sucesso.")


@router.post(
    "/{user_id}/deactivate",
    response_model=ResponseEnvelope[UserResponse],
    summary="Desativar usuário",
    responses={**_COMMON_ERRORS},
)
async def deactivate_user(
    user_id: UUID,
    use_case: Annotated[DeactivateUserUseCase, Depends(deps.get_deactivate_user_use_case)],
) -> ResponseEnvelope[UserResponse]:
    result = await use_case.execute(user_id)
    return success(UserResponse.from_result(result), message="Usuário desativado com sucesso.")


@router.post(
    "/{user_id}/company/{company_id}",
    response_model=ResponseEnvelope[UserResponse],
    summary="Associar usuário a uma empresa",
    description="Associa o usuário a uma empresa existente e ativa.",
    responses={**_COMMON_ERRORS},
)
async def assign_company(
    user_id: UUID,
    company_id: UUID,
    use_case: Annotated[AssignUserToCompanyUseCase, Depends(deps.get_assign_company_use_case)],
) -> ResponseEnvelope[UserResponse]:
    result = await use_case.execute(user_id, company_id)
    return success(UserResponse.from_result(result), message="Usuário associado à empresa.")


@router.delete(
    "/{user_id}/company",
    response_model=ResponseEnvelope[UserResponse],
    summary="Remover usuário de sua empresa",
    responses={**_COMMON_ERRORS},
)
async def remove_company(
    user_id: UUID,
    use_case: Annotated[RemoveUserFromCompanyUseCase, Depends(deps.get_remove_company_use_case)],
) -> ResponseEnvelope[UserResponse]:
    result = await use_case.execute(user_id)
    return success(UserResponse.from_result(result), message="Usuário removido da empresa.")
