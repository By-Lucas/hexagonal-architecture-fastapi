"""Schemas Pydantic do envelope único de resposta da API.

Estes schemas pertencem exclusivamente à camada de apresentação (adaptador de
entrada HTTP). O domínio e os casos de uso jamais os importam.
"""

from __future__ import annotations

from typing import Any, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorDetail(BaseModel):
    """Detalhe individual de um erro."""

    code: str = Field(..., examples=["INVALID_CPF"])
    field: str | None = Field(default=None, examples=["cpf"])
    message: str = Field(..., examples=["O CPF informado é inválido."])
    details: dict[str, Any] | None = Field(default=None)


class Meta(BaseModel):
    """Metadados opcionais (paginação, request_id, etc.)."""

    offset: int | None = None
    limit: int | None = None
    total: int | None = None
    request_id: str | None = None


class ResponseEnvelope[T](BaseModel):
    """Envelope padrão de todas as respostas da API."""

    success: bool = Field(..., examples=[True])
    message: str = Field(..., examples=["Operação realizada com sucesso."])
    data: T | None = None
    errors: list[ErrorDetail] | None = None
    meta: Meta | None = None
