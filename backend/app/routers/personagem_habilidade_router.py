
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db
from app.models.habilidade_catalogo import HabilidadeCatalogo
from app.models.personagem import Personagem
from app.models.personagem_habilidade import PersonagemHabilidade
from app.models.usuario import Usuario
from app.schemas.personagem_habilidade_schema import (
    PersonagemHabilidadeCreate,
    PersonagemHabilidadeUpdate,
    PersonagemHabilidadeResponse,
)

router = APIRouter(
    prefix="/personagens/{personagem_id}/habilidades-adquiridas",
    tags=["Habilidades dos personagens"],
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


def buscar_habilidade_visivel(
    habilidade_id: int,
    usuario_id: int,
    db: Session,
):
    habilidade = db.scalar(
        select(HabilidadeCatalogo).where(
            HabilidadeCatalogo.id == habilidade_id,
            or_(
                HabilidadeCatalogo.oficial.is_(True),
                HabilidadeCatalogo.usuario_id == usuario_id,
            ),
        )
    )

    if habilidade is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habilidade não encontrada no catálogo.",
        )

    return habilidade


@router.post(
    "/",
    response_model=PersonagemHabilidadeResponse,
    status_code=status.HTTP_201_CREATED,
)
def adicionar_habilidade(
    personagem_id: int,
    dados: PersonagemHabilidadeCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    buscar_habilidade_visivel(
        dados.habilidade_id,
        usuario.id,
        db,
    )

    existente = db.scalar(
        select(PersonagemHabilidade).where(
            PersonagemHabilidade.personagem_id == personagem_id,
            PersonagemHabilidade.habilidade_id == dados.habilidade_id,
        )
    )

    if existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este personagem já possui essa habilidade.",
        )

    if (
        dados.usos_maximos is not None
        and dados.usos_atuais is not None
        and dados.usos_atuais > dados.usos_maximos
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Os usos atuais não podem superar os usos máximos.",
        )

    usos_atuais = dados.usos_atuais

    if usos_atuais is None:
        usos_atuais = dados.usos_maximos

    associacao = PersonagemHabilidade(
        personagem_id=personagem_id,
        habilidade_id=dados.habilidade_id,
        usos_maximos=dados.usos_maximos,
        usos_atuais=usos_atuais,
    )

    db.add(associacao)
    db.commit()
    db.refresh(associacao)

    return associacao


@router.get(
    "/",
    response_model=list[PersonagemHabilidadeResponse],
)
def listar_habilidades_personagem(
    personagem_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    habilidades = db.scalars(
        select(PersonagemHabilidade)
        .where(
            PersonagemHabilidade.personagem_id == personagem_id
        )
        .order_by(PersonagemHabilidade.id)
    ).all()

    return habilidades


@router.put(
    "/{associacao_id}",
    response_model=PersonagemHabilidadeResponse,
)
def atualizar_habilidade_personagem(
    personagem_id: int,
    associacao_id: int,
    dados: PersonagemHabilidadeUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    associacao = db.scalar(
        select(PersonagemHabilidade).where(
            PersonagemHabilidade.id == associacao_id,
            PersonagemHabilidade.personagem_id == personagem_id,
        )
    )

    if associacao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habilidade não encontrada na ficha.",
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    usos_maximos = alteracoes.get(
        "usos_maximos",
        associacao.usos_maximos,
    )
    usos_atuais = alteracoes.get(
        "usos_atuais",
        associacao.usos_atuais,
    )

    if (
        usos_maximos is not None
        and usos_atuais is not None
        and usos_atuais > usos_maximos
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Os usos atuais não podem superar os usos máximos.",
        )

    for campo, valor in alteracoes.items():
        setattr(associacao, campo, valor)

    db.commit()
    db.refresh(associacao)

    return associacao


@router.delete(
    "/{associacao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remover_habilidade_personagem(
    personagem_id: int,
    associacao_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(personagem_id, usuario.id, db)

    associacao = db.scalar(
        select(PersonagemHabilidade).where(
            PersonagemHabilidade.id == associacao_id,
            PersonagemHabilidade.personagem_id == personagem_id,
        )
    )

    if associacao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habilidade não encontrada na ficha.",
        )

    db.delete(associacao)
    db.commit()
