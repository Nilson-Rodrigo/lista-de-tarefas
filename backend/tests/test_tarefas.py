"""Regressão do CRUD existente e novas possibilidades de filtragem."""

from datetime import UTC, datetime

import pytest
from conftest import criar


async def test_criar_tarefa(client, cabecalho):
    tarefa = await criar(
        client, cabecalho, descricao="Revisar schemas", tags=[" Python ", "PYTHON", "api"]
    )
    assert tarefa["id"] > 0
    assert tarefa["titulo"] == "Estudar FastAPI"
    assert tarefa["descricao"] == "Revisar schemas"
    assert tarefa["concluida"] is False
    assert tarefa["tags"] == ["python", "api"]
    assert tarefa["criada_em"] and tarefa["atualizada_em"]
    assert "usuario_id" not in tarefa


async def test_listar_tarefas(client, cabecalho):
    assert (await client.get("/tarefas/", headers=cabecalho)).json() == []
    await criar(client, cabecalho, "Estudar")
    await criar(client, cabecalho, "Programar")
    resposta = await client.get("/tarefas/", headers=cabecalho)
    assert resposta.status_code == 200
    assert [t["titulo"] for t in resposta.json()] == ["Estudar", "Programar"]


async def test_consultar_tarefa(client, cabecalho):
    tarefa = await criar(client, cabecalho)
    resposta = await client.get(f"/tarefas/{tarefa['id']}", headers=cabecalho)
    assert resposta.status_code == 200
    assert resposta.json() == tarefa


async def test_atualizar_tarefa(client, cabecalho):
    tarefa = await criar(client, cabecalho, tags=["a", "b"])
    caminho = f"/tarefas/{tarefa['id']}"
    resposta = await client.put(
        caminho,
        headers=cabecalho,
        json={"titulo": "Revisado", "descricao": "Feito", "concluida": True, "tags": ["b", "c"]},
    )
    assert resposta.status_code == 200, resposta.text
    atualizada = resposta.json()
    assert atualizada["titulo"] == "Revisado"
    assert atualizada["concluida"] is True
    assert atualizada["tags"] == ["b", "c"]
    assert atualizada["criada_em"] == tarefa["criada_em"]
    assert datetime.fromisoformat(atualizada["atualizada_em"]) >= datetime.fromisoformat(
        tarefa["atualizada_em"]
    )
    reaberta = await client.put(
        caminho,
        headers=cabecalho,
        json={"titulo": "Revisado", "concluida": False, "tags": ["b", "c"]},
    )
    assert reaberta.json()["concluida"] is False


async def test_excluir_tarefa(client, cabecalho):
    tarefa = await criar(client, cabecalho, tags=["a"])
    caminho = f"/tarefas/{tarefa['id']}"
    r = await client.delete(caminho, headers=cabecalho)
    assert r.status_code == 204 and not r.content
    assert (await client.get(caminho, headers=cabecalho)).status_code == 404


@pytest.mark.parametrize("metodo", ["GET", "PUT", "DELETE"])
async def test_tarefa_inexistente(client, cabecalho, metodo):
    opcoes = {"json": {"titulo": "Teste", "concluida": True}} if metodo == "PUT" else {}
    assert (
        await client.request(metodo, "/tarefas/999999", headers=cabecalho, **opcoes)
    ).status_code == 404


@pytest.mark.parametrize(
    "dados",
    [
        {},
        {"titulo": ""},
        {"titulo": "   "},
        {"titulo": "a" * 121},
        {"titulo": "nul\x00"},
        {"titulo": "ok", "descricao": "a" * 1001},
        {"titulo": "ok", "tags": [""]},
        {"titulo": "ok", "tags": ["a" * 51]},
        {"titulo": "ok", "tags": ["a"] * 21},
        {"titulo": "ok", "usuario_id": 999},
    ],
)
async def test_entrada_invalida(client, cabecalho, dados):
    assert (await client.post("/tarefas/", headers=cabecalho, json=dados)).status_code == 422


