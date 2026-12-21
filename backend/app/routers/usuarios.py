"""Cadastro e operações da própria conta. Não existe listagem pública de e-mails."""

from typing import Annotated

from fastapi import APIRouter, Body, Response

from app.auth import Identidade
from app.controllers import usuarios as controller
from app.database import Banco
from app.schemas import Senha, UsuarioAtualizar, UsuarioCriar, UsuarioResposta

router = APIRouter(prefix="/usuarios", tags=["Usuários"])


@router.post("/", response_model=UsuarioResposta, status_code=201)
async def cadastrar(dados: UsuarioCriar, banco: Banco):
    return await controller.cadastrar(banco, dados)


@router.get("/me", response_model=UsuarioResposta)
async def consultar(identidade: Identidade):
    return await controller.consultar(identidade)


@router.put("/me", response_model=UsuarioResposta)
async def atualizar(dados: UsuarioAtualizar, banco: Banco, identidade: Identidade):
    return await controller.atualizar(banco, identidade, dados)


@router.delete("/me", status_code=204)
async def excluir(banco: Banco, identidade: Identidade, senha: Annotated[Senha, Body(embed=True)]):
    await controller.excluir(banco, identidade, senha)
    return Response(status_code=204)
