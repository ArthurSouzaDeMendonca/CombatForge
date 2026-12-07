
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db
from app.models.antecedente import Antecedente
from app.models.usuario import Usuario
from app.schemas.antecedente_schema import (
    AntecedenteCreate,
    AntecedenteResponse,
    AntecedenteUpdate,
)

router = APIRouter(
    prefix="/antecedentes",
    tags=["Catálogo de antecedentes"],
)


@router.post(
    "/catalogo",
    response_model=AntecedenteResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_antecedente(
    dados: AntecedenteCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    antecedente = Antecedente(
        **dados.model_dump(),
        oficial=False,
        usuario_id=usuario.id,
    )

    db.add(antecedente)
    db.commit()
    db.refresh(antecedente)

    return antecedente


@router.get(
    "/catalogo",
    response_model=list[AntecedenteResponse],
)
def listar_antecedentes(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    antecedentes = db.scalars(
        select(Antecedente)
        .where(
            or_(
                Antecedente.oficial.is_(True),
                Antecedente.usuario_id == usuario.id,
            )
        )
        .order_by(Antecedente.nome)
    ).all()

    return antecedentes


@router.get(
    "/catalogo/{antecedente_id}",
    response_model=AntecedenteResponse,
)
def buscar_antecedente(
    antecedente_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    antecedente = db.scalar(
        select(Antecedente).where(
            Antecedente.id == antecedente_id,
            or_(
                Antecedente.oficial.is_(True),
                Antecedente.usuario_id == usuario.id,
            ),
        )
    )

    if antecedente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Antecedente não encontrado.",
        )

    return antecedente


@router.put(
    "/catalogo/{antecedente_id}",
    response_model=AntecedenteResponse,
)
def atualizar_antecedente(
    antecedente_id: int,
    dados: AntecedenteUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    antecedente = db.scalar(
        select(Antecedente).where(
            Antecedente.id == antecedente_id,
            Antecedente.usuario_id == usuario.id,
            Antecedente.oficial.is_(False),
        )
    )

    if antecedente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Antecedente personalizado não encontrado.",
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    if any(
        alteracoes[campo] is None
        for campo in ("nome", "dados")
        if campo in alteracoes
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Nome e dados não podem ser nulos.",
        )

    for campo, valor in alteracoes.items():
        setattr(antecedente, campo, valor)

    db.commit()
    db.refresh(antecedente)

    return antecedente


@router.delete(
    "/catalogo/{antecedente_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_antecedente(
    antecedente_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    antecedente = db.scalar(
        select(Antecedente).where(
            Antecedente.id == antecedente_id,
            Antecedente.usuario_id == usuario.id,
            Antecedente.oficial.is_(False),
        )
    )

    if antecedente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Antecedente personalizado não encontrado.",
        )

    db.delete(antecedente)
    db.commit()
