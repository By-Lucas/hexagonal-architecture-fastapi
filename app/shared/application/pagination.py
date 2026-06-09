"""Tipos de paginação usados pelos casos de uso.

Estes são DTOs de aplicação (não conhecem HTTP nem banco). Os adaptadores de
entrada convertem query params em ``PageRequest``; os casos de uso devolvem
``Page`` que os adaptadores transformam no envelope de resposta.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TypeVar

T = TypeVar("T")

DEFAULT_LIMIT = 20
MAX_LIMIT = 100


@dataclass(frozen=True, slots=True)
class PageRequest:
    """Parâmetros de paginação de entrada."""

    offset: int = 0
    limit: int = DEFAULT_LIMIT

    def __post_init__(self) -> None:
        if self.offset < 0:
            object.__setattr__(self, "offset", 0)
        if self.limit <= 0:
            object.__setattr__(self, "limit", DEFAULT_LIMIT)
        if self.limit > MAX_LIMIT:
            object.__setattr__(self, "limit", MAX_LIMIT)


@dataclass(frozen=True, slots=True)
class Page[T]:
    """Resultado paginado retornado pelos casos de uso de listagem."""

    items: list[T] = field(default_factory=list)
    offset: int = 0
    limit: int = DEFAULT_LIMIT
    total: int = 0
