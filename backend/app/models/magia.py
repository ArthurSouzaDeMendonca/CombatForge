from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class MagiaCatalogo(Base):
    __tablename__ = "magias_catalogo"

    id: Mapped[int] = mapped_column(primary_key=True)

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    nivel: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    escola: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    tempo_conjuracao: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    alcance: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    componentes: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    materiais: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    duracao: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    concentracao: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    ritual: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    descricao: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    formula_dano: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    formula_cura: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    tipo_dano: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    efeitos_por_circulo: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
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
            "nivel BETWEEN 0 AND 9",
            name="ck_magia_nivel",
        ),
        CheckConstraint(
            """
            (oficial = TRUE AND usuario_id IS NULL)
            OR
            (oficial = FALSE AND usuario_id IS NOT NULL)
            """,
            name="ck_magia_catalogo_autoria",
        ),
    )