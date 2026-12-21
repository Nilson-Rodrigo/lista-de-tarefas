"""Contas, sessões, titularidade e tags. Preserva dados legados sem atribuí-los."""

import sqlalchemy as sa
from alembic import op

revision = "0002_contas"
down_revision = "0001_tarefas"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(254), nullable=False, unique=True),
        sa.Column("senha_hash", sa.String(255), nullable=False),
        sa.Column(
            "criado_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_table(
        "sessoes",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "usuario_id",
            sa.Integer(),
            sa.ForeignKey("usuarios.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("nonce", sa.String(64), nullable=False),
        sa.Column("expira_em", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_sessoes_usuario_id", "sessoes", ["usuario_id"])
    with op.batch_alter_table("tarefas") as batch:
        batch.alter_column(
            "criada_em",
            existing_type=sa.DateTime(timezone=True),
            existing_nullable=False,
            server_default=sa.func.now(),
        )
        batch.add_column(sa.Column("usuario_id", sa.Integer(), nullable=True))
        batch.add_column(
            sa.Column(
                "atualizada_em",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            )
        )
        batch.create_foreign_key(
            "fk_tarefas_usuario", "usuarios", ["usuario_id"], ["id"], ondelete="CASCADE"
        )
        batch.create_index("ix_tarefas_usuario_id", ["usuario_id"])
    op.execute(sa.text("UPDATE tarefas SET atualizada_em = criada_em"))
    op.create_table(
        "tarefa_tags",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "tarefa_id",
            sa.Integer(),
            sa.ForeignKey("tarefas.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("nome", sa.String(50), nullable=False),
        sa.Column("posicao", sa.Integer(), nullable=False),
        sa.UniqueConstraint("tarefa_id", "nome", name="uq_tarefa_tag"),
    )
    op.create_index("ix_tarefa_tags_tarefa_id", "tarefa_tags", ["tarefa_id"])


def downgrade():
    raise RuntimeError("Rebaixamento descartaria contas, sessões e tags. Restaure o backup.")
