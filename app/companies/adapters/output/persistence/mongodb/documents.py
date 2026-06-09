"""Constantes e índices da coleção de empresas no MongoDB."""

from __future__ import annotations

from typing import Any

COLLECTION = "companies"


async def ensure_indexes(database: Any) -> None:
    """Cria o índice único de CNPJ (idempotente)."""
    collection = database[COLLECTION]
    await collection.create_index("cnpj", unique=True)
