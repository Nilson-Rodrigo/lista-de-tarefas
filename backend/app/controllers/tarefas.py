"""Controladores HTTP: recebem requisições, validam e delegam ao service."""
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session

from app.database import get_session
from app.schemas import TarefaAtualizar, TarefaCriar, TarefaResposta
from app.services.tarefa_service import TarefaService

router = APIRouter(prefix="/tarefas", tags=["Tarefas"])
Banco = Annotated[Session, Depends(get_session)]
IdTarefa = Annotated[int, Path(gt=0)]


def get_tarefa_service(banco: Banco) -> TarefaService:
    return TarefaService(banco)


Servico = Annotated[TarefaService, Depends(get_tarefa_service)]


@router.post("/", response_model=TarefaResposta, status_code=status.HTTP_201_CREATED)
def criar_tarefa(dados: TarefaCriar, servico: Servico):
    """Cria uma tarefa e retorna o registro persistido."""
    return servico.criar(dados)


@router.get("/", response_model=list[TarefaResposta])
def listar_tarefas(
    servico: Servico,
    concluida: bool | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limite: Annotated[int, Query(ge=1, le=100)] = 50,
):
    """Lista tarefas com filtro opcional por situação e paginação."""
    return servico.listar(concluida, offset, limite)


@router.get("/{tarefa_id}", response_model=TarefaResposta)
def consultar_tarefa(tarefa_id: IdTarefa, servico: Servico):
    """Consulta uma tarefa pelo ID."""
    return servico.buscar(tarefa_id)


@router.put("/{tarefa_id}", response_model=TarefaResposta)
def atualizar_tarefa(tarefa_id: IdTarefa, dados: TarefaAtualizar, servico: Servico):
    """Substitui os campos editáveis de uma tarefa existente."""
    return servico.atualizar(tarefa_id, dados)


@router.delete("/{tarefa_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_tarefa(tarefa_id: IdTarefa, servico: Servico):
    """Exclui uma tarefa existente."""
    servico.excluir(tarefa_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
