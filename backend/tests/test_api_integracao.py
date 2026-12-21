import pytest
from conftest import cadastrar, login

from app.database import criar_engine


async def test_api_documentacao_e_crud(client):
    assert (await client.get("/")).json()["documentacao"] == "/docs"
    assert (await client.get("/docs")).status_code == 200
    assert (await client.get("/healthz")).json() == {"status": "ok"}

    await cadastrar(client)
    headers = await login(client)

    resposta = await client.post(
        "/tarefas/",
        json={"titulo": "Testar API"},
        headers=headers,
    )
    assert resposta.status_code == 201

    resposta = await client.get("/tarefas/", headers=headers)
    assert resposta.json()[0]["titulo"] == "Testar API"


async def test_raiz_informa_documentacao(client):
    resposta = await client.get("/")
    assert resposta.json()["documentacao"] == "/docs"


def test_configuracao_exige_postgres_quando_solicitado(monkeypatch):
    monkeypatch.setenv("REQUIRE_POSTGRES", "1")

    with pytest.raises(RuntimeError, match="REQUIRE_POSTGRES"):
        criar_engine("sqlite:///:memory:")
