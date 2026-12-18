"""Banco configurável e sessões SQLAlchemy por requisição."""
from collections.abc import Generator
import os

from fastapi import Request
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session
from sqlalchemy.pool import NullPool


class Settings(BaseSettings):
    database_url: str = "sqlite:///./tarefas.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def origins(self) -> list[str]:
        return [origin.strip().rstrip("/") for origin in self.cors_origins.split(",") if origin.strip()]


class Base(DeclarativeBase):
    pass


def criar_engine(database_url: str):
    # URLs fornecidas pelo Neon e outros provedores podem começar com postgres://.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    url = make_url(database_url)
    if url.drivername == "postgresql":
        url = url.set(drivername="postgresql+psycopg")
    if (os.getenv("VERCEL") or os.getenv("REQUIRE_POSTGRES") == "1") and url.get_backend_name() == "sqlite":
        raise RuntimeError("Em produção configure DATABASE_URL com PostgreSQL persistente.")
    if url.get_backend_name() == "sqlite":
        return create_engine(url, connect_args={"check_same_thread": False})
    # O pool gerenciado pelo provedor evita abrir muitas conexões em funções serverless.
    return create_engine(url, poolclass=NullPool)


def get_session(request: Request) -> Generator[Session, None, None]:
    with Session(request.app.state.engine) as session:
        yield session
