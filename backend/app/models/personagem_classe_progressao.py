from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.personagem_classe import PersonagemClasse


class PersonagemClasseProgressao(Base):
    __tablename__ = "personagem_classe_progressao"

    id: Mapped[int] = mapped_column(primary_key=True)

    personagem_classe_id: Mapped[int] = mapped_column(
        ForeignKey("personagem_classes.id", ondelete="CASCADE"),
        nullable=False,
    )

    nivel: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    escolhas: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    dados_nivel_snapshot: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    personagem_classe: Mapped["PersonagemClasse"] = relationship(
        "PersonagemClasse",
        back_populates="progressao",
    )

    __table_args__ = (
        UniqueConstraint(
            "personagem_classe_id",
            "nivel",
            name="uq_personagem_classe_progressao_nivel",
        ),
        CheckConstraint(
            "nivel BETWEEN 1 AND 20",
            name="ck_personagem_classe_progressao_nivel",
        ),
    )
