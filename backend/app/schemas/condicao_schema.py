from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class CondicaoCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=80)
    descricao: str = Field(min_length=1)


class CondicaoResponse(BaseModel):
    id: int
    usuario_id: int | None
    nome: str
    descricao: str

    model_config = ConfigDict(from_attributes=True)


class CondicaoAplicadaCreate(BaseModel):
    condicao_id: int = Field(gt=0)
    duracao: str | None = Field(default=None, max_length=100)


class CondicaoAplicadaResponse(BaseModel):
    id: int
    condicao_id: int
    personagem_id: int | None
    criatura_id: int | None
    duracao: str | None
    data_aplicacao: datetime

    model_config = ConfigDict(from_attributes=True)

class CondicaoUpdate(BaseModel):
    nome: str = Field(min_length=1, max_length=80)
    descricao: str = Field(min_length=1)