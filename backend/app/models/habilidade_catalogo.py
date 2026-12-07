
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class HabilidadeCatalogo(Base):
    __tablename__ = "habilidades_catalogo"

    id: Mapped[int] = mapped_column(primary_key=True)

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    descricao: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    duracao: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    tipo_origem: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    classe_id: Mapped[int | None] = mapped_column(
        ForeignKey("classes.id", ondelete="CASCADE"),
        nullable=True,
    )

    oficial: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    usuario_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            """
            tipo_origem IN (
                'CLASSE',
                'ESPECIE',
                'ANTECEDENTE',
                'TALENTO',
                'OUTRA'
            )
            """,
            name="ck_habilidade_tipo_origem",
        ),
        CheckConstraint(
            """
            (oficial = TRUE AND usuario_id IS NULL)
            OR
            (oficial = FALSE AND usuario_id IS NOT NULL)
            """,
            name="ck_habilidade_catalogo_autoria",
        ),
        CheckConstraint(
            """
            tipo_origem != 'CLASSE'
            OR classe_id IS NOT NULL
            """,
            name="ck_habilidade_classe_obrigatoria",
        ),
    )
