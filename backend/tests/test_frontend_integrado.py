import pytest
from fastapi.testclient import TestClient

from app.database import criar_engine
from app.main import create_app


def test_frontend_e_api_no_mesmo_dominio(tmp_path):
    dist = tmp_path / "frontend_dist"
    dist.mkdir()
    (dist / "index.html").write_text("<html>Jivas</html>")
    (dist / "manifest.webmanifest").write_text('{"display":"standalone"}')
    (dist / "sw.js").write_text("// service worker")
    with TestClient(create_app(f"sqlite:///{tmp_path / 'teste.db'}", frontend_dir=dist)) as client:
        assert client.get("/").text == "<html>Jivas</html>"
        assert client.get("/manifest.webmanifest").json()["display"] == "standalone"
        assert client.get("/sw.js").status_code == 200
        assert client.get("/docs").status_code == 200
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.post("/tarefas/", json={"titulo": "Testar Jivas"}).status_code == 201
        assert client.get("/tarefas/").json()[0]["titulo"] == "Testar Jivas"


def test_raiz_sem_frontend(tmp_path):
    with TestClient(create_app(f"sqlite:///{tmp_path / 'teste.db'}", frontend_dir=tmp_path / "ausente")) as client:
        assert client.get("/").json()["documentacao"] == "/docs"


def test_producao_recusa_sqlite(monkeypatch):
    monkeypatch.setenv("REQUIRE_POSTGRES", "1")
    with pytest.raises(RuntimeError, match="PostgreSQL"):
        criar_engine("sqlite:///:memory:")
