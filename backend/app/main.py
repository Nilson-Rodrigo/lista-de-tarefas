"""Composição da API, tratamento de erros e ciclo de vida da conexão."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.database import Settings, criar_engine
from app.routers import auth, tarefas, usuarios
from app.services.exceptions import CredenciaisInvalidas, EmailEmUso, TarefaNaoEncontrada


def create_app(database_url: str | None = None, *, settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    url = database_url or config.database_url.get_secret_value()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        config.chave_jwt()
        engine = criar_engine(url)
        app.state.engine = engine
        app.state.session_factory = async_sessionmaker(engine, expire_on_commit=False)
        try:
            async with engine.connect() as conexao:
                existe = await conexao.run_sync(
                    lambda conn: inspect(conn).has_table("alembic_version")
                )
                revisao = (
                    await conexao.scalar(text("SELECT version_num FROM alembic_version"))
                    if existe
                    else None
                )
                if revisao != "0002_contas":
                    raise RuntimeError("Execute alembic upgrade head antes de iniciar a API.")
            yield
        finally:
            await engine.dispose()

    app = FastAPI(
        title="Estação de Tarefas — API",
        version="3.0.0",
        description="CRUD acadêmico com autenticação, autorização e persistência.",
        lifespan=lifespan,
    )
    app.state.settings = config
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type", "Authorization"],
    )
    for router in (tarefas.router, usuarios.router, auth.router):
        app.include_router(router)

    @app.exception_handler(TarefaNaoEncontrada)
    async def tarefa_nao_encontrada(_request: Request, erro: TarefaNaoEncontrada):
        return JSONResponse(status_code=404, content={"detail": str(erro)})

    @app.exception_handler(EmailEmUso)
    async def email_em_uso(_request: Request, _erro: EmailEmUso):
        return JSONResponse(status_code=409, content={"detail": "E-mail já cadastrado"})

    @app.exception_handler(CredenciaisInvalidas)
    async def credenciais_invalidas(_request: Request, _erro: CredenciaisInvalidas):
        return JSONResponse(
            status_code=401,
            content={"detail": "Credenciais inválidas ou expiradas"},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(RequestValidationError)
    async def validacao(_request: Request, erro: RequestValidationError):
        # Não repetir dados enviados, especialmente senhas.
        return JSONResponse(
            status_code=422,
            content={
                "detail": [
                    {"loc": list(e["loc"]), "msg": e["msg"], "type": e["type"]}
                    for e in erro.errors()
                ]
            },
        )

    @app.get("/healthz", tags=["API"])
    async def healthz():
        return {"status": "ok"}

    @app.get("/", tags=["API"])
    async def inicio():
        return {"mensagem": "API Lista de Tarefas", "documentacao": "/docs"}

    return app


app = create_app()
