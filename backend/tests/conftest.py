"""Cada teste usa banco exclusivo e migrações reais; PostgreSQL é opt-in."""

import os
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, text

from app.database import Settings, normalizar_url
from app.main import create_app

BACKEND = Path(__file__).resolve().parents[1]
CHAVE_TESTE = "apenas-para-testes-aleatorios-0123456789abcdef"


def migrar(url):
    config = Config(str(BACKEND / "alembic.ini"))
    config.attributes["database_url"] = url
    command.upgrade(config, "head")


@pytest.fixture(scope="session")
def postgres_url():
    if not os.getenv("TEST_POSTGRES"):
        yield None
        return
    informado = os.getenv("TEST_DATABASE_URL")
    if informado:
        if normalizar_url(informado, async_=False).get_backend_name() != "postgresql":
            raise ValueError("TEST_DATABASE_URL deve ser PostgreSQL exclusivo de testes")
        yield informado
        return
    from testcontainers.postgres import PostgresContainer

    with PostgresContainer("postgres:16-alpine", driver="psycopg") as postgres:
        yield postgres.get_connection_url()


@pytest.fixture
def banco_url(tmp_path, postgres_url):
    if postgres_url is None:
        url = f"sqlite:///{tmp_path / 'teste.db'}"
        migrar(url)
        yield url
        return
    # Schema descartável com nome gerado; nunca apaga tabelas de outros schemas.
    base = normalizar_url(postgres_url, async_=False)
    engine = create_engine(base)
    esquema = "teste_" + uuid4().hex
    with engine.begin() as conn:
        conn.execute(text(f'CREATE SCHEMA "{esquema}"'))
    url = base.update_query_dict({"options": f"-csearch_path={esquema}"}).render_as_string(
        hide_password=False
    )
    try:
        migrar(url)
        yield url
    finally:
        with engine.begin() as conn:
            conn.execute(text(f'DROP SCHEMA "{esquema}" CASCADE'))
        engine.dispose()


@pytest.fixture
def config(banco_url):
    return Settings(
        _env_file=None,
        database_url=banco_url,
        jwt_secret=CHAVE_TESTE,
        cors_origins="http://localhost:5173,http://127.0.0.1:5173",
    )


@pytest.fixture
async def app(config):
    aplicacao = create_app(settings=config)
    async with aplicacao.router.lifespan_context(aplicacao):
        yield aplicacao


@pytest.fixture
async def client(app):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


async def cadastrar(client, email="ana@example.com", senha="senha-de-teste-123"):
    resposta = await client.post("/usuarios/", json={"email": email, "senha": senha})
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


async def login(client, email="ana@example.com", senha="senha-de-teste-123"):
    resposta = await client.post("/auth/token", data={"username": email, "password": senha})
    assert resposta.status_code == 200, resposta.text
    return {"Authorization": "Bearer " + resposta.json()["access_token"]}


@pytest.fixture
async def usuario(client):
    return await cadastrar(client)


@pytest.fixture
async def cabecalho(client, usuario):
    return await login(client)


@pytest.fixture
async def outro(client):
    conta = await cadastrar(client, "bia@example.com")
    return conta, await login(client, "bia@example.com")


async def criar(client, cabecalho, titulo="Estudar FastAPI", **campos):
    r = await client.post("/tarefas/", json={"titulo": titulo, **campos}, headers=cabecalho)
    assert r.status_code == 201, r.text
    return r.json()
