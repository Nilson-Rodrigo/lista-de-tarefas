"""Operações de tarefas. A titularidade é parte obrigatória de toda consulta."""

from datetime import UTC, datetime, time

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Etiqueta, Tarefa
from app.schemas import FiltroTarefas, TarefaAtualizar, TarefaCriar
from app.services.exceptions import TarefaNaoEncontrada


class TarefaService:
    def __init__(self, banco: AsyncSession, usuario_id: int):
        self.banco = banco
        self.usuario_id = usuario_id

    async def criar(self, dados: TarefaCriar) -> Tarefa:
        tarefa = Tarefa(
            **dados.model_dump(exclude={"tags"}),
            usuario_id=self.usuario_id,
            etiquetas=[Etiqueta(nome=tag, posicao=i) for i, tag in enumerate(dados.tags)],
        )
        self.banco.add(tarefa)
        await self.banco.commit()
        await self.banco.refresh(tarefa, ["id", "criada_em", "atualizada_em", "etiquetas"])
        return tarefa

    async def listar(self, filtro: FiltroTarefas) -> list[Tarefa]:
        consulta = select(Tarefa).where(Tarefa.usuario_id == self.usuario_id)
        if filtro.concluida is not None:
            consulta = consulta.where(Tarefa.concluida == filtro.concluida)
        if filtro.titulo is not None:
            consulta = consulta.where(Tarefa.titulo.icontains(filtro.titulo, autoescape=True))
        if filtro.tag is not None:
            consulta = consulta.where(Tarefa.etiquetas.any(Etiqueta.nome == filtro.tag.lower()))
        sqlite = self.banco.get_bind().dialect.name == "sqlite"
        if filtro.data_inicio is not None:
            if sqlite:
                consulta = consulta.where(
                    func.date(Tarefa.criada_em) >= filtro.data_inicio.isoformat()
                )
            else:
                inicio = datetime.combine(filtro.data_inicio, time.min, UTC)
                consulta = consulta.where(Tarefa.criada_em >= inicio)
        if filtro.data_fim is not None:
            if sqlite:
                consulta = consulta.where(
                    func.date(Tarefa.criada_em) <= filtro.data_fim.isoformat()
                )
            else:
                fim = datetime.combine(filtro.data_fim, time.max, UTC)
                consulta = consulta.where(Tarefa.criada_em <= fim)
        coluna = getattr(Tarefa, filtro.ordenar_por)
        ordem = coluna.asc() if filtro.ordem == "asc" else coluna.desc()
        consulta = (
            consulta.order_by(ordem, Tarefa.id.asc()).offset(filtro.offset).limit(filtro.limite)
        )
        return list((await self.banco.scalars(consulta)).all())

    async def buscar(self, tarefa_id: int) -> Tarefa:
        tarefa = await self.banco.scalar(
            select(Tarefa).where(Tarefa.id == tarefa_id, Tarefa.usuario_id == self.usuario_id)
        )
        if tarefa is None:
            raise TarefaNaoEncontrada("Tarefa não encontrada")
        return tarefa

    async def atualizar(self, tarefa_id: int, dados: TarefaAtualizar) -> Tarefa:
        tarefa = await self.buscar(tarefa_id)
        for campo, valor in dados.model_dump(exclude={"tags"}).items():
            setattr(tarefa, campo, valor)
        tarefa.atualizada_em = datetime.now(UTC)
        if tarefa.tags != dados.tags:
            tarefa.etiquetas.clear()
            await self.banco.flush()
            tarefa.etiquetas = [Etiqueta(nome=tag, posicao=i) for i, tag in enumerate(dados.tags)]
        await self.banco.commit()
        await self.banco.refresh(tarefa, ["criada_em", "atualizada_em", "etiquetas"])
        return tarefa

    async def excluir(self, tarefa_id: int) -> None:
        tarefa = await self.buscar(tarefa_id)
        await self.banco.delete(tarefa)
        await self.banco.commit()
