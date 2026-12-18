"""Testes do service sem HTTP/FastAPI."""
import pytest
from sqlalchemy.orm import Session

from app.database import Base, criar_engine
from app.schemas import TarefaAtualizar, TarefaCriar
from app.services.tarefa_service import TarefaNaoEncontrada, TarefaService


@pytest.fixture
def servico(tmp_path):
    engine = criar_engine(f"sqlite:///{tmp_path / 'service.db'}")
    Base.metadata.create_all(engine)
    try:
        with Session(engine) as banco:
            yield TarefaService(banco)
    finally:
        engine.dispose()


def test_service_cria_e_conclui(servico):
    tarefa = servico.criar(TarefaCriar(titulo="Planejar missão"))
    assert tarefa.concluida is False
    atualizada = servico.atualizar(
        tarefa.id, TarefaAtualizar(titulo=tarefa.titulo, concluida=True)
    )
    assert atualizada.concluida is True
    assert servico.listar(concluida=True)[0].id == tarefa.id


def test_service_exclui_e_sinaliza_ausencia(servico):
    tarefa = servico.criar(TarefaCriar(titulo="Tarefa temporária"))
    servico.excluir(tarefa.id)
    with pytest.raises(TarefaNaoEncontrada):
        servico.buscar(tarefa.id)
