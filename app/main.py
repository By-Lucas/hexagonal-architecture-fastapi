"""Ponto de entrada da aplicação FastAPI.

O FastAPI é apenas um ADAPTADOR DE ENTRADA. Aqui montamos o app, registramos
middlewares, handlers de erro e routers, e conectamos o ``Container`` (raiz de
composição) ao ciclo de vida da aplicação.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.bootstrap import build_container
from app.companies.adapters.input.http.router import router as companies_router
from app.config.settings import get_settings
from app.shared.infrastructure.logging import configure_logging
from app.shared.presentation.error_handlers import register_error_handlers
from app.shared.presentation.health import router as health_router
from app.shared.presentation.middleware import RequestContextMiddleware
from app.users.adapters.input.http.router import router as users_router

DESCRIPTION = """
API didática para demonstração de **Arquitetura Hexagonal** (Ports & Adapters)
com FastAPI, PostgreSQL e MongoDB.

* O **domínio** e os **casos de uso** não conhecem FastAPI, SQLAlchemy nem MongoDB.
* A **persistência é intercambiável** por variável de ambiente (`DATABASE_PROVIDER`).
* O mesmo caso de uso roda com PostgreSQL, MongoDB ou repositório em memória.
"""


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    container = build_container(settings)
    await container.startup()
    app.state.container = container
    try:
        yield
    finally:
        await container.shutdown()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        description=DESCRIPTION,
        version=settings.app_version,
        lifespan=lifespan,
        openapi_tags=[
            {"name": "Usuários", "description": "Gerenciamento de usuários."},
            {"name": "Empresas", "description": "Gerenciamento de empresas."},
            {"name": "Saúde", "description": "Liveness e readiness probes."},
        ],
    )

    app.add_middleware(RequestContextMiddleware)
    register_error_handlers(app)

    app.include_router(health_router)
    app.include_router(users_router, prefix=settings.api_v1_prefix)
    app.include_router(companies_router, prefix=settings.api_v1_prefix)

    return app


app = create_app()
