"""Serviços de domínio do contexto de usuários.

Serviços de domínio existem para regras que não pertencem naturalmente a uma
única entidade. Aqui não precisamos de muito: a maior parte da lógica vive na
entidade ``User`` e nos objetos de valor. Mantemos uma função utilitária para
mascarar o CPF em logs, reforçando o cuidado com dados sensíveis (LGPD).
"""

from __future__ import annotations

from app.shared.infrastructure.logging import mask_document
from app.users.domain.value_objects.cpf import CPF


def masked_cpf(cpf: CPF) -> str:
    """Retorna o CPF mascarado para uso seguro em logs."""
    return mask_document(cpf.value) or ""
