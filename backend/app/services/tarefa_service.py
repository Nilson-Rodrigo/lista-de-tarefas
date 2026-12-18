"""Regras e persistência das tarefas, independentes do protocolo HTTP."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Tarefa
from app.schemas import TarefaAtualizar, TarefaCriar


class TarefaNaoEncontrada(Exception):
    """O identificador informado não corresponde a uma tarefa existente."""


class TarefaService:
    def __init__(self, banco: Session):
        self.banco = banco

    def criar(self, dados: TarefaCriar) -> Tarefa:
        tarefa = Tarefa(**dados.model_dump())
        self.banco.add(tarefa)
        self.banco.commit()
        self.banco.refresh(tarefa)
        return tarefa

    def listar(self, concluida: bool | None = None, offset: int = 0, limite: int = 50) -> list[Tarefa]:
        consulta = select(Tarefa)
        if concluida is not None:
            consulta = consulta.where(Tarefa.concluida == concluida)
        consulta = consulta.order_by(Tarefa.id).offset(offset).limit(limite)
        return list(self.banco.scalars(consulta).all())

    def buscar(self, tarefa_id: int) -> Tarefa:
        tarefa = self.banco.get(Tarefa, tarefa_id)
        if tarefa is None:
            raise TarefaNaoEncontrada("Tarefa não encontrada")
        return tarefa

    def atualizar(self, tarefa_id: int, dados: TarefaAtualizar) -> Tarefa:
        tarefa = self.buscar(tarefa_id)
        for campo, valor in dados.model_dump().items():
            setattr(tarefa, campo, valor)
        self.banco.commit()
        self.banco.refresh(tarefa)
        return tarefa

    def excluir(self, tarefa_id: int) -> None:
        tarefa = self.buscar(tarefa_id)
        self.banco.delete(tarefa)
        self.banco.commit()
