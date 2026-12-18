"""Endpoints REST do CRUD de tarefas."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import Tarefa
from app.schemas import TarefaAtualizar, TarefaCriar, TarefaResposta

router = APIRouter(prefix="/tarefas", tags=["Tarefas"])
Banco = Annotated[Session, Depends(get_session)]
IdTarefa = Annotated[int, Path(gt=0)]


def buscar_ou_404(banco: Session, tarefa_id: int) -> Tarefa:
    tarefa = banco.get(Tarefa, tarefa_id)
    if tarefa is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return tarefa


@router.post("/", response_model=TarefaResposta, status_code=status.HTTP_201_CREATED)
def criar_tarefa(dados: TarefaCriar, banco: Banco):
    """Cria uma tarefa e retorna o registro persistido."""
    tarefa = Tarefa(**dados.model_dump())
    banco.add(tarefa)
    banco.commit()
    banco.refresh(tarefa)
    return tarefa


@router.get("/", response_model=list[TarefaResposta])
def listar_tarefas(
    banco: Banco,
    concluida: bool | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limite: Annotated[int, Query(ge=1, le=100)] = 50,
):
    """Lista tarefas com filtro opcional por situação e paginação."""
    consulta = select(Tarefa)
    if concluida is not None:
        consulta = consulta.where(Tarefa.concluida == concluida)
    consulta = consulta.order_by(Tarefa.id).offset(offset).limit(limite)
    return banco.scalars(consulta).all()


@router.get("/{tarefa_id}", response_model=TarefaResposta)
def consultar_tarefa(tarefa_id: IdTarefa, banco: Banco):
    """Consulta uma tarefa pelo ID."""
    return buscar_ou_404(banco, tarefa_id)


@router.put("/{tarefa_id}", response_model=TarefaResposta)
def atualizar_tarefa(tarefa_id: IdTarefa, dados: TarefaAtualizar, banco: Banco):
    """Substitui os campos editáveis de uma tarefa existente."""
    tarefa = buscar_ou_404(banco, tarefa_id)
    for campo, valor in dados.model_dump().items():
        setattr(tarefa, campo, valor)
    banco.commit()
    banco.refresh(tarefa)
    return tarefa


@router.delete("/{tarefa_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_tarefa(tarefa_id: IdTarefa, banco: Banco):
    """Exclui uma tarefa existente."""
    tarefa = buscar_ou_404(banco, tarefa_id)
    banco.delete(tarefa)
    banco.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
