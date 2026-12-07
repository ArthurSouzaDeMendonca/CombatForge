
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


class Classe(Base):
    __tablename__ = "classes"

    id: Mapped[int] = mapped_column(primary_key=True)

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    descricao: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    dado_vida: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    atributo_principal: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
    )

    salvaguardas: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
    )

    proficiencias_armaduras: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    proficiencias_armas: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    proficiencias_ferramentas: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    pericias_disponiveis: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
    )

    quantidade_pericias_escolher: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    equipamento_inicial: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    progressao: Mapped[dict] = mapped_column(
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
            "dado_vida IN (6, 8, 10, 12)",
            name="ck_classe_dado_vida",
        ),
        CheckConstraint(
            "quantidade_pericias_escolher >= 0",
            name="ck_classe_quantidade_pericias",
        ),
        CheckConstraint(
            """
            (oficial = TRUE AND usuario_id IS NULL)
            OR
            (oficial = FALSE AND usuario_id IS NOT NULL)
            """,
            name="ck_classe_autoria",
        ),
    )
