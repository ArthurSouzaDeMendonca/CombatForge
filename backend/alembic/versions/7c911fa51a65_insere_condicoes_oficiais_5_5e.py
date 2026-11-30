"""insere condicoes oficiais 5.5e

Revision ID: 7c911fa51a65
Revises: 97e969b2b14a
Create Date: 2026-11-29 14:02:22.091081

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7c911fa51a65'
down_revision: Union[str, Sequence[str], None] = '97e969b2b14a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    condicoes = sa.table(
        "condicoes",
        sa.column("usuario_id", sa.Integer),
        sa.column("nome", sa.String),
        sa.column("descricao", sa.Text),
    )

    op.bulk_insert(
        condicoes,
        [
            {
                "usuario_id": None,
                "nome": "Cego",
                "descricao": (
                    "Não consegue enxergar e falha automaticamente em testes "
                    "de habilidade que dependam da visão. Seus ataques têm "
                    "desvantagem, e ataques contra ele têm vantagem."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Enfeitiçado",
                "descricao": (
                    "Não pode atacar quem o enfeitiçou nem usar habilidades "
                    "ou efeitos mágicos prejudiciais contra essa criatura. "
                    "Quem o enfeitiçou tem vantagem em testes sociais contra ele."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Surdo",
                "descricao": (
                    "Não consegue ouvir e falha automaticamente em testes "
                    "de habilidade que dependam da audição."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Exausto",
                "descricao": (
                    "Possui níveis cumulativos de 1 a 6. Cada nível reduz "
                    "os resultados de testes de d20 em 2 e o deslocamento "
                    "em 1,5 metro. Ao atingir o nível 6, a criatura morre. "
                    "Um descanso longo remove um nível."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Amedrontado",
                "descricao": (
                    "Tem desvantagem em testes de habilidade e ataques "
                    "enquanto a fonte do medo estiver visível. Não pode "
                    "se aproximar voluntariamente dessa fonte."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Agarrado",
                "descricao": (
                    "Seu deslocamento se torna 0 e não pode receber bônus "
                    "de deslocamento. A condição termina se quem o agarrou "
                    "ficar incapacitado ou se um efeito o retirar do alcance "
                    "de quem o está agarrando."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Incapacitado",
                "descricao": (
                    "Não pode realizar ações nem reações. Perde a concentração "
                    "em efeitos que exigem concentração."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Invisível",
                "descricao": (
                    "Não pode ser visto sem sentidos especiais ou magia. "
                    "Seus ataques têm vantagem, e ataques contra ele têm "
                    "desvantagem."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Paralisado",
                "descricao": (
                    "Fica incapacitado, não pode se mover nem falar e falha "
                    "automaticamente em testes de resistência de Força e "
                    "Destreza. Ataques contra ele têm vantagem; ataques "
                    "realizados a até 1,5 metro são acertos críticos se acertarem."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Petrificado",
                "descricao": (
                    "É transformado em uma substância sólida e inanimada. "
                    "Fica incapacitado, não pode se mover nem falar e não "
                    "percebe o ambiente. Tem resistência a todos os danos "
                    "e imunidade a veneno e doenças."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Envenenado",
                "descricao": (
                    "Tem desvantagem em ataques e testes de habilidade."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Caído",
                "descricao": (
                    "Só pode se deslocar rastejando ou levantar-se. "
                    "Tem desvantagem em ataques. Ataques contra ele têm "
                    "vantagem se o atacante estiver a até 1,5 metro; "
                    "caso contrário, têm desvantagem."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Contido",
                "descricao": (
                    "Seu deslocamento se torna 0. Ataques contra ele têm "
                    "vantagem, seus ataques têm desvantagem e ele tem "
                    "desvantagem em testes de resistência de Destreza."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Atordoado",
                "descricao": (
                    "Fica incapacitado, não pode se mover e só consegue "
                    "falar de maneira hesitante. Falha automaticamente em "
                    "testes de resistência de Força e Destreza. Ataques "
                    "contra ele têm vantagem."
                ),
            },
            {
                "usuario_id": None,
                "nome": "Inconsciente",
                "descricao": (
                    "Fica incapacitado, não pode se mover nem falar e não "
                    "percebe o ambiente. Solta o que estiver segurando e "
                    "fica caído. Falha automaticamente em testes de "
                    "resistência de Força e Destreza. Ataques contra ele "
                    "têm vantagem; ataques realizados a até 1,5 metro "
                    "são acertos críticos se acertarem."
                ),
            },
        ],
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM condicoes
        WHERE usuario_id IS NULL
        AND nome IN (
            'Cego',
            'Enfeitiçado',
            'Surdo',
            'Exausto',
            'Amedrontado',
            'Agarrado',
            'Incapacitado',
            'Invisível',
            'Paralisado',
            'Petrificado',
            'Envenenado',
            'Caído',
            'Contido',
            'Atordoado',
            'Inconsciente'
        )
        """
    )