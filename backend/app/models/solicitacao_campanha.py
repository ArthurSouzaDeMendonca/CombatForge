
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class SolicitacaoCampanha(Base):
    __tablename__ = "solicitacoes_campanha"

    id: Mapped[int] = mapped_column(primary_key=True)

    campanha_id: Mapped[int] = mapped_column(
        ForeignKey("campanhas.id", ondelete="CASCADE"),
        nullable=False,
    )

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        nullable=False,
    )

    personagem_id: Mapped[int] = mapped_column(
        ForeignKey("personagens.id", ondelete="RESTRICT"),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="PENDENTE",
        server_default="PENDENTE",
        nullable=False,
    )

    data_criacao: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDENTE', 'APROVADA', 'RECUSADA')",
            name="ck_solicitacao_campanha_status",
        ),
        Index(
            "uq_solicitacao_pendente",
            "campanha_id",
            "usuario_id",
            unique=True,
            postgresql_where=text("status = 'PENDENTE'"),
        ),
    )
