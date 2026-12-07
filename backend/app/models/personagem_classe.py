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
    from app.models.personagem import Personagem
    from app.models.personagem_classe_progressao import PersonagemClasseProgressao


class PersonagemClasse(Base):
    __tablename__ = "personagem_classes"

    id: Mapped[int] = mapped_column(primary_key=True)

    personagem_id: Mapped[int] = mapped_column(
        ForeignKey("personagens.id", ondelete="CASCADE"),
        nullable=False,
    )

    classe_id: Mapped[int] = mapped_column(
        ForeignKey("classes.id", ondelete="RESTRICT"),
        nullable=False,
    )

    nivel: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )

    dados_classe_snapshot: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    personagem: Mapped["Personagem"] = relationship(
        "Personagem",
        back_populates="classes",
    )

    classe: Mapped["Classe"] = relationship("Classe")

    progressao: Mapped[list["PersonagemClasseProgressao"]] = relationship(
        "PersonagemClasseProgressao",
        back_populates="personagem_classe",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="PersonagemClasseProgressao.nivel",
    )

    __table_args__ = (
        UniqueConstraint(
            "personagem_id",
            "classe_id",
            name="uq_personagem_classe",
        ),
        CheckConstraint(
            "nivel BETWEEN 1 AND 20",
            name="ck_personagem_classe_nivel",
        ),
    )
