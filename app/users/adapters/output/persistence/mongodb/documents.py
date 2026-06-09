"""Definições e constantes de documentos MongoDB para usuários.

O MongoDB é schemaless, mas centralizamos aqui o nome da coleção e a criação de
índices únicos. Um documento aqui é apenas um ``dict`` — nunca a entidade de
domínio.
"""

from __future__ import annotations

from typing import Any

COLLECTION = "users"


async def ensure_indexes(database: Any) -> None:
    """Cria os índices únicos de e-mail e CPF (idempotente)."""
    collection = database[COLLECTION]
    await collection.create_index("email", unique=True)
    await collection.create_index("cpf", unique=True)
    await collection.create_index("company_id")
