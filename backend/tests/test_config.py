import pytest
from pydantic import ValidationError

from app.database import Settings, normalizar_url


def test_segredo_obrigatorio():
    config = Settings(_env_file=None, jwt_secret=None)
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        config.chave_jwt()


def test_segredo_curto_rejeitado():
    with pytest.raises(ValidationError) as erro:
        Settings(_env_file=None, jwt_secret="curta")
    assert "curta" not in str(erro.value)


@pytest.mark.parametrize(
    "url,driver",
    [
        ("sqlite:///teste.db", "sqlite+aiosqlite"),
        ("postgres://u:p@localhost/banco", "postgresql+psycopg"),
        ("postgresql://u:p@localhost/banco", "postgresql+psycopg"),
    ],
)
def test_normalizar_url(url, driver):
    assert normalizar_url(url, async_=True).drivername == driver


def test_url_mascarada():
    cfg = Settings(_env_file=None, database_url="postgresql://u:senha-sensivel@localhost/banco")
    assert "senha-sensivel" not in repr(cfg)
