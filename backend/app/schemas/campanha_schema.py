from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CampanhaCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=150)
    descricao: str | None = None


class CampanhaResponse(BaseModel):
    id: int
    nome: str
    nome_mestre: str
    descricao: str | None
    data_criacao: datetime
    codigo_convite: str
    papel_usuario: str | None = None

    model_config = ConfigDict(from_attributes=True)

class CampanhaUpdate(BaseModel):
    nome: str = Field(min_length=1, max_length=150)
    descricao: str | None = None

class CampanhaEntrar(BaseModel):
    codigo_convite: str = Field(min_length=12, max_length=12)
    personagem_id: int = Field(gt=0)

class CampanhaParticipanteResponse(BaseModel):
    usuario_id: int
    nome_usuario: str
    papel: str
    personagem_id: int | None
    nome_personagem: str | None


class CampanhaBuscaResponse(BaseModel):
    id: int
    nome: str
    nome_mestre: str
    descricao: str | None


class SolicitacaoCampanhaCreate(BaseModel):
    codigo_convite: str = Field(min_length=12, max_length=12)
    personagem_id: int = Field(gt=0)


class SolicitacaoCampanhaResponse(BaseModel):
    id: int
    campanha_id: int
    status: str
    data_criacao: datetime

    model_config = ConfigDict(from_attributes=True)


class SolicitacaoCampanhaPendenteResponse(BaseModel):
    id: int
    usuario_id: int
    nome_usuario: str
    personagem_id: int
    nome_personagem: str
    data_criacao: datetime


class SolicitacaoCampanhaDecisao(BaseModel):
    aprovada: bool
