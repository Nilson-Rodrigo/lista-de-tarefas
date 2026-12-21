import pytest
from fastapi.testclient import TestClient

from app.database import criar_engine
from app.main import create_app


def test_api_documentacao_e_crud(tmp_path):
    with TestClient(create_app(f"sqlite:///{tmp_path / 'teste.db'}")) as client:
        assert client.get("/").json()["documentacao"] == "/docs"
        assert client.get("/docs").status_code == 200
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.post("/tarefas/", json={"titulo": "Testar API"}).status_code == 201
        assert client.get("/tarefas/").json()[0]["titulo"] == "Testar API"


def test_raiz_informa_documentacao(tmp_path):
    with TestClient(create_app(f"sqlite:///{tmp_path / 'teste.db'}")) as client:
        assert client.get("/").json()["documentacao"] == "/docs"


def test_configuracao_exige_postgres_quando_solicitado(monkeypatch):
    monkeypatch.setenv("REQUIRE_POSTGRES", "1")
    with pytest.raises(RuntimeError, match="REQUIRE_POSTGRES"):
        criar_engine("sqlite:///:memory:")
