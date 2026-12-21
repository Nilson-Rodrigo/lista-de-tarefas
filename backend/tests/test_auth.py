"""Validação, assinatura de JWT, expiração, renovação e revogação."""

from datetime import UTC, datetime, timedelta

import jwt
import pytest
from conftest import cadastrar, login
from sqlalchemy import select

from app.models import Sessao, Usuario


async def test_cadastro_hash(client, app):
    dados = await cadastrar(client, email="ANA@example.com")
    assert dados["email"] == "ana@example.com"
    assert "senha" not in dados and "senha_hash" not in dados
    async with app.state.session_factory() as banco:
        conta = await banco.get(Usuario, dados["id"])
        assert conta.senha_hash.startswith("$argon2id$")
        assert conta.senha_hash != "senha-de-teste-123"


async def test_email_duplicado(client, usuario):
    r = await client.post(
        "/usuarios/", json={"email": "ANA@example.com", "senha": "outra-senha-segura"}
    )
    assert r.status_code == 409


@pytest.mark.parametrize(
    "dados",
    [
        {"email": "invalido", "senha": "senha-valida"},
        {"email": "ana@example.com", "senha": "curta"},
        {"email": "ana@example.com", "senha": "x" * 129},
        {"email": "ana@example.com"},
        {"email": "ana@example.com", "senha": "senha-valida", "admin": True},
    ],
)
async def test_cadastro_invalido(client, dados):
    r = await client.post("/usuarios/", json=dados)
    assert r.status_code == 422
    if dados.get("senha"):
        assert dados["senha"] not in r.text


@pytest.mark.parametrize(
    "email,senha",
    [("nao-existe@example.com", "senha-de-teste-123"), ("ana@example.com", "senha-incorreta")],
)
async def test_login_incorreto(client, usuario, email, senha):
    r = await client.post("/auth/token", data={"username": email, "password": senha})
    assert r.status_code == 401


async def test_login_e_me(client, usuario, cabecalho):
    r = await client.get("/usuarios/me", headers=cabecalho)
    assert r.status_code == 200
    assert r.json()["id"] == usuario["id"]
    claims = jwt.decode(cabecalho["Authorization"].split()[1], options={"verify_signature": False})
    assert claims["sub"] == str(usuario["id"])
    assert "email" not in claims and "senha" not in claims


@pytest.mark.parametrize(
    "metodo,caminho",
    [
        ("GET", "/tarefas/"),
        ("POST", "/tarefas/"),
        ("GET", "/tarefas/1"),
        ("PUT", "/tarefas/1"),
        ("DELETE", "/tarefas/1"),
        ("GET", "/usuarios/me"),
        ("POST", "/auth/refresh_token"),
        ("POST", "/auth/logout"),
    ],
)
async def test_exige_bearer(client, metodo, caminho):
    r = await client.request(metodo, caminho)
    assert r.status_code == 401


async def test_token_malformado(client):
    assert (
        await client.get("/tarefas/", headers={"Authorization": "Bearer invalido"})
    ).status_code == 401


@pytest.mark.parametrize("tipo", ["assinatura", "expirado", "audiencia", "sem_claim"])
async def test_tokens_recusados(client, cabecalho, config, tipo):
    claims = jwt.decode(cabecalho["Authorization"].split()[1], options={"verify_signature": False})
    chave = config.chave_jwt()
    if tipo == "assinatura":
        chave = "outra-chave-de-teste-com-32-caracteres"
    elif tipo == "expirado":
        claims["exp"] = datetime.now(UTC) - timedelta(seconds=5)
    elif tipo == "audiencia":
        claims["aud"] = "outra-api"
    else:
        claims.pop("sid")
    token = jwt.encode(claims, chave, algorithm="HS256")
    r = await client.get("/tarefas/", headers={"Authorization": "Bearer " + token})
    assert r.status_code == 401


async def test_renovar_rotaciona(client, cabecalho):
    r = await client.post("/auth/refresh_token", headers=cabecalho)
    assert r.status_code == 200
    novo = {"Authorization": "Bearer " + r.json()["access_token"]}
    assert novo != cabecalho
    assert (await client.get("/tarefas/", headers=novo)).status_code == 200
    assert (await client.get("/tarefas/", headers=cabecalho)).status_code == 401
    assert (await client.post("/auth/refresh_token", headers=cabecalho)).status_code == 401


async def test_logout_revoga(client, cabecalho):
    assert (await client.post("/auth/logout", headers=cabecalho)).status_code == 204
    assert (await client.get("/tarefas/", headers=cabecalho)).status_code == 401


async def test_limite_absoluto_de_sessao(client, app, cabecalho):
    async with app.state.session_factory() as banco:
        sessao = await banco.scalar(select(Sessao))
        sessao.expira_em = datetime.now(UTC) - timedelta(seconds=1)
        await banco.commit()
    assert (await client.post("/auth/refresh_token", headers=cabecalho)).status_code == 401


async def test_mudar_senha_revoga_todas_sessoes(client, cabecalho):
    segunda = await login(client)
    r = await client.put(
        "/usuarios/me",
        headers=cabecalho,
        json={"senha_atual": "senha-de-teste-123", "nova_senha": "minha-nova-senha-456"},
    )
    assert r.status_code == 200
    for antigo in (cabecalho, segunda):
        assert (await client.get("/tarefas/", headers=antigo)).status_code == 401
    novo = await login(client, senha="minha-nova-senha-456")
    assert (await client.get("/usuarios/me", headers=novo)).status_code == 200


async def test_editar_email_em_uso(client, cabecalho, outro):
    r = await client.put(
        "/usuarios/me",
        headers=cabecalho,
        json={"senha_atual": "senha-de-teste-123", "email": "bia@example.com"},
    )
    assert r.status_code == 409
    assert (await client.get("/usuarios/me", headers=cabecalho)).status_code == 200


async def test_alterar_conta_exige_senha(client, cabecalho):
    r = await client.put(
        "/usuarios/me",
        headers=cabecalho,
        json={"senha_atual": "senha-incorreta", "email": "novo@example.com"},
    )
    assert r.status_code == 401


async def test_alterar_email(client, cabecalho):
    r = await client.put(
        "/usuarios/me",
        headers=cabecalho,
        json={"senha_atual": "senha-de-teste-123", "email": "novo@example.com"},
    )
    assert r.status_code == 200 and r.json()["email"] == "novo@example.com"
    assert (await client.get("/usuarios/me", headers=cabecalho)).status_code == 401
    novo = await login(client, email="novo@example.com")
    assert (await client.get("/usuarios/me", headers=novo)).status_code == 200


@pytest.mark.parametrize(
    "email,senha",
    [
        ("a@example.com", "x" * 129),
        ("a" * 255, "senha-segura"),
        ("a\x00@example.com", "senha-segura"),
    ],
)
async def test_login_limita_entrada(client, email, senha):
    r = await client.post("/auth/token", data={"username": email, "password": senha})
    assert r.status_code == 401
