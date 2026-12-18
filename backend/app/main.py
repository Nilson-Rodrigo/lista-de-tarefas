"""Ponto de entrada da aplicação FastAPI."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.database import Base, Settings, criar_engine
from app.controllers.tarefas import router
from app.services.tarefa_service import TarefaNaoEncontrada


def create_app(
    database_url: str | None = None, frontend_dir: Path | None = None
) -> FastAPI:
    settings = Settings()
    url = database_url or settings.database_url

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine = criar_engine(url)
        app.state.engine = engine
        try:
            with engine.begin() as conexao:
                # Evita duas instâncias criando a tabela simultaneamente no PostgreSQL.
                if engine.dialect.name == "postgresql":
                    conexao.execute(text("SELECT pg_advisory_xact_lock(20261218)"))
                Base.metadata.create_all(conexao)
            yield
        finally:
            engine.dispose()

    app = FastAPI(
        title="API Lista de Tarefas",
        description="CRUD acadêmico de tarefas — Programação para Internet II.",
        version="2.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )
    app.include_router(router)

    @app.exception_handler(TarefaNaoEncontrada)
    async def tarefa_nao_encontrada(request: Request, erro: TarefaNaoEncontrada):
        return JSONResponse(status_code=404, content={"detail": str(erro)})

    @app.get("/healthz", tags=["API"])
    def healthz():
        return {"status": "ok"}

    # O container inclui os arquivos compilados; desenvolvimento separado não.
    dist = frontend_dir if frontend_dir is not None else Path(__file__).resolve().parents[1] / "frontend_dist"
    if (dist / "index.html").is_file():
        # Mount por último: Swagger, saúde e rotas CRUD continuam disponíveis.
        app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
    else:
        @app.get("/", tags=["API"])
        def inicio():
            return {"mensagem": "API Lista de Tarefas", "documentacao": "/docs"}

    return app


app = create_app()
