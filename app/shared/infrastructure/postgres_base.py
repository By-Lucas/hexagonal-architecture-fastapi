"""Base declarativa única do SQLAlchemy.

Todos os modelos ORM herdam desta ``Base`` para que o Alembic enxergue um único
``metadata`` com todas as tabelas. Este módulo só é importado quando o provedor
``postgres`` está ativo (ou pelas migrations).
"""

from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base declarativa compartilhada por todos os modelos ORM."""


def import_all_models() -> None:
    """Importa todos os módulos de modelos para registrá-los no ``metadata``.

    Usado pelo ``env.py`` do Alembic e pela criação automática de schema.
    """
    from app.companies.adapters.output.persistence.postgres import (
        models as _companies,  # noqa: F401
    )
    from app.users.adapters.output.persistence.postgres import models as _users  # noqa: F401
