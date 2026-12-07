
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PersonagemHabilidade(Base):
    __tablename__ = "personagem_habilidades"

    id: Mapped[int] = mapped_column(primary_key=True)

    personagem_id: Mapped[int] = mapped_column(
        ForeignKey("personagens.id", ondelete="CASCADE"),
        nullable=False,
    )

    habilidade_id: Mapped[int] = mapped_column(
        ForeignKey("habilidades_catalogo.id", ondelete="CASCADE"),
        nullable=False,
    )

    usos_maximos: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    usos_atuais: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    recuperacao: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="DESCANSO_LONGO",
    )

    __table_args__ = (
        UniqueConstraint(
            "personagem_id",
            "habilidade_id",
            name="uq_personagem_habilidade",
        ),
        CheckConstraint(
            "usos_maximos IS NULL OR usos_maximos >= 0",
            name="ck_personagem_habilidade_usos_maximos",
        ),
        CheckConstraint(
            "usos_atuais IS NULL OR usos_atuais >= 0",
            name="ck_personagem_habilidade_usos_atuais",
        ),
        CheckConstraint(
            "recuperacao IN ('DESCANSO_CURTO', 'DESCANSO_LONGO', 'NENHUMA')",
            name="ck_personagem_habilidade_recuperacao",
        ),
    )
