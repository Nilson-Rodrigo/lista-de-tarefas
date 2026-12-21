"""Testes do service, sem requisições HTTP."""

import pytest

from app.models import Usuario
from app.schemas import FiltroTarefas, TarefaAtualizar, TarefaCriar
from app.services.exceptions import TarefaNaoEncontrada
from app.services.tarefa_service import TarefaService


@pytest.fixture
async def servico(app):
    async with app.state.session_factory() as banco:
        conta = Usuario(email="service@example.com", senha_hash="fixture-nao-utilizada")
        banco.add(conta)
        await banco.commit()
        yield TarefaService(banco, conta.id)


async def test_service_cria_e_conclui(servico):
    tarefa = await servico.criar(TarefaCriar(titulo="Planejar missão"))
    assert not tarefa.concluida
    atualizada = await servico.atualizar(
        tarefa.id, TarefaAtualizar(titulo=tarefa.titulo, concluida=True)
    )
    assert atualizada.concluida
    assert (await servico.listar(FiltroTarefas(concluida=True)))[0].id == tarefa.id


async def test_service_exclui_e_sinaliza_ausencia(servico):
    tarefa = await servico.criar(TarefaCriar(titulo="Tarefa temporária"))
    await servico.excluir(tarefa.id)
    with pytest.raises(TarefaNaoEncontrada):
        await servico.buscar(tarefa.id)
