"""Autenticação, expiração e rotação de sessões revogáveis."""

import secrets
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.database import Settings
from app.models import Sessao, Usuario
from app.schemas import TokenResposta, utc
from app.security import HASH_SIMULADO, assinar_token, decodificar_token, verificar_senha
from app.services.exceptions import CredenciaisInvalidas
from app.services.usuario_service import buscar_por_email


def resposta_token(settings: Settings, sessao: Sessao) -> TokenResposta:
    token, segundos = assinar_token(
        settings, sessao.usuario_id, sessao.id, sessao.nonce, utc(sessao.expira_em)
    )
    return TokenResposta(access_token=token, expires_in=segundos)


async def login(banco: AsyncSession, settings: Settings, email: str, senha: str) -> TokenResposta:
    if len(senha) > 128 or len(email) > 254 or "\x00" in email:
        raise CredenciaisInvalidas
    usuario = await buscar_por_email(banco, email)
    valido = await run_in_threadpool(
        verificar_senha, senha, usuario.senha_hash if usuario else HASH_SIMULADO
    )
    if not valido or usuario is None:
        raise CredenciaisInvalidas
    agora = datetime.now(UTC)
    await banco.execute(
        delete(Sessao).where(Sessao.usuario_id == usuario.id, Sessao.expira_em <= agora)
    )
    sessao = Sessao(
        id=str(uuid4()),
        usuario_id=usuario.id,
        nonce=secrets.token_hex(32),
        expira_em=agora + timedelta(hours=settings.session_max_hours),
    )
    banco.add(sessao)
    await banco.commit()
    return resposta_token(settings, sessao)


async def autenticar(banco: AsyncSession, settings: Settings, token: str) -> tuple[Usuario, Sessao]:
    try:
        claims = decodificar_token(settings, token)
        uid = int(claims["sub"])
        if not isinstance(claims["sid"], str) or not isinstance(claims["jti"], str):
            raise ValueError
    except (jwt.PyJWTError, ValueError, TypeError, KeyError) as erro:
        raise CredenciaisInvalidas from erro
    linha = (
        await banco.execute(
            select(Usuario, Sessao)
            .join(Sessao, Sessao.usuario_id == Usuario.id)
            .where(Usuario.id == uid, Sessao.id == claims["sid"], Sessao.nonce == claims["jti"])
        )
    ).one_or_none()
    if linha is None or utc(linha[1].expira_em) <= datetime.now(UTC):
        raise CredenciaisInvalidas
    return linha[0], linha[1]


async def renovar(banco: AsyncSession, settings: Settings, sessao: Sessao) -> TokenResposta:
    novo = secrets.token_hex(32)
    resultado = await banco.execute(
        update(Sessao)
        .where(
            Sessao.id == sessao.id,
            Sessao.nonce == sessao.nonce,
            Sessao.expira_em > datetime.now(UTC),
        )
        .values(nonce=novo)
        .execution_options(synchronize_session=False)
    )
    if resultado.rowcount != 1:
        await banco.rollback()
        raise CredenciaisInvalidas
    await banco.commit()
    await banco.refresh(sessao)
    return resposta_token(settings, sessao)


async def sair(banco: AsyncSession, sessao: Sessao) -> None:
    await banco.execute(delete(Sessao).where(Sessao.id == sessao.id, Sessao.nonce == sessao.nonce))
    await banco.commit()
