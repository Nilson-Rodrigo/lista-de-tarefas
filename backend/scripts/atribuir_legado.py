"""Operação administrativa local, explícita e auditável: vincula tarefas legadas.

Não há endpoint público para este procedimento.
"""

import argparse
import asyncio

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.database import Settings, criar_engine
from app.models import Tarefa, Usuario


async def vincular(usuario_id: int, ids: list[int], confirmar: bool):
    engine = criar_engine(Settings().database_url.get_secret_value())
    try:
        async with async_sessionmaker(engine, expire_on_commit=False)() as banco:
            if await banco.get(Usuario, usuario_id) is None:
                raise SystemExit("O usuário de destino não existe.")
            encontrados = list(
                (
                    await banco.scalars(
                        select(Tarefa.id).where(Tarefa.usuario_id.is_(None), Tarefa.id.in_(ids))
                    )
                ).all()
            )
            if set(encontrados) != set(ids):
                raise SystemExit("IDs inexistentes ou já vinculados. Nenhuma alteração efetuada.")
            print(f"Tarefas {encontrados} -> conta ID {usuario_id}")
            if not confirmar:
                print("Simulação. Somente após confirmar titularidade, use --confirmar.")
                return
            resultado = await banco.execute(
                update(Tarefa)
                .where(Tarefa.usuario_id.is_(None), Tarefa.id.in_(ids))
                .values(usuario_id=usuario_id)
            )
            if resultado.rowcount != len(set(ids)):
                await banco.rollback()
                raise SystemExit("Registros mudaram durante a operação. Nada foi salvo.")
            await banco.commit()
            print(f"{resultado.rowcount} tarefa(s) vinculada(s).")
    finally:
        await engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usuario", required=True, type=int)
    parser.add_argument("--tarefas", required=True, type=int, nargs="+")
    parser.add_argument("--confirmar", action="store_true")
    args = parser.parse_args()
    asyncio.run(vincular(args.usuario, args.tarefas, args.confirmar))


if __name__ == "__main__":
    main()
