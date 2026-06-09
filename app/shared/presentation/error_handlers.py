"""Handlers globais que traduzem exceções em respostas HTTP padronizadas.

Esta é a fronteira onde exceções de domínio/aplicação (que não conhecem HTTP)
viram respostas HTTP. Nenhuma stack trace ou detalhe interno de banco é
exposto ao cliente.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.shared.domain.exceptions import ApplicationError
from app.shared.infrastructure.logging import log_with_fields
from app.shared.presentation.responses import error
from app.shared.presentation.schemas import ErrorDetail

logger = logging.getLogger("app.errors")


def _request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


async def application_error_handler(request: Request, exc: ApplicationError) -> JSONResponse:
    """Converte qualquer ``ApplicationError`` no envelope de erro."""
    request_id = _request_id(request)
    log_with_fields(
        logger,
        logging.WARNING if exc.http_status < 500 else logging.ERROR,
        "Erro tratado na aplicação",
        request_id=request_id,
        code=exc.code,
        http_status=exc.http_status,
        path=request.url.path,
    )
    envelope = error(
        message=exc.message,
        errors=[
            ErrorDetail(
                code=exc.code,
                field=exc.field,
                message=exc.message,
                details=exc.details,
            )
        ],
        request_id=request_id,
    )
    return JSONResponse(status_code=exc.http_status, content=envelope.model_dump())


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Converte erros de validação do Pydantic/FastAPI (422)."""
    request_id = _request_id(request)
    details = [
        ErrorDetail(
            code="VALIDATION_ERROR",
            field=".".join(str(p) for p in err["loc"] if p != "body"),
            message=err["msg"],
            details=None,
        )
        for err in exc.errors()
    ]
    envelope = error(
        message="A requisição contém dados inválidos.",
        errors=details,
        request_id=request_id,
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=envelope.model_dump(),
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Rede de segurança para exceções inesperadas (500), sem vazar detalhes."""
    request_id = _request_id(request)
    logger.exception("Erro não tratado", extra={"extra_fields": {"request_id": request_id}})
    envelope = error(
        message="Ocorreu um erro interno inesperado.",
        errors=[
            ErrorDetail(
                code="INTERNAL_SERVER_ERROR",
                field=None,
                message="Ocorreu um erro interno inesperado.",
                details=None,
            )
        ],
        request_id=request_id,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=envelope.model_dump(),
    )


def register_error_handlers(app: FastAPI) -> None:
    """Registra todos os handlers no app FastAPI."""
    app.add_exception_handler(ApplicationError, application_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, validation_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_error_handler)
