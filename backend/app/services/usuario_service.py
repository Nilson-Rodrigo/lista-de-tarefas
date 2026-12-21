"""Cadastro e gestão da própria conta."""

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.models import Sessao, Usuario
from app.schemas import UsuarioAtualizar, UsuarioCriar
from app.security import hash_senha, verificar_senha
from app.services.exceptions import CredenciaisInvalidas, EmailEmUso


async def cadastrar(banco: AsyncSession, dados: UsuarioCriar) -> Usuario:
    usuario = Usuario(
        email=str(dados.email), senha_hash=await run_in_threadpool(hash_senha, dados.senha)
    )
    banco.add(usuario)
    try:
        await banco.commit()
    except IntegrityError as erro:
        await banco.rollback()
        raise EmailEmUso("E-mail já cadastrado") from erro
    await banco.refresh(usuario)
    return usuario


async def buscar_por_email(banco: AsyncSession, email: str) -> Usuario | None:
    return await banco.scalar(select(Usuario).where(Usuario.email == email.strip().lower()))


async def atualizar(banco: AsyncSession, usuario: Usuario, dados: UsuarioAtualizar) -> Usuario:
    if not await run_in_threadpool(verificar_senha, dados.senha_atual, usuario.senha_hash):
        raise CredenciaisInvalidas
    if dados.email is not None:
        usuario.email = str(dados.email).lower()
    if dados.nova_senha is not None:
        usuario.senha_hash = await run_in_threadpool(hash_senha, dados.nova_senha)
    try:
        await banco.execute(delete(Sessao).where(Sessao.usuario_id == usuario.id))
        await banco.commit()
    except IntegrityError as erro:
        await banco.rollback()
        raise EmailEmUso("E-mail já cadastrado") from erro
    await banco.refresh(usuario)
    return usuario


async def excluir(banco: AsyncSession, usuario: Usuario, senha: str) -> None:
    if not await run_in_threadpool(verificar_senha, senha, usuario.senha_hash):
        raise CredenciaisInvalidas
    await banco.delete(usuario)
    await banco.commit()
