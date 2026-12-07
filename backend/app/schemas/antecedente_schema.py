
from pydantic import BaseModel, ConfigDict, Field


class AntecedenteCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    descricao: str | None = None
    dados: dict = Field(default_factory=dict)


class AntecedenteUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    descricao: str | None = None
    dados: dict | None = None


class AntecedenteResponse(BaseModel):
    id: int
    nome: str
    descricao: str | None
    dados: dict
    oficial: bool

    model_config = ConfigDict(from_attributes=True)
