
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TipoOrigem = Literal[
    "CLASSE",
    "ESPECIE",
    "ANTECEDENTE",
    "TALENTO",
    "OUTRA",
]


class HabilidadeCatalogoCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    descricao: str | None = None
    duracao: str | None = Field(default=None, max_length=100)
    tipo_origem: TipoOrigem
    classe_id: int | None = Field(default=None, gt=0)


class HabilidadeCatalogoUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    descricao: str | None = None
    duracao: str | None = Field(default=None, max_length=100)
    tipo_origem: TipoOrigem | None = None
    classe_id: int | None = Field(default=None, gt=0)


class HabilidadeCatalogoResponse(BaseModel):
    id: int
    nome: str
    descricao: str | None
    duracao: str | None
    tipo_origem: TipoOrigem
    classe_id: int | None
    oficial: bool

    model_config = ConfigDict(from_attributes=True)
