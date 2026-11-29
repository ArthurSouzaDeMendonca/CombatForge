
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class CampanhaCriatura(Base):
    __tablename__ = "campanha_criaturas"

    campanha_id: Mapped[int] = mapped_column(
        ForeignKey("campanhas.id", ondelete="CASCADE"),
        primary_key=True,
    )

    criatura_id: Mapped[int] = mapped_column(
        ForeignKey("criaturas.id", ondelete="CASCADE"),
        primary_key=True,
    )

    data_adicao: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )
