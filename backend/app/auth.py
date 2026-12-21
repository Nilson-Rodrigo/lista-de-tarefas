"""Dependências HTTP que identificam o usuário e a sessão pelo Bearer token."""

from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.database import Banco, Config
from app.models import Sessao, Usuario
from app.services.auth_service import autenticar

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


async def get_identidade(
    banco: Banco, settings: Config, token: Annotated[str, Depends(oauth2_scheme)]
) -> tuple[Usuario, Sessao]:
    return await autenticar(banco, settings, token)


Identidade = Annotated[tuple[Usuario, Sessao], Depends(get_identidade)]
