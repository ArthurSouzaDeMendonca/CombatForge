"""reorganiza sistema de condicoes

Revision ID: d6805d80fb74
Revises: 187430cd38f8
Create Date: 2026-11-29 12:54:02.543387

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "d6805d80fb74"
down_revision: Union[str, Sequence[str], None] = "187430cd38f8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Criar o catálogo de condições.
    op.create_table(
        "condicoes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=True),
        sa.Column("nome", sa.String(length=80), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["usuario_id"],
            ["usuarios.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "usuario_id",
            "nome",
            name="uq_condicao_usuario_nome",
        ),
    )

    # 2. Criar a tabela de condições aplicadas.
    op.create_table(
        "condicoes_aplicadas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("condicao_id", sa.Integer(), nullable=False),
        sa.Column("personagem_id", sa.Integer(), nullable=True),
        sa.Column("criatura_id", sa.Integer(), nullable=True),
        sa.Column("duracao", sa.String(length=100), nullable=True),
        sa.Column(
            "data_aplicacao",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            """
            (
                personagem_id IS NOT NULL
                AND criatura_id IS NULL
            )
            OR
            (
                personagem_id IS NULL
                AND criatura_id IS NOT NULL
            )
            """,
            name="ck_condicao_aplicada_alvo",
        ),
        sa.ForeignKeyConstraint(
            ["condicao_id"],
            ["condicoes.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["criatura_id"],
            ["criaturas.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["personagem_id"],
            ["personagens.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.execute(
        sa.text(
            """
            INSERT INTO condicoes (usuario_id, nome, descricao)
            SELECT DISTINCT
                NULL::INTEGER,
                nome,'
                COALESCE(
                    descricao,
                    'Condição migrada do sistema anterior.'
                )
            FROM condicoes_combate
            """
        )
    )

    # 4. Transferir as aplicações antigas.
    #
    # O participante do combate indica se a condição estava
    # aplicada a um personagem ou a uma criatura.
    # A duração numérica será convertida para texto.
    op.execute(
        sa.text(
            """
            INSERT INTO condicoes_aplicadas (
                condicao_id,
                personagem_id,
                criatura_id,
                duracao
            )
            SELECT
                c.id,
                cp.personagem_id,
                cp.criatura_id,
                CASE
                    WHEN cc.duracao_rodadas IS NOT NULL
                    THEN cc.duracao_rodadas::text || ' rodadas'
                    ELSE NULL
                END
            FROM condicoes_combate cc
            JOIN combate_participantes cp
                ON cp.id = cc.participante_id
            JOIN condicoes c
                ON c.usuario_id IS NULL
                AND c.nome = cc.nome
                AND c.descricao = COALESCE(
                    cc.descricao,
                    'Condição migrada do sistema anterior.'
                )
            """
        )
    )

    # 5. Somente agora remover a tabela antiga.
    op.drop_table("condicoes_combate")


def downgrade() -> None:
    # Recriar a tabela antiga.
    op.create_table(
        "condicoes_combate",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("participante_id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(length=80), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=True),
        sa.Column("duracao_rodadas", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "duracao_rodadas IS NULL OR duracao_rodadas > 0",
            name="ck_condicao_duracao_positiva",
        ),
        sa.ForeignKeyConstraint(
            ["participante_id"],
            ["combate_participantes.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Restaurar aplicações que ainda possam ser associadas
    # a participantes de combate.
    op.execute(
        sa.text(
            """
            INSERT INTO condicoes_combate (
                participante_id,
                nome,
                descricao,
                duracao_rodadas
            )
            SELECT
                cp.id,
                c.nome,
                c.descricao,
                CASE
                    WHEN ca.duracao ~ '^[0-9]+ rodadas$'
                    THEN split_part(ca.duracao, ' ', 1)::integer
                    ELSE NULL
                END
            FROM condicoes_aplicadas ca
            JOIN condicoes c
                ON c.id = ca.condicao_id
            JOIN combate_participantes cp
                ON (
                    cp.personagem_id = ca.personagem_id
                    AND ca.personagem_id IS NOT NULL
                )
                OR (
                    cp.criatura_id = ca.criatura_id
                    AND ca.criatura_id IS NOT NULL
                )
            """
        )
    )

    # Remover as tabelas novas.
    op.drop_table("condicoes_aplicadas")
    op.drop_table("condicoes")