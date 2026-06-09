"""Dependências comuns do FastAPI (acesso ao container e à unidade de trabalho).

A camada HTTP é um ADAPTADOR DE ENTRADA. Aqui ela obtém o ``Container`` (raiz de
composição) guardado em ``app.state`` e abre uma unidade de trabalho por
requisição. As fábricas de casos de uso por módulo dependem destas funções.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from fastapi import Request

from app.bootstrap import Container, Repositories
from app.config.settings import Settings


def get_container(request: Request) -> Container:
    container: Container = request.app.state.container
    return container


def get_settings_dep(request: Request) -> Settings:
    container: Container = request.app.state.container
    return container.settings


async def get_repositories(request: Request) -> AsyncIterator[Repositories]:
    """Abre a unidade de trabalho e entrega os repositórios resolvidos."""
    container: Container = request.app.state.container
    async with container.repositories() as repos:
        yield repos
