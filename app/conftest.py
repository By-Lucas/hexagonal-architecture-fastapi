"""Fixtures compartilhadas de teste."""

from __future__ import annotations

import os
from collections.abc import AsyncIterator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient


@pytest_asyncio.fixture
async def memory_client() -> AsyncIterator[AsyncClient]:
    """Cliente HTTP contra a aplicação real usando o provedor em memória."""
    os.environ["DATABASE_PROVIDER"] = "memory"
    # Recria as settings cacheadas e o app já com o provedor de memória.
    from app.config.settings import get_settings

    get_settings.cache_clear()
    from app.main import create_app

    app = create_app()
    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as client:
            yield client
