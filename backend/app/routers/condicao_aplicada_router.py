
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_usuario_atual
from app.database import get_db

from app.models.campanha_usuario import CampanhaUsuario
from app.models.campanha_criatura import CampanhaCriatura
from app.models.condicao import Condicao
from app.models.condicao_aplicada import CondicaoAplicada
from app.models.criatura import Criatura

from app.schemas.condicao_schema import (
    CondicaoAplicadaCreate,
    CondicaoAplicadaResponse,
)

router = APIRouter(prefix="/campanhas", tags=["Condições Aplicadas"])


def validar_acesso_personagem(
    db: Session,
    campanha_id: int,
    personagem_id: int,
    usuario,
    exigir_mestre: bool = False,
):
    # Verifica se o usuário participa da campanha.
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

    # Verifica se o personagem está associado à campanha.
    personagem_na_campanha = db.scalar(
        select(CampanhaUsuario).where(
            CampanhaUsuario.campanha_id == campanha_id,
            CampanhaUsuario.personagem_id == personagem_id,
        )
    )

    if personagem_na_campanha is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Personagem não encontrado nesta campanha.",
        )

    # Apenas o Mestre pode aplicar ou remover condições.
    if exigir_mestre and membro.papel != "MESTRE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas o Mestre pode realizar esta ação.",
        )

    # O jogador só pode consultar as condições do próprio personagem.
    if membro.papel == "JOGADOR":
        if membro.personagem_id != personagem_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para acessar este personagem.",
            )

    return membro


def validar_acesso_criatura(
    db: Session,
    campanha_id: int,
    criatura_id: int,
    usuario,
):
    # Verifica se o usuário é participante da campanha.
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

    # Apenas o Mestre pode gerenciar condições de criaturas.
    if membro.papel != "MESTRE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas o Mestre pode acessar as condições das criaturas.",
        )

    # Verifica se a criatura está vinculada à campanha.
    associacao = db.get(
        CampanhaCriatura,
        (campanha_id, criatura_id),
    )

    if associacao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criatura não encontrada nesta campanha.",
        )

    return associacao



@router.post(
    "/{campanha_id}/personagens/{personagem_id}/condicoes",
    response_model=CondicaoAplicadaResponse,
    status_code=status.HTTP_201_CREATED,
)
def aplicar_condicao(
    campanha_id: int,
    personagem_id: int,
    dados: CondicaoAplicadaCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_atual),
):
    validar_acesso_personagem(
        db,
        campanha_id,
        personagem_id,
        usuario,
        exigir_mestre=True,
    )

    condicao = db.get(Condicao, dados.condicao_id)

    if condicao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição não encontrada.",
        )

    # O Mestre só pode aplicar condições oficiais ou criadas por ele.
    if condicao.usuario_id not in (None, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição não encontrada.",
        )

    aplicacao_existente = db.scalar(
        select(CondicaoAplicada).where(
            CondicaoAplicada.condicao_id == dados.condicao_id,
            CondicaoAplicada.personagem_id == personagem_id,
        )
    )

    if aplicacao_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta condição já está aplicada ao personagem.",
        )

    aplicacao = CondicaoAplicada(
        condicao_id=dados.condicao_id,
        personagem_id=personagem_id,
        duracao=dados.duracao.strip() if dados.duracao else None,
    )

    db.add(aplicacao)
    db.commit()
    db.refresh(aplicacao)

    return aplicacao


@router.get(
    "/{campanha_id}/personagens/{personagem_id}/condicoes",
    response_model=list[CondicaoAplicadaResponse],
)
def listar_condicoes_personagem(
    campanha_id: int,
    personagem_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_atual),
):
    validar_acesso_personagem(
        db,
        campanha_id,
        personagem_id,
        usuario,
    )

    aplicacoes = db.scalars(
        select(CondicaoAplicada).where(
            CondicaoAplicada.personagem_id == personagem_id
        ).order_by(CondicaoAplicada.data_aplicacao)
    ).all()

    return aplicacoes


@router.delete(
    "/{campanha_id}/personagens/{personagem_id}/condicoes/{aplicacao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remover_condicao(
    campanha_id: int,
    personagem_id: int,
    aplicacao_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_atual),
):
    validar_acesso_personagem(
        db,
        campanha_id,
        personagem_id,
        usuario,
        exigir_mestre=True,
    )

    aplicacao = db.scalar(
        select(CondicaoAplicada).where(
            CondicaoAplicada.id == aplicacao_id,
            CondicaoAplicada.personagem_id == personagem_id,
        )
    )

    if aplicacao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição aplicada não encontrada.",
        )

    db.delete(aplicacao)
    db.commit()

    return None



@router.post(
    "/{campanha_id}/criaturas/{criatura_id}/condicoes",
    response_model=CondicaoAplicadaResponse,
    status_code=status.HTTP_201_CREATED,
)
def aplicar_condicao_criatura(
    campanha_id: int,
    criatura_id: int,
    dados: CondicaoAplicadaCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_atual),
):
    validar_acesso_criatura(
        db,
        campanha_id,
        criatura_id,
        usuario,
    )

    condicao = db.get(Condicao, dados.condicao_id)

    if condicao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição não encontrada.",
        )

    # O Mestre só pode aplicar condições oficiais
    # ou condições personalizadas criadas por ele.
    if condicao.usuario_id not in (None, usuario.id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição não encontrada.",
        )

    aplicacao_existente = db.scalar(
        select(CondicaoAplicada).where(
            CondicaoAplicada.condicao_id == dados.condicao_id,
            CondicaoAplicada.criatura_id == criatura_id,
        )
    )

    if aplicacao_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta condição já está aplicada à criatura.",
        )

    aplicacao = CondicaoAplicada(
        condicao_id=dados.condicao_id,
        criatura_id=criatura_id,
        duracao=dados.duracao.strip() if dados.duracao else None,
    )

    db.add(aplicacao)
    db.commit()
    db.refresh(aplicacao)

    return aplicacao


@router.get(
    "/{campanha_id}/criaturas/{criatura_id}/condicoes",
    response_model=list[CondicaoAplicadaResponse],
)
def listar_condicoes_criatura(
    campanha_id: int,
    criatura_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_atual),
):
    validar_acesso_criatura(
        db,
        campanha_id,
        criatura_id,
        usuario,
    )

    aplicacoes = db.scalars(
        select(CondicaoAplicada)
        .where(CondicaoAplicada.criatura_id == criatura_id)
        .order_by(CondicaoAplicada.data_aplicacao)
    ).all()

    return aplicacoes


@router.delete(
    "/{campanha_id}/criaturas/{criatura_id}/condicoes/{aplicacao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remover_condicao_criatura(
    campanha_id: int,
    criatura_id: int,
    aplicacao_id: int,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_atual),
):
    validar_acesso_criatura(
        db,
        campanha_id,
        criatura_id,
        usuario,
    )

    aplicacao = db.scalar(
        select(CondicaoAplicada).where(
            CondicaoAplicada.id == aplicacao_id,
            CondicaoAplicada.criatura_id == criatura_id,
        )
    )

    if aplicacao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condição aplicada não encontrada.",
        )

    db.delete(aplicacao)
    db.commit()

    return None
