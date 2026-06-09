"""Endpoints de saúde da aplicação."""

from __future__ import annotations

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from app.bootstrap import Container
from app.shared.presentation.responses import success

router = APIRouter(tags=["Saúde"])


@router.get("/health", summary="Liveness probe")
async def health() -> dict[str, str]:
    """Indica que o processo está vivo (não checa dependências)."""
    return {"status": "ok"}


@router.get("/ready", summary="Readiness probe")
async def ready(request: Request) -> JSONResponse:
    """Verifica a conexão com o provedor de persistência configurado."""
    container: Container = request.app.state.container
    try:
        await container.check_health()
    except Exception:
        envelope = success(
            {"ready": False, "provider": container.provider.value},
            message="Dependência indisponível.",
        )
        envelope.success = False
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=envelope.model_dump(),
        )
    envelope = success(
        {"ready": True, "provider": container.provider.value},
        message="Aplicação pronta.",
    )
    return JSONResponse(status_code=status.HTTP_200_OK, content=envelope.model_dump())
