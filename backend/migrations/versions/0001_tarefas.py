"""Baseline compatível com a tabela de tarefas da versão 2."""

import sqlalchemy as sa
from alembic import op

revision = "0001_tarefas"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    insp = sa.inspect(op.get_bind())
    if insp.has_table("tarefas"):
        colunas = {col["name"] for col in insp.get_columns("tarefas")}
        esperado = {"id", "titulo", "descricao", "concluida", "criada_em"}
        if colunas != esperado or insp.get_pk_constraint("tarefas")["constrained_columns"] != [
            "id"
        ]:
            raise RuntimeError("Tabela legada incompatível; não será alterada automaticamente.")
        return
    op.create_table(
        "tarefas",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("titulo", sa.String(120), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=True),
        sa.Column("concluida", sa.Boolean(), nullable=False),
        sa.Column(
            "criada_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )


def downgrade():
    raise RuntimeError("Baseline pode conter dados legados. Restaure um backup em vez de rebaixar.")
