"""Hierarquia única de exceções da aplicação.

Estas exceções vivem na camada compartilhada e são lançadas pelo domínio e pela
aplicação. Elas NÃO conhecem HTTP: cada exceção carrega um ``http_status``
*sugerido*, mas quem traduz isso para uma resposta HTTP é o adaptador de
apresentação (``shared/presentation/error_handlers.py``).

Por que carregar ``http_status`` aqui então? É apenas um metadado de
classificação semântica (o que aconteceu), não um acoplamento ao framework web.
O domínio continua sem importar FastAPI.
"""

from __future__ import annotations

from typing import Any


class ApplicationError(Exception):
    """Raiz de todas as exceções controladas da aplicação.

    Attributes:
        code: Código estável e legível por máquina (ex.: ``INVALID_CPF``).
        message: Mensagem amigável em português para o consumidor da API.
        field: Campo relacionado ao erro, quando aplicável.
        details: Informações adicionais estruturadas e seguras de expor.
        http_status: Status HTTP sugerido para o adaptador de apresentação.
    """

    code: str = "APPLICATION_ERROR"
    http_status: int = 500

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        field: str | None = None,
        details: dict[str, Any] | None = None,
        http_status: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.field = field
        self.details = details
        if code is not None:
            self.code = code
        if http_status is not None:
            self.http_status = http_status


# ---------------------------------------------------------------------------
# Erros de domínio (regra de negócio violada) -> 422
# ---------------------------------------------------------------------------
class DomainError(ApplicationError):
    """Violação de uma regra de domínio (entidade ou objeto de valor)."""

    code = "DOMAIN_ERROR"
    http_status = 422


class BusinessRuleViolationError(DomainError):
    """Regra de negócio mais ampla foi violada em um caso de uso/entidade."""

    code = "BUSINESS_RULE_VIOLATION"


# ---------------------------------------------------------------------------
# Erros de "não encontrado" -> 404
# ---------------------------------------------------------------------------
class NotFoundError(ApplicationError):
    """Recurso solicitado não existe."""

    code = "NOT_FOUND"
    http_status = 404


# ---------------------------------------------------------------------------
# Conflitos de unicidade -> 409
# ---------------------------------------------------------------------------
class ConflictError(ApplicationError):
    """Conflito de estado, normalmente violação de unicidade."""

    code = "CONFLICT"
    http_status = 409


# ---------------------------------------------------------------------------
# Erros de infraestrutura -> 500
# ---------------------------------------------------------------------------
class InfrastructureError(ApplicationError):
    """Falha em um adaptador de saída (banco, fila, integração externa)."""

    code = "INFRASTRUCTURE_ERROR"
    http_status = 500


class ConfigurationError(ApplicationError):
    """Configuração inválida ou ausente (ex.: provedor não suportado)."""

    code = "CONFIGURATION_ERROR"
    http_status = 500


# ---------------------------------------------------------------------------
# Erros de autenticação/autorização (preparados, não usados por padrão)
# ---------------------------------------------------------------------------
class AuthenticationError(ApplicationError):
    code = "AUTHENTICATION_ERROR"
    http_status = 401


class AuthorizationError(ApplicationError):
    code = "AUTHORIZATION_ERROR"
    http_status = 403
