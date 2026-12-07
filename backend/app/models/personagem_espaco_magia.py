from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PersonagemEspacoMagia(Base):
    __tablename__ = "personagem_espacos_magia"

    id: Mapped[int] = mapped_column(primary_key=True)

    personagem_id: Mapped[int] = mapped_column(
        ForeignKey("personagens.id", ondelete="CASCADE"),
        nullable=False,
    )

    circulo: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    quantidade_maxima: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    quantidade_atual: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    recuperacao: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="DESCANSO_LONGO",
    )

    __table_args__ = (
        UniqueConstraint(
            "personagem_id",
            "circulo",
            name="uq_personagem_espaco_magia",
        ),
        CheckConstraint(
            "circulo BETWEEN 1 AND 9",
            name="ck_personagem_espaco_circulo",
        ),
        CheckConstraint(
            "quantidade_maxima >= 0",
            name="ck_personagem_espaco_maximo",
        ),
        CheckConstraint(
            "quantidade_atual >= 0 AND quantidade_atual <= quantidade_maxima",
            name="ck_personagem_espaco_atual",
        ),
        CheckConstraint(
            "recuperacao IN ('DESCANSO_CURTO', 'DESCANSO_LONGO', 'NENHUMA')",
            name="ck_personagem_espaco_recuperacao",
        ),
    )