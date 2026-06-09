"""Adaptador de saída de eventos (exemplo simples).

Demonstra que portas de saída não se limitam a banco de dados: publicar um
evento de domínio (ex.: ``UserCreated``) também é uma porta de saída. Aqui usamos
uma implementação que apenas registra o evento em log, mas a interface poderia
ser satisfeita por Kafka, RabbitMQ, SNS, etc., sem tocar nos casos de uso.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

from app.shared.infrastructure.logging import log_with_fields

logger = logging.getLogger("app.events")


class EventPublisherPort(ABC):
    """Porta de saída para publicação de eventos de domínio."""

    @abstractmethod
    async def publish(self, event_name: str, payload: dict[str, Any]) -> None: ...


class LoggingEventPublisher(EventPublisherPort):
    """Implementação que apenas registra o evento (placeholder de broker real)."""

    async def publish(self, event_name: str, payload: dict[str, Any]) -> None:
        log_with_fields(logger, logging.INFO, "Evento publicado", event=event_name, **payload)
