
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db
from app.models.especie import Especie
from app.models.usuario import Usuario
from app.schemas.especie_schema import (
    EspecieCreate,
    EspecieResponse,
    EspecieUpdate,
)

router = APIRouter(
    prefix="/especies",
    tags=["Catálogo de espécies"],
)


@router.post(
    "/catalogo",
    response_model=EspecieResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_especie(
    dados: EspecieCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    especie = Especie(
        **dados.model_dump(),
        oficial=False,
        usuario_id=usuario.id,
    )

    db.add(especie)
    db.commit()
    db.refresh(especie)

    return especie


@router.get(
    "/catalogo",
    response_model=list[EspecieResponse],
)
def listar_especies(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    especies = db.scalars(
        select(Especie)
        .where(
            or_(
                Especie.oficial.is_(True),
                Especie.usuario_id == usuario.id,
            )
        )
        .order_by(Especie.nome)
    ).all()

    return especies


@router.get(
    "/catalogo/{especie_id}",
    response_model=EspecieResponse,
)
def buscar_especie(
    especie_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    especie = db.scalar(
        select(Especie).where(
            Especie.id == especie_id,
            or_(
                Especie.oficial.is_(True),
                Especie.usuario_id == usuario.id,
            ),
        )
    )

    if especie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Espécie não encontrada.",
        )

    return especie


@router.put(
    "/catalogo/{especie_id}",
    response_model=EspecieResponse,
)
def atualizar_especie(
    especie_id: int,
    dados: EspecieUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    especie = db.scalar(
        select(Especie).where(
            Especie.id == especie_id,
            Especie.usuario_id == usuario.id,
            Especie.oficial.is_(False),
        )
    )

    if especie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Espécie personalizada não encontrada.",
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
        setattr(especie, campo, valor)

    db.commit()
    db.refresh(especie)

    return especie


@router.delete(
    "/catalogo/{especie_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_especie(
    especie_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    especie = db.scalar(
        select(Especie).where(
            Especie.id == especie_id,
            Especie.usuario_id == usuario.id,
            Especie.oficial.is_(False),
        )
    )

    if especie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Espécie personalizada não encontrada.",
        )

    db.delete(especie)
    db.commit()
