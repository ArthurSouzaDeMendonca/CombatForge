from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.auth import get_usuario_atual
from app.database import get_db

from app.models.condicao import Condicao
from app.models.usuario import Usuario
from app.models.condicao_aplicada import CondicaoAplicada

from app.schemas.condicao_schema import (
    CondicaoCreate,
    CondicaoResponse,
    CondicaoUpdate
)


router = APIRouter(
    prefix="/condicoes",
    tags=["Condições"],
)


@router.post(
    "/",
    response_model=CondicaoResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_condicao(
    dados: CondicaoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    nome = dados.nome.strip()

    if not nome:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O nome da condição não pode estar vazio.",
        )

    condicao_existente = db.scalar(
        select(Condicao).where(
            Condicao.usuario_id == usuario.id,
            Condicao.nome.ilike(nome),
        )
    )

    if condicao_existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Você já possui uma condição com esse nome.",
        )

    condicao = Condicao(
        usuario_id=usuario.id,
        nome=nome,
        descricao=dados.descricao.strip(),
    )

    db.add(condicao)
    db.commit()
    db.refresh(condicao)

    return condicao


@router.get(
    "/",
    response_model=list[CondicaoResponse],
)
def listar_condicoes(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    condicoes = db.scalars(
        select(Condicao)
        .where(
            or_(
                Condicao.usuario_id.is_(None),
                Condicao.usuario_id == usuario.id,
            )
        )
        .order_by(Condicao.nome)
    ).all()

    return condicoes

@router.put(
    "/{condicao_id}",
    response_model=CondicaoResponse,
)
def atualizar_condicao(
    condicao_id: int,
    dados: CondicaoUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    condicao = db.get(Condicao, condicao_id)

    if condicao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição não encontrada.",
        )

    if condicao.usuario_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Condições oficiais não podem ser editadas.",
        )

    if condicao.usuario_id != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição personalizada não encontrada.",
        )

    nome = dados.nome.strip()
    descricao = dados.descricao.strip()

    if not nome or not descricao:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Nome e descrição não podem estar vazios.",
        )

    condicao_existente = db.scalar(
        select(Condicao).where(
            Condicao.usuario_id == usuario.id,
            Condicao.nome.ilike(nome),
            Condicao.id != condicao_id,
        )
    )

    if condicao_existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Você já possui uma condição com esse nome.",
        )

    condicao.nome = nome
    condicao.descricao = descricao

    db.commit()
    db.refresh(condicao)

    return condicao





@router.delete(
    "/{condicao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_condicao(
    condicao_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    condicao = db.get(Condicao, condicao_id)

    if condicao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição não encontrada.",
        )

    if condicao.usuario_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Condições oficiais não podem ser excluídas.",
        )

    if condicao.usuario_id != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição personalizada não encontrada.",
        )

    condicao_aplicada = db.scalar(
        select(CondicaoAplicada.id)
        .where(CondicaoAplicada.condicao_id == condicao_id)
        .limit(1)
    )

    if condicao_aplicada is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Não é possível excluir esta condição enquanto "
                "ela estiver aplicada a algum personagem ou criatura."
            ),
        )

    db.delete(condicao)
    db.commit()