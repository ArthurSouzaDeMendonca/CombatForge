from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PersonagemMagia(Base):
    __tablename__ = "personagem_magias"

    id: Mapped[int] = mapped_column(primary_key=True)

    personagem_id: Mapped[int] = mapped_column(
        ForeignKey("personagens.id", ondelete="CASCADE"),
        nullable=False,
    )

    magia_id: Mapped[int] = mapped_column(
        ForeignKey("magias_catalogo.id", ondelete="RESTRICT"),
        nullable=False,
    )

    preparada: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    origem: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="CLASSE",
    )

    detalhe_origem: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "personagem_id",
            "magia_id",
            name="uq_personagem_magia",
        ),
        CheckConstraint(
            "origem IN ('CLASSE', 'ESPECIE', 'ANTECEDENTE', 'TALENTO', 'OUTRA')",
            name="ck_personagem_magia_origem",
        ),
    )