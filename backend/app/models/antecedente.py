
from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Antecedente(Base):
    __tablename__ = "antecedentes"

    id: Mapped[int] = mapped_column(primary_key=True)

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    descricao: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    dados: Mapped[dict] = mapped_column(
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
            """
            (oficial = TRUE AND usuario_id IS NULL)
            OR
            (oficial = FALSE AND usuario_id IS NOT NULL)
            """,
            name="ck_antecedente_autoria",
        ),
    )
