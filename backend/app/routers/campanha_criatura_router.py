
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db

from app.models.campanha import Campanha
from app.models.campanha_criatura import CampanhaCriatura
from app.models.campanha_usuario import CampanhaUsuario
from app.models.criatura import Criatura
from app.models.usuario import Usuario

from app.schemas.campanha_criatura_schema import (
    CampanhaCriaturaResponse,
)

router = APIRouter(
    prefix="/campanhas/{campanha_id}/criaturas",
    tags=["Criaturas da Campanha"],
)


def validar_mestre(
    campanha_id: int,
    db: Session,
    usuario: Usuario,
):
    membro = db.scalar(
        select(CampanhaUsuario).where(
            CampanhaUsuario.campanha_id == campanha_id,
            CampanhaUsuario.usuario_id == usuario.id,
        )
    )

    if membro is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada.",
        )

    if membro.papel != "MESTRE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas o Mestre pode gerenciar as criaturas da campanha.",
        )


@router.post(
    "/{criatura_id}",
    response_model=CampanhaCriaturaResponse,
    status_code=status.HTTP_201_CREATED,
)
def adicionar_criatura(
    campanha_id: int,
    criatura_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    validar_mestre(campanha_id, db, usuario)

    criatura = db.scalar(
        select(Criatura).where(
            Criatura.id == criatura_id,
            Criatura.usuario_id == usuario.id,
        )
    )

    if criatura is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criatura não encontrada.",
        )

    associacao_existente = db.get(
        CampanhaCriatura,
        (campanha_id, criatura_id),
    )

    if associacao_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta criatura já está adicionada à campanha.",
        )

    associacao = CampanhaCriatura(
        campanha_id=campanha_id,
        criatura_id=criatura_id,
    )

    db.add(associacao)
    db.commit()
    db.refresh(associacao)

    return associacao


@router.get(
    "/",
    response_model=list[CampanhaCriaturaResponse],
)
def listar_criaturas_campanha(
    campanha_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    membro = db.scalar(
        select(CampanhaUsuario).where(
            CampanhaUsuario.campanha_id == campanha_id,
            CampanhaUsuario.usuario_id == usuario.id,
        )
    )

    if membro is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campanha não encontrada.",
        )

    associacoes = db.scalars(
        select(CampanhaCriatura)
        .join(
            Criatura,
            Criatura.id == CampanhaCriatura.criatura_id,
        )
        .where(
            CampanhaCriatura.campanha_id == campanha_id,
        )
        .order_by(Criatura.nome)
    ).all()

    return associacoes


@router.delete(
    "/{criatura_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remover_criatura(
    campanha_id: int,
    criatura_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    validar_mestre(campanha_id, db, usuario)

    associacao = db.get(
        CampanhaCriatura,
        (campanha_id, criatura_id),
    )

    if associacao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criatura não encontrada nesta campanha.",
        )

    db.delete(associacao)
    db.commit()

    return None
