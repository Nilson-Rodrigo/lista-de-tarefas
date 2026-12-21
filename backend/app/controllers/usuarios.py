"""Operações sobre a própria conta, sem acesso direto ao ORM."""

from app.auth import Identidade
from app.database import Banco
from app.schemas import UsuarioAtualizar, UsuarioCriar
from app.services import usuario_service


async def cadastrar(banco: Banco, dados: UsuarioCriar):
    return await usuario_service.cadastrar(banco, dados)


async def consultar(identidade: Identidade):
    return identidade[0]


async def atualizar(banco: Banco, identidade: Identidade, dados: UsuarioAtualizar):
    return await usuario_service.atualizar(banco, identidade[0], dados)


async def excluir(banco: Banco, identidade: Identidade, senha: str):
    await usuario_service.excluir(banco, identidade[0], senha)
