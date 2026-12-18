import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    # Banco temporário e independente do banco usado no desenvolvimento.
    with TestClient(create_app(f"sqlite:///{tmp_path / 'teste.db'}")) as client:
        yield client


def criar(client, titulo="Estudar FastAPI", **campos):
    resposta = client.post("/tarefas/", json={"titulo": titulo, **campos})
    assert resposta.status_code == 201
    return resposta.json()


def test_criar_tarefa(client):
    tarefa = criar(client, descricao="Revisar schemas")
    assert tarefa["id"] > 0
    assert tarefa["titulo"] == "Estudar FastAPI"
    assert tarefa["descricao"] == "Revisar schemas"
    assert tarefa["concluida"] is False
    assert tarefa["criada_em"]


def test_listar_tarefas(client):
    criar(client, "Estudar")
    criar(client, "Programar")
    resposta = client.get("/tarefas/")
    assert resposta.status_code == 200
    assert [t["titulo"] for t in resposta.json()] == ["Estudar", "Programar"]


def test_consultar_tarefa(client):
    tarefa = criar(client)
    resposta = client.get(f"/tarefas/{tarefa['id']}")
    assert resposta.status_code == 200
    assert resposta.json()["titulo"] == tarefa["titulo"]


def test_atualizar_tarefa(client):
    tarefa = criar(client)
    resposta = client.put(
        f"/tarefas/{tarefa['id']}",
        json={"titulo": "Revisado", "descricao": "Feito", "concluida": True},
    )
    assert resposta.status_code == 200
    assert resposta.json()["titulo"] == "Revisado"
    assert resposta.json()["concluida"] is True


def test_excluir_tarefa(client):
    tarefa = criar(client)
    caminho = f"/tarefas/{tarefa['id']}"
    assert client.delete(caminho).status_code == 204
    assert client.get(caminho).status_code == 404


@pytest.mark.parametrize("metodo", ["GET", "PUT", "DELETE"])
def test_tarefa_inexistente(client, metodo):
    opcoes = {"json": {"titulo": "Teste", "concluida": True}} if metodo == "PUT" else {}
    assert client.request(metodo, "/tarefas/999", **opcoes).status_code == 404


@pytest.mark.parametrize("titulo", ["", "   ", "a" * 121])
def test_titulo_invalido(client, titulo):
    resposta = client.post("/tarefas/", json={"titulo": titulo})
    assert resposta.status_code == 422


def test_filtrar_tarefas(client):
    criar(client, "Pendente")
    criar(client, "Concluída", concluida=True)
    resposta = client.get("/tarefas/", params={"concluida": True})
    assert resposta.status_code == 200
    assert [t["titulo"] for t in resposta.json()] == ["Concluída"]


def test_paginacao(client):
    criar(client, "Primeira")
    criar(client, "Segunda")
    resposta = client.get("/tarefas/", params={"offset": 1, "limite": 1})
    assert resposta.status_code == 200
    assert [t["titulo"] for t in resposta.json()] == ["Segunda"]


def test_persistencia(tmp_path):
    url = f"sqlite:///{tmp_path / 'persistencia.db'}"
    with TestClient(create_app(url)) as client:
        tarefa = criar(client)
    with TestClient(create_app(url)) as client:
        assert client.get(f"/tarefas/{tarefa['id']}").json()["titulo"] == tarefa["titulo"]


def test_cors_local(client):
    resposta = client.options(
        "/tarefas/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert resposta.status_code == 200
    assert resposta.headers["access-control-allow-origin"] == "http://localhost:5173"
