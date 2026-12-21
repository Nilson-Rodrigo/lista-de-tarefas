"""OAuth2 password form para Swagger e endpoints de renovação/logout."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from fastapi.security import OAuth2PasswordRequestForm

from app.auth import Identidade
from app.controllers import auth as controller
from app.database import Banco, Config
from app.schemas import TokenResposta

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/token", response_model=TokenResposta)
async def token(
    banco: Banco, settings: Config, form: Annotated[OAuth2PasswordRequestForm, Depends()]
):
    return await controller.login(banco, settings, form.username, form.password)


@router.post("/refresh_token", response_model=TokenResposta)
async def refresh_token(banco: Banco, settings: Config, identidade: Identidade):
    return await controller.renovar(banco, settings, identidade)


@router.post("/logout", status_code=204)
async def logout(banco: Banco, identidade: Identidade):
    await controller.sair(banco, identidade)
    return Response(status_code=204)
