"""Primitivas de segurança, sem persistência ou dependência de HTTP."""

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.database import Settings

_hasher = PasswordHash.recommended()
# Mesmo trabalho de verificação quando o usuário não existe.
HASH_SIMULADO = _hasher.hash("exclusivamente-para-verificacao-de-tempo")


def hash_senha(senha: str) -> str:
    return _hasher.hash(senha)


def verificar_senha(senha: str, hash_: str) -> bool:
    return _hasher.verify(senha, hash_)


def assinar_token(settings: Settings, usuario_id: int, sid: str, nonce: str, fim: datetime):
    agora = datetime.now(UTC)
    exp = min(agora + timedelta(minutes=settings.access_token_minutes), fim)
    claims = {
        "sub": str(usuario_id),
        "sid": sid,
        "jti": nonce,
        "iat": agora,
        "exp": exp,
        "iss": "estacao-de-tarefas",
        "aud": "estacao-api",
    }
    token = jwt.encode(claims, settings.chave_jwt(), algorithm="HS256")
    return token, max(0, int((exp - agora).total_seconds()))


def decodificar_token(settings: Settings, token: str) -> dict:
    return jwt.decode(
        token,
        settings.chave_jwt(),
        algorithms=["HS256"],
        issuer="estacao-de-tarefas",
        audience="estacao-api",
        options={"require": ["sub", "sid", "jti", "iat", "exp", "iss", "aud"]},
    )
