"""Funções utilitárias para montar o envelope de resposta padronizado."""

from __future__ import annotations

from typing import Any

from app.shared.application.pagination import Page
from app.shared.presentation.schemas import ErrorDetail, Meta, ResponseEnvelope


def success(
    data: Any = None,
    *,
    message: str = "Operação realizada com sucesso.",
    meta: Meta | None = None,
) -> ResponseEnvelope[Any]:
    """Monta um envelope de sucesso."""
    return ResponseEnvelope[Any](
        success=True,
        message=message,
        data=data,
        errors=None,
        meta=meta,
    )


def paginated(
    items: list[Any],
    page: Page[Any],
    *,
    message: str = "Listagem realizada com sucesso.",
) -> ResponseEnvelope[Any]:
    """Monta um envelope de sucesso para listagens paginadas."""
    return ResponseEnvelope[Any](
        success=True,
        message=message,
        data=items,
        errors=None,
        meta=Meta(offset=page.offset, limit=page.limit, total=page.total),
    )


def error(
    message: str,
    errors: list[ErrorDetail],
    *,
    request_id: str | None = None,
) -> ResponseEnvelope[Any]:
    """Monta um envelope de erro."""
    return ResponseEnvelope[Any](
        success=False,
        message=message,
        data=None,
        errors=errors,
        meta=Meta(request_id=request_id) if request_id else None,
    )
