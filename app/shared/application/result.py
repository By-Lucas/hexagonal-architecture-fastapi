"""Marcadores semânticos para DTOs de resultado de casos de uso.

Casos de uso devolvem *DTOs de resultado* (dataclasses puras), nunca entidades
de domínio nem modelos de banco. ``UseCaseResult`` é apenas uma base marcadora
para tornar essa intenção explícita e pesquisável no código.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UseCaseResult:
    """Base marcadora para todos os DTOs de saída de casos de uso."""
