"""Compatibilidade com registros previamente persistidos pela versão 2."""

from conftest import CHAVE_TESTE, cadastrar, criar, login, migrar
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, inspect, text

from app.database import Settings
from app.main import create_app


async def test_migrar_banco_legado_sem_atribuir_dono(tmp_path):
    url = f"sqlite:///{tmp_path / 'legado.db'}"
    engine = create_engine(url)
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE tarefas (id INTEGER PRIMARY KEY, titulo VARCHAR(120) NOT NULL, "
                "descricao TEXT, concluida BOOLEAN NOT NULL, criada_em DATETIME NOT NULL)"
            )
        )
        conn.execute(
            text("INSERT INTO tarefas VALUES (5, 'Antiga', NULL, 0, '2026-01-01 10:00:00')")
        )
    migrar(url)
    migrar(url)  # idempotente
    assert {"usuarios", "tarefas", "tarefa_tags", "sessoes", "alembic_version"} <= set(
        inspect(engine).get_table_names()
    )
    with engine.connect() as conn:
        linha = conn.execute(
            text("SELECT titulo, usuario_id, criada_em, atualizada_em FROM tarefas WHERE id=5")
        ).one()
        assert linha[0] == "Antiga" and linha[1] is None and linha[2] == linha[3]
    engine.dispose()
    app = create_app(settings=Settings(_env_file=None, database_url=url, jwt_secret=CHAVE_TESTE))
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            await cadastrar(client)
            headers = await login(client)
            assert (await client.get("/tarefas/", headers=headers)).json() == []
            assert (await client.get("/tarefas/5", headers=headers)).status_code == 404
            novo = await criar(client, headers)
            assert novo["id"] != 5


async def test_persistencia_apos_reinicio(banco_url, config):
    app1 = create_app(settings=config)
    async with app1.router.lifespan_context(app1):
        async with AsyncClient(transport=ASGITransport(app=app1), base_url="http://test") as client:
            await cadastrar(client)
            headers = await login(client)
            tarefa = await criar(client, headers, tags=["persistente"])
    app2 = create_app(settings=config)
    async with app2.router.lifespan_context(app2):
        async with AsyncClient(transport=ASGITransport(app=app2), base_url="http://test") as client:
            r = await client.get(f"/tarefas/{tarefa['id']}", headers=headers)
            assert r.status_code == 200 and r.json()["tags"] == ["persistente"]


async def test_banco_sem_migracao_recusado(tmp_path):
    import pytest

    app = create_app(
        settings=Settings(
            _env_file=None,
            database_url=f"sqlite:///{tmp_path / 'vazio.db'}",
            jwt_secret=CHAVE_TESTE,
        )
    )
    with pytest.raises(RuntimeError, match="alembic upgrade head"):
        async with app.router.lifespan_context(app):
            pass


async def test_atribuicao_legado_exige_confirmacao(
    client, usuario, cabecalho, app, config, monkeypatch
):
    import pytest

    from scripts import atribuir_legado

    async with app.state.session_factory() as banco:
        from app.models import Tarefa

        tarefa = Tarefa(titulo="Tarefa legada", usuario_id=None)
        banco.add(tarefa)
        await banco.commit()
        tarefa_id = tarefa.id
    monkeypatch.setattr(atribuir_legado, "Settings", lambda: config)
    await atribuir_legado.vincular(usuario["id"], [tarefa_id], False)
    assert (await client.get(f"/tarefas/{tarefa_id}", headers=cabecalho)).status_code == 404
    await atribuir_legado.vincular(usuario["id"], [tarefa_id], True)
    assert (await client.get(f"/tarefas/{tarefa_id}", headers=cabecalho)).status_code == 200
    with pytest.raises(SystemExit, match="já vinculados"):
        await atribuir_legado.vincular(usuario["id"], [tarefa_id], True)
