"""Reexporta o objeto de valor ``Email`` compartilhado.

Mantemos um único ``Email`` em ``shared.domain`` e o reaproveitamos aqui para
evitar duplicação de regra de validação entre domínios.
"""

from app.shared.domain.value_objects import Email, InvalidEmailError

__all__ = ["Email", "InvalidEmailError"]
