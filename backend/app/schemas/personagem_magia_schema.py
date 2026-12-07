from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


OrigemMagia = Literal[
    "CLASSE",
    "ESPECIE",
    "ANTECEDENTE",
    "TALENTO",
    "OUTRA",
]


class PersonagemMagiaCreate(BaseModel):
    magia_id: int = Field(gt=0)
    preparada: bool = False
    origem: OrigemMagia = "CLASSE"
    detalhe_origem: str | None = None


class PersonagemMagiaUpdate(BaseModel):
    preparada: bool | None = None
    origem: OrigemMagia | None = None
    detalhe_origem: str | None = None


class PersonagemMagiaResponse(BaseModel):
    id: int
    personagem_id: int
    magia_id: int
    preparada: bool
    origem: str
    detalhe_origem: str | None

    model_config = ConfigDict(from_attributes=True)