"""Serviços de domínio do contexto de empresas."""

from __future__ import annotations

from app.companies.domain.value_objects.cnpj import CNPJ
from app.shared.infrastructure.logging import mask_document


def masked_cnpj(cnpj: CNPJ) -> str:
    """Retorna o CNPJ mascarado para uso seguro em logs."""
    return mask_document(cnpj.value) or ""
