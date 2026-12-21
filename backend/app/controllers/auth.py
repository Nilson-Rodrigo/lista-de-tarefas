"""Camada de controle do ciclo de autenticação."""

from app.auth import Identidade
from app.database import Banco, Config
from app.services import auth_service


async def login(banco: Banco, settings: Config, email: str, senha: str):
    return await auth_service.login(banco, settings, email, senha)


async def renovar(banco: Banco, settings: Config, identidade: Identidade):
    return await auth_service.renovar(banco, settings, identidade[1])


async def sair(banco: Banco, identidade: Identidade):
    await auth_service.sair(banco, identidade[1])
