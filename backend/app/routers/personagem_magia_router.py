from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db

from app.models.classe import Classe
from app.models.magia import MagiaCatalogo
from app.models.magia_classe import MagiaClasse
from app.models.personagem import Personagem
from app.models.personagem_magia import PersonagemMagia
from app.models.usuario import Usuario

from app.schemas.personagem_magia_schema import (
    PersonagemMagiaCreate,
    PersonagemMagiaResponse,
    PersonagemMagiaUpdate,
)


router = APIRouter(
    prefix="/personagens/{personagem_id}/magias",
    tags=["Magias dos personagens"],
)


def buscar_personagem(
    personagem_id: int,
    usuario_id: int,
    db: Session,
) -> Personagem:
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


def validar_classe_da_magia(
    personagem: Personagem,
    magia: MagiaCatalogo,
    db: Session,
):
    classes_permitidas = db.scalars(
        select(Classe.nome)
        .join(
            MagiaClasse,
            MagiaClasse.classe_id == Classe.id,
        )
        .where(MagiaClasse.magia_id == magia.id)
    ).all()

    # Sem classes associadas, a magia não possui restrição de classe.
    if not classes_permitidas:
        return

    nome_classe_personagem = personagem.classe.strip().casefold()

    classe_permitida = any(
        nome.strip().casefold() == nome_classe_personagem
        for nome in classes_permitidas
    )

    if not classe_permitida:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "A classe deste personagem não está entre as classes "
                "permitidas para essa magia."
            ),
        )


@router.post(
    "/",
    response_model=PersonagemMagiaResponse,
    status_code=status.HTTP_201_CREATED,
)
def adicionar_magia_personagem(
    personagem_id: int,
    dados: PersonagemMagiaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    personagem = buscar_personagem(
        personagem_id,
        usuario.id,
        db,
    )

    magia = buscar_magia_visivel(
        dados.magia_id,
        usuario.id,
        db,
    )

    validar_classe_da_magia(
        personagem,
        magia,
        db,
    )

    existente = db.scalar(
        select(PersonagemMagia).where(
            PersonagemMagia.personagem_id == personagem_id,
            PersonagemMagia.magia_id == dados.magia_id,
        )
    )

    if existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este personagem já conhece essa magia.",
        )

    associacao = PersonagemMagia(
        personagem_id=personagem_id,
        magia_id=dados.magia_id,
        preparada=dados.preparada,
        origem=dados.origem,
        detalhe_origem=dados.detalhe_origem,
    )

    db.add(associacao)
    db.commit()
    db.refresh(associacao)

    return associacao


@router.get(
    "/",
    response_model=list[PersonagemMagiaResponse],
)
def listar_magias_personagem(
    personagem_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(
        personagem_id,
        usuario.id,
        db,
    )

    magias = db.scalars(
        select(PersonagemMagia)
        .where(
            PersonagemMagia.personagem_id == personagem_id
        )
        .order_by(PersonagemMagia.id)
    ).all()

    return magias


@router.put(
    "/{associacao_id}",
    response_model=PersonagemMagiaResponse,
)
def atualizar_magia_personagem(
    personagem_id: int,
    associacao_id: int,
    dados: PersonagemMagiaUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(
        personagem_id,
        usuario.id,
        db,
    )

    associacao = db.scalar(
        select(PersonagemMagia).where(
            PersonagemMagia.id == associacao_id,
            PersonagemMagia.personagem_id == personagem_id,
        )
    )

    if associacao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Magia não encontrada na ficha.",
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    # Estes campos não podem receber null no banco.
    if "preparada" in alteracoes and alteracoes["preparada"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O campo preparada não pode ser nulo.",
        )

    if "origem" in alteracoes and alteracoes["origem"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O campo origem não pode ser nulo.",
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
def remover_magia_personagem(
    personagem_id: int,
    associacao_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_usuario_atual),
):
    buscar_personagem(
        personagem_id,
        usuario.id,
        db,
    )

    associacao = db.scalar(
        select(PersonagemMagia).where(
            PersonagemMagia.id == associacao_id,
            PersonagemMagia.personagem_id == personagem_id,
        )
    )

    if associacao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Magia não encontrada na ficha.",
        )

    db.delete(associacao)
    db.commit()