"""Isolamento de tarefas e conta, incluindo exclusão em cascata."""

import pytest
from conftest import criar
from sqlalchemy import func, select

from app.models import Etiqueta, Sessao, Tarefa


@pytest.mark.parametrize("metodo", ["GET", "PUT", "DELETE"])
async def test_tarefa_alheia_retorna_404(client, cabecalho, outro, metodo):
    tarefa = await criar(client, cabecalho)
    body = {"json": {"titulo": "Tentativa", "concluida": True}} if metodo == "PUT" else {}
    r = await client.request(metodo, f"/tarefas/{tarefa['id']}", headers=outro[1], **body)
    assert r.status_code == 404
    assert (await client.get(f"/tarefas/{tarefa['id']}", headers=cabecalho)).status_code == 200


async def test_listagem_isolada(client, cabecalho, outro):
    minha = await criar(client, cabecalho, "Minha tarefa", tags=["estudo"])
    await criar(client, outro[1], "Tarefa da outra conta", tags=["estudo"])
    r = await client.get("/tarefas/", params={"tag": "estudo"}, headers=cabecalho)
    assert [t["id"] for t in r.json()] == [minha["id"]]


async def test_excluir_conta_em_cascata(client, app, cabecalho, outro, usuario):
    tarefa = await criar(client, cabecalho, tags=["minha-tag"])
    alheia = await criar(client, outro[1])
    r = await client.request(
        "DELETE", "/usuarios/me", headers=cabecalho, json={"senha": "senha-de-teste-123"}
    )
    assert r.status_code == 204
    assert (await client.get("/tarefas/", headers=cabecalho)).status_code == 401
    async with app.state.session_factory() as banco:
        assert await banco.get(Tarefa, tarefa["id"]) is None
        assert await banco.get(Tarefa, alheia["id"]) is not None
        assert (
            await banco.scalar(
                select(func.count()).select_from(Etiqueta).where(Etiqueta.tarefa_id == tarefa["id"])
            )
            == 0
        )
        assert (
            await banco.scalar(
                select(func.count()).select_from(Sessao).where(Sessao.usuario_id == usuario["id"])
            )
            == 0
        )


async def test_exclusao_conta_senha_errada(client, cabecalho):
    r = await client.request(
        "DELETE", "/usuarios/me", headers=cabecalho, json={"senha": "senha-incorreta"}
    )
    assert r.status_code == 401
    assert (await client.get("/usuarios/me", headers=cabecalho)).status_code == 200
