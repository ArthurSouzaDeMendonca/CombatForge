from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class MagiaClasse(Base):
    __tablename__ = "magias_classes"

    magia_id: Mapped[int] = mapped_column(
        ForeignKey("magias_catalogo.id", ondelete="CASCADE"),
        primary_key=True,
    )

    classe_id: Mapped[int] = mapped_column(
        ForeignKey("classes.id", ondelete="CASCADE"),
        primary_key=True,
    )