"""Logging estruturado (JSON) com mascaramento de dados sensíveis.

CPF e CNPJ são dados sensíveis (LGPD). Este módulo oferece utilitários para
mascará-los antes de qualquer log. Nunca logamos senhas, tokens ou documentos
completos.
"""

from __future__ import annotations

import json
import logging
import re
import sys
from typing import Any

_DIGITS = re.compile(r"\D")


def mask_document(value: str | None) -> str | None:
    """Mascara CPF/CNPJ preservando apenas os últimos dígitos.

    >>> mask_document("12345678909")
    '*******8909'
    """
    if not value:
        return value
    digits = _DIGITS.sub("", value)
    if len(digits) <= 4:
        return "*" * len(digits)
    return "*" * (len(digits) - 4) + digits[-4:]


class JsonFormatter(logging.Formatter):
    """Formata cada registro de log como uma linha JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in getattr(record, "extra_fields", {}).items():
            payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    """Configura o logger raiz com saída JSON estruturada."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level.upper())


def get_logger(name: str) -> logging.Logger:
    """Atalho para ``logging.getLogger``."""
    return logging.getLogger(name)


def log_with_fields(logger: logging.Logger, level: int, message: str, **fields: Any) -> None:
    """Emite um log incluindo campos estruturados extras."""
    logger.log(level, message, extra={"extra_fields": fields})
