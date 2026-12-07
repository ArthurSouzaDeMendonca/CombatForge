from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db

from app.models.classe import Classe
from app.models.magia import MagiaCatalogo
from app.models.magia_classe import MagiaClasse
from app.models.usuario import Usuario

from app.schemas.magia_catalogo_schema import (
    MagiaCatalogoCreate,
    MagiaCatalogoResponse,
    MagiaCatalogoUpdate,
)


router = APIRouter(
    prefix="/magias",
    tags=["Catálogo de magias"],
)


def validar_classes(
    classe_ids: list[int],
    usuario_id: int,
    db: Session,
):
    if len(classe_ids) != len(set(classe_ids)):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A lista contém classes duplicadas.",
        )

    if not classe_ids:
        return

    classes = db.scalars(
        select(Classe).where(
            Classe.id.in_(classe_ids),
            or_(
                Classe.oficial.is_(True),
                Classe.usuario_id == usuario_id,
            ),
        )
    ).all()

    if len(classes) != len(classe_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Uma ou mais classes não foram encontradas ou não podem ser utilizadas.",
        )


def montar_resposta(
    magia: MagiaCatalogo,
    db: Session,
) -> MagiaCatalogoResponse:
    classe_ids = db.scalars(
        select(MagiaClasse.classe_id).where(
            MagiaClasse.magia_id == magia.id
        )
    ).all()

    dados = {
        coluna.name: getattr(magia, coluna.name)
        for coluna in MagiaCatalogo.__table__.columns
    }

    dados["classe_ids"] = classe_ids

    return MagiaCatalogoResponse(**dados)


def buscar_magia_visivel(
    magia_id: int,
    usuario_id: int,
    db: Session,
) -> MagiaCatalogo:
    magia = db.scalar(
        select(MagiaCatalogo).where(
            MagiaCatalogo.id == magia_id,
            or_(
                MagiaCatalogo.oficial.is_(True),
                MagiaCatalogo.usuario_id == usuario_id,
            ),
        )
    )

    if magia is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Magia não encontrada no catálogo.",
        )

    return magia


@router.post(
    "/catalogo",
    response_model=MagiaCatalogoResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_magia_catalogo(
    dados: MagiaCatalogoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    validar_classes(
        dados.classe_ids,
        usuario.id,
        db,
    )

    campos = dados.model_dump(exclude={"classe_ids"})

    magia = MagiaCatalogo(
        **campos,
        oficial=False,
        usuario_id=usuario.id,
    )

    db.add(magia)
    db.flush()

    for classe_id in dados.classe_ids:
        associacao = MagiaClasse(
            magia_id=magia.id,
            classe_id=classe_id,
        )
        db.add(associacao)

    db.commit()
    db.refresh(magia)

    return montar_resposta(magia, db)


@router.get(
    "/catalogo",
    response_model=list[MagiaCatalogoResponse],
)
def listar_magias_catalogo(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    magias = db.scalars(
        select(MagiaCatalogo)
        .where(
            or_(
                MagiaCatalogo.oficial.is_(True),
                MagiaCatalogo.usuario_id == usuario.id,
            )
        )
        .order_by(
            MagiaCatalogo.nivel,
            MagiaCatalogo.nome,
        )
    ).all()

    return [
        montar_resposta(magia, db)
        for magia in magias
    ]


@router.get(
    "/catalogo/{magia_id}",
    response_model=MagiaCatalogoResponse,
)
def buscar_magia_catalogo(
    magia_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    magia = buscar_magia_visivel(
        magia_id,
        usuario.id,
        db,
    )

    return montar_resposta(magia, db)


@router.put(
    "/catalogo/{magia_id}",
    response_model=MagiaCatalogoResponse,
)
def atualizar_magia_catalogo(
    magia_id: int,
    dados: MagiaCatalogoUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    magia = db.scalar(
        select(MagiaCatalogo).where(
            MagiaCatalogo.id == magia_id,
            MagiaCatalogo.usuario_id == usuario.id,
            MagiaCatalogo.oficial.is_(False),
        )
    )

    if magia is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Magia personalizada não encontrada.",
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    classe_ids = alteracoes.pop("classe_ids", None)

    if classe_ids is not None:
        validar_classes(
            classe_ids,
            usuario.id,
            db,
        )

    for campo, valor in alteracoes.items():
        setattr(magia, campo, valor)

    if classe_ids is not None:
        db.query(MagiaClasse).filter(
            MagiaClasse.magia_id == magia.id
        ).delete(synchronize_session=False)

        for classe_id in classe_ids:
            db.add(
                MagiaClasse(
                    magia_id=magia.id,
                    classe_id=classe_id,
                )
            )

    db.commit()
    db.refresh(magia)

    return montar_resposta(magia, db)


@router.delete(
    "/catalogo/{magia_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_magia_catalogo(
    magia_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    magia = db.scalar(
        select(MagiaCatalogo).where(
            MagiaCatalogo.id == magia_id,
            MagiaCatalogo.usuario_id == usuario.id,
            MagiaCatalogo.oficial.is_(False),
        )
    )

    if magia is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Magia personalizada não encontrada.",
        )

    db.delete(magia)
    db.commit()