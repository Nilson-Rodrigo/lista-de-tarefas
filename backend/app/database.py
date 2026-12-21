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
    cors_origins: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def origins(self) -> list[str]:
        return [origin.strip().rstrip("/") for origin in self.cors_origins.split(",") if origin.strip()]


class Base(DeclarativeBase):
    pass


def criar_engine(database_url: str):
    # Aceita a forma curta da URL do PostgreSQL.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    url = make_url(database_url)
    if url.drivername == "postgresql":
        url = url.set(drivername="postgresql+psycopg")
    if url.get_backend_name() == "sqlite" and os.getenv("REQUIRE_POSTGRES") == "1":
        raise RuntimeError("SQLite não pode ser usado quando REQUIRE_POSTGRES=1.")
    if url.get_backend_name() == "sqlite":
        return create_engine(url, connect_args={"check_same_thread": False})
    return create_engine(url, poolclass=NullPool)


def get_session(request: Request) -> Generator[Session, None, None]:
    with Session(request.app.state.engine) as session:
        yield session