async def test_filtragem_combinada(client, cabecalho):
    await criar(client, cabecalho, "Estudar Python", tags=["python"], concluida=True)
    await criar(client, cabecalho, "Estudar SQL", tags=["sql"], concluida=True)
    await criar(client, cabecalho, "Python exercícios", tags=["python"])
    resposta = await client.get(
        "/tarefas/",
        headers=cabecalho,
        params={"concluida": True, "tag": "PYTHON", "titulo": "ESTUDAR"},
    )
    assert [t["titulo"] for t in resposta.json()] == ["Estudar Python"]


async def test_busca_literal(client, cabecalho):
    await criar(client, cabecalho, "100% preparado")
    await criar(client, cabecalho, "100 preparado")
    r = await client.get("/tarefas/", headers=cabecalho, params={"titulo": "%"})
    assert [t["titulo"] for t in r.json()] == ["100% preparado"]


@pytest.mark.parametrize("ordem,esperado", [("asc", ["Alfa", "Zeta"]), ("desc", ["Zeta", "Alfa"])])
async def test_ordenacao(client, cabecalho, ordem, esperado):
    await criar(client, cabecalho, "Zeta")
    await criar(client, cabecalho, "Alfa")
    r = await client.get(
        "/tarefas/", headers=cabecalho, params={"ordenar_por": "titulo", "ordem": ordem}
    )
    assert [t["titulo"] for t in r.json()] == esperado


async def test_paginacao(client, cabecalho):
    await criar(client, cabecalho, "Primeira")
    await criar(client, cabecalho, "Segunda")
    resposta = await client.get("/tarefas/", headers=cabecalho, params={"offset": 1, "limite": 1})
    assert [t["titulo"] for t in resposta.json()] == ["Segunda"]


async def test_periodo(client, cabecalho):
    tarefa = await criar(client, cabecalho)
    hoje = datetime.now(UTC).date().isoformat()
    r = await client.get(
        "/tarefas/", headers=cabecalho, params={"data_inicio": hoje, "data_fim": hoje}
    )
    assert [t["id"] for t in r.json()] == [tarefa["id"]]
    r = await client.get("/tarefas/", headers=cabecalho, params={"data_fim": "2000-01-01"})
    assert r.json() == []


@pytest.mark.parametrize(
    "params",
    [
        {"data_inicio": "2026-12-21", "data_fim": "2026-12-20"},
        {"offset": -1},
        {"limite": 101},
        {"ordenar_por": "senha_hash"},
        {"ordem": "random"},
        {"desconhecido": 1},
    ],
)
async def test_filtros_invalidos(client, cabecalho, params):
    assert (await client.get("/tarefas/", headers=cabecalho, params=params)).status_code == 422


async def test_cors_local(client):
    r = await client.options(
        "/tarefas/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,authorization",
        },
    )
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "http://localhost:5173"


async def test_swagger_e_health(client):
    assert (await client.get("/docs")).status_code == 200
    assert (await client.get("/healthz")).json() == {"status": "ok"}
    schema = (await client.get("/openapi.json")).json()
    assert (
        schema["components"]["securitySchemes"]["OAuth2PasswordBearer"]["flows"]["password"][
            "tokenUrl"
        ]
        == "/auth/token"
    )


async def test_periodo_inicio_meia_noite(client, cabecalho, app):
    from sqlalchemy import text

    from app.models import Tarefa

    tarefa = await criar(client, cabecalho)
    async with app.state.session_factory() as banco:
        if banco.get_bind().dialect.name == "sqlite":
            await banco.execute(
                text("UPDATE tarefas SET criada_em='2026-01-01 00:00:00' WHERE id=:id"),
                {"id": tarefa["id"]},
            )
        else:
            objeto = await banco.get(Tarefa, tarefa["id"])
            objeto.criada_em = datetime(2026, 1, 1, tzinfo=UTC)
        await banco.commit()
    r = await client.get(
        "/tarefas/",
        headers=cabecalho,
        params={"data_inicio": "2026-01-01", "data_fim": "2026-01-01"},
    )
    assert [t["id"] for t in r.json()] == [tarefa["id"]]
