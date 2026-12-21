"""Configuração, engine assíncrona e sessão por requisição."""

import os
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import event
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool


class Settings(BaseSettings):
    database_url: SecretStr = SecretStr("sqlite:///./tarefas.db")
    jwt_secret: SecretStr | None = Field(default=None, min_length=32)
    access_token_minutes: int = Field(default=30, ge=1, le=60)
    session_max_hours: int = Field(default=8, ge=1, le=24)
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)

    def origins(self) -> list[str]:
        return [v.strip().rstrip("/") for v in self.cors_origins.split(",") if v.strip()]

    def chave_jwt(self) -> str:
        if self.jwt_secret is None:
            raise RuntimeError("Configure JWT_SECRET (mínimo de 32 caracteres).")
        return self.jwt_secret.get_secret_value()


class Base(DeclarativeBase):
    pass


def normalizar_url(database_url: str, *, async_: bool) -> URL:
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    url = make_url(database_url)
    if url.get_backend_name() == "sqlite":
        return url.set(drivername="sqlite+aiosqlite" if async_ else "sqlite")
    if url.get_backend_name() == "postgresql":
        return url.set(drivername="postgresql+psycopg")
    raise ValueError("Banco não suportado: utilize SQLite ou PostgreSQL.")


def criar_engine(database_url: str):
    url = normalizar_url(database_url, async_=True)

    if os.getenv("REQUIRE_POSTGRES") == "1" and url.get_backend_name() != "postgresql":
        raise RuntimeError("REQUIRE_POSTGRES exige PostgreSQL.")

    engine = create_async_engine(
        url, **({"poolclass": NullPool} if url.get_backend_name() == "postgresql" else {})
    )

    if url.get_backend_name() == "sqlite":

        @event.listens_for(engine.sync_engine, "connect")
        def habilitar_fk(dbapi_connection, _record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    factory: async_sessionmaker[AsyncSession] = request.app.state.session_factory
    async with factory() as session:
        yield session


Banco = Annotated[AsyncSession, Depends(get_session)]


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


Config = Annotated[Settings, Depends(get_settings)]
