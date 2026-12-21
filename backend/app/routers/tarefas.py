"""Rotas REST: contrato, validação, documentação e status HTTP."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.controllers.tarefas import get_tarefa_service
from app.schemas import FiltroTarefas, TarefaAtualizar, TarefaCriar, TarefaResposta
from app.services.tarefa_service import TarefaService

router = APIRouter(prefix="/tarefas", tags=["Tarefas"])
Servico = Annotated[TarefaService, Depends(get_tarefa_service)]
IdTarefa = Annotated[int, Path(gt=0, le=2_147_483_647)]


@router.post("/", response_model=TarefaResposta, status_code=status.HTTP_201_CREATED)
async def criar_tarefa(dados: TarefaCriar, servico: Servico):
    return await servico.criar(dados)


@router.get("/", response_model=list[TarefaResposta])
async def listar_tarefas(servico: Servico, filtro: Annotated[FiltroTarefas, Query()]):
    return await servico.listar(filtro)


@router.get("/{tarefa_id}", response_model=TarefaResposta)
async def consultar_tarefa(tarefa_id: IdTarefa, servico: Servico):
    return await servico.buscar(tarefa_id)


@router.put("/{tarefa_id}", response_model=TarefaResposta)
async def atualizar_tarefa(tarefa_id: IdTarefa, dados: TarefaAtualizar, servico: Servico):
    return await servico.atualizar(tarefa_id, dados)


@router.delete("/{tarefa_id}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_tarefa(tarefa_id: IdTarefa, servico: Servico):
    await servico.excluir(tarefa_id)
    return Response(status_code=204)
