"""Configurações da aplicação carregadas a partir de variáveis de ambiente.

Esta é a *única* fonte de configuração técnica do projeto. O domínio e os casos
de uso não conhecem esta classe: ela vive na borda (infraestrutura/composition
root) e é usada apenas pelo bootstrap para escolher e configurar adaptadores.
"""

from __future__ import annotations

from enum import StrEnum
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseProvider(StrEnum):
    """Provedores de persistência suportados pelo composition root."""

    POSTGRES = "postgres"
    MONGODB = "mongodb"
    MEMORY = "memory"


class Settings(BaseSettings):
    """Configurações tipadas e validadas da aplicação."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Aplicação
    app_name: str = "Hexagonal Architecture API"
    app_env: str = "development"
    app_debug: bool = True
    app_version: str = "1.0.0"

    # Provedor de persistência
    database_provider: DatabaseProvider = DatabaseProvider.MEMORY

    # PostgreSQL
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "hexagonal_db"
    postgres_user: str = "hexagonal_user"
    postgres_password: str = "hexagonal_password"
    postgres_echo: bool = False

    # MongoDB
    mongodb_host: str = "localhost"
    mongodb_port: int = 27017
    mongodb_database: str = "hexagonal_db"
    mongodb_user: str = "hexagonal_user"
    mongodb_password: str = "hexagonal_password"

    # API
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    # Regras de negócio configuráveis
    user_min_age_enabled: bool = False
    user_min_age: int = Field(default=18, ge=0, le=150)

    @property
    def postgres_dsn(self) -> str:
        """DSN assíncrono para SQLAlchemy + asyncpg."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def postgres_sync_dsn(self) -> str:
        """DSN síncrono usado pelo Alembic."""
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def mongodb_uri(self) -> str:
        """URI de conexão com o MongoDB."""
        return (
            f"mongodb://{self.mongodb_user}:{self.mongodb_password}"
            f"@{self.mongodb_host}:{self.mongodb_port}"
        )


@lru_cache
def get_settings() -> Settings:
    """Retorna uma instância cacheada das configurações."""
    return Settings()
