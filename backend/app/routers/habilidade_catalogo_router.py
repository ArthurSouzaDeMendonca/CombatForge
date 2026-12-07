
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db
from app.models.classe import Classe
from app.models.habilidade_catalogo import HabilidadeCatalogo
from app.models.personagem_habilidade import PersonagemHabilidade
from app.models.usuario import Usuario
from app.schemas.habilidade_catalogo_schema import (
    HabilidadeCatalogoCreate,
    HabilidadeCatalogoResponse,
    HabilidadeCatalogoUpdate,
)

router = APIRouter(
    prefix="/habilidades",
    tags=["Catálogo de habilidades"],
)


def validar_classe(
    classe_id: int | None,
    usuario_id: int,
    db: Session,
):
    if classe_id is None:
        return

    classe = db.scalar(
        select(Classe).where(
            Classe.id == classe_id,
            or_(
                Classe.oficial.is_(True),
                Classe.usuario_id == usuario_id,
            ),
        )
    )

    if classe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Classe não encontrada ou sem permissão.",
        )


def validar_origem(tipo_origem: str, classe_id: int | None):
    if tipo_origem == "CLASSE" and classe_id is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Habilidades de classe precisam de uma classe associada.",
        )


@router.post(
    "/catalogo",
    response_model=HabilidadeCatalogoResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_habilidade_catalogo(
    dados: HabilidadeCatalogoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    validar_origem(dados.tipo_origem, dados.classe_id)
    validar_classe(dados.classe_id, usuario.id, db)

    habilidade = HabilidadeCatalogo(
        **dados.model_dump(),
        oficial=False,
        usuario_id=usuario.id,
    )

    db.add(habilidade)
    db.commit()
    db.refresh(habilidade)

    return habilidade


@router.get(
    "/catalogo",
    response_model=list[HabilidadeCatalogoResponse],
)
def listar_habilidades_catalogo(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    habilidades = db.scalars(
        select(HabilidadeCatalogo)
        .where(
            or_(
                HabilidadeCatalogo.oficial.is_(True),
                HabilidadeCatalogo.usuario_id == usuario.id,
            )
        )
        .order_by(HabilidadeCatalogo.nome)
    ).all()

    return habilidades


@router.get(
    "/catalogo/{habilidade_id}",
    response_model=HabilidadeCatalogoResponse,
)
def buscar_habilidade_catalogo(
    habilidade_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    habilidade = db.scalar(
        select(HabilidadeCatalogo).where(
            HabilidadeCatalogo.id == habilidade_id,
            or_(
                HabilidadeCatalogo.oficial.is_(True),
                HabilidadeCatalogo.usuario_id == usuario.id,
            ),
        )
    )

    if habilidade is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habilidade não encontrada.",
        )

    return habilidade


@router.put(
    "/catalogo/{habilidade_id}",
    response_model=HabilidadeCatalogoResponse,
)
def atualizar_habilidade_catalogo(
    habilidade_id: int,
    dados: HabilidadeCatalogoUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    habilidade = db.scalar(
        select(HabilidadeCatalogo).where(
            HabilidadeCatalogo.id == habilidade_id,
            HabilidadeCatalogo.usuario_id == usuario.id,
            HabilidadeCatalogo.oficial.is_(False),
        )
    )

    if habilidade is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habilidade personalizada não encontrada.",
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    tipo_origem = alteracoes.get(
        "tipo_origem",
        habilidade.tipo_origem,
    )
    classe_id = alteracoes.get(
        "classe_id",
        habilidade.classe_id,
    )

    validar_origem(tipo_origem, classe_id)
    validar_classe(classe_id, usuario.id, db)

    for campo, valor in alteracoes.items():
        setattr(habilidade, campo, valor)

    db.commit()
    db.refresh(habilidade)

    return habilidade


@router.delete(
    "/catalogo/{habilidade_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_habilidade_catalogo(
    habilidade_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    habilidade = db.scalar(
        select(HabilidadeCatalogo).where(
            HabilidadeCatalogo.id == habilidade_id,
            HabilidadeCatalogo.usuario_id == usuario.id,
            HabilidadeCatalogo.oficial.is_(False),
        )
    )

    if habilidade is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habilidade personalizada não encontrada.",
        )

    em_uso = db.scalar(
        select(PersonagemHabilidade.id).where(
            PersonagemHabilidade.habilidade_id == habilidade_id
        ).limit(1)
    )

    if em_uso is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta habilidade está sendo utilizada por personagens.",
        )

    db.delete(habilidade)
    db.commit()
