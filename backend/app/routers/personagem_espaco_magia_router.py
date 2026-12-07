from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db

from app.models.personagem import Personagem
from app.models.personagem_espaco_magia import PersonagemEspacoMagia
from app.models.usuario import Usuario

from app.schemas.personagem_espaco_magia_schema import (
    GastarEspacoMagia,
    PersonagemEspacoMagiaCreate,
    PersonagemEspacoMagiaResponse,
    PersonagemEspacoMagiaUpdate,
)


router = APIRouter(
    prefix="/personagens/{personagem_id}/espacos-magia",
    tags=["Espaços de magia dos personagens"],
)


def buscar_personagem(
    personagem_id: int,
    usuario_id: int,
    db: Session,
):
    personagem = db.scalar(
        select(Personagem).where(
            Personagem.id == personagem_id,
            Personagem.usuario_id == usuario_id,
        )
    )

    if personagem is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Personagem não encontrado.",
        )

    return personagem


def buscar_espaco(
    personagem_id: int,
    espaco_id: int,
    db: Session,
):
    espaco = db.scalar(
        select(PersonagemEspacoMagia).where(
            PersonagemEspacoMagia.id == espaco_id,
            PersonagemEspacoMagia.personagem_id == personagem_id,
        )
    )

    if espaco is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Espaço de magia não encontrado.",
        )

    return espaco


@router.post(
    "/",
    response_model=PersonagemEspacoMagiaResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_espaco_magia(
    personagem_id: int,
    dados: PersonagemEspacoMagiaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    existente = db.scalar(
        select(PersonagemEspacoMagia).where(
            PersonagemEspacoMagia.personagem_id == personagem_id,
            PersonagemEspacoMagia.circulo == dados.circulo,
        )
    )

    if existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este personagem já possui um registro para esse círculo.",
        )

    quantidade_atual = dados.quantidade_atual

    if quantidade_atual is None:
        quantidade_atual = dados.quantidade_maxima

    if quantidade_atual > dados.quantidade_maxima:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A quantidade atual não pode superar a quantidade máxima.",
        )

    espaco = PersonagemEspacoMagia(
        personagem_id=personagem_id,
        circulo=dados.circulo,
        quantidade_maxima=dados.quantidade_maxima,
        quantidade_atual=quantidade_atual,
        recuperacao=dados.recuperacao,
    )

    db.add(espaco)
    db.commit()
    db.refresh(espaco)

    return espaco


@router.get(
    "/",
    response_model=list[PersonagemEspacoMagiaResponse],
)
def listar_espacos_magia(
    personagem_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    espacos = db.scalars(
        select(PersonagemEspacoMagia)
        .where(
            PersonagemEspacoMagia.personagem_id == personagem_id
        )
        .order_by(PersonagemEspacoMagia.circulo)
    ).all()

    return espacos


@router.put(
    "/{espaco_id}",
    response_model=PersonagemEspacoMagiaResponse,
)
def atualizar_espaco_magia(
    personagem_id: int,
    espaco_id: int,
    dados: PersonagemEspacoMagiaUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    espaco = buscar_espaco(
        personagem_id,
        espaco_id,
        db,
    )

    alteracoes = dados.model_dump(exclude_unset=True)

    for campo, valor in alteracoes.items():
        if valor is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"O campo {campo} não pode ser nulo.",
            )

    quantidade_maxima = alteracoes.get(
        "quantidade_maxima",
        espaco.quantidade_maxima,
    )

    quantidade_atual = alteracoes.get(
        "quantidade_atual",
        espaco.quantidade_atual,
    )

    if quantidade_atual > quantidade_maxima:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A quantidade atual não pode superar a quantidade máxima.",
        )

    for campo, valor in alteracoes.items():
        setattr(espaco, campo, valor)

    db.commit()
    db.refresh(espaco)

    return espaco


@router.post(
    "/{espaco_id}/gastar",
    response_model=PersonagemEspacoMagiaResponse,
)
def gastar_espaco_magia(
    personagem_id: int,
    espaco_id: int,
    dados: GastarEspacoMagia,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    espaco = buscar_espaco(
        personagem_id,
        espaco_id,
        db,
    )

    if espaco.quantidade_atual < dados.quantidade:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O personagem não possui espaços suficientes nesse círculo.",
        )

    espaco.quantidade_atual -= dados.quantidade

    db.commit()
    db.refresh(espaco)

    return espaco


@router.delete(
    "/{espaco_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_espaco_magia(
    personagem_id: int,
    espaco_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    espaco = buscar_espaco(
        personagem_id,
        espaco_id,
        db,
    )

    db.delete(espaco)
    db.commit()