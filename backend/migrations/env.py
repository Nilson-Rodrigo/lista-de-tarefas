"""Alembic usa conexão síncrona; a aplicação usa a versão assíncrona."""

from alembic import context
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from app import models  # noqa: F401 — registra tabelas no metadata
from app.database import Base, Settings, normalizar_url

config = context.config
target_metadata = Base.metadata
url_bruta = config.attributes.get("database_url") or Settings().database_url.get_secret_value()
url = normalizar_url(url_bruta, async_=False)


def run_migrations_offline():
    # A primeira migração inspeciona o esquema legado, o que requer conexão real.
    raise RuntimeError(
        "Esta migração precisa de acesso ao banco; use alembic upgrade head sem --sql."
    )


def run_migrations_online():
    engine = create_engine(url, poolclass=NullPool)
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                render_as_batch=connection.dialect.name == "sqlite",
                compare_type=True,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
