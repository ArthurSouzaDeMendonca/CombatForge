from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TipoRecuperacao = Literal[
    "DESCANSO_CURTO",
    "DESCANSO_LONGO",
    "NENHUMA",
]


class PersonagemEspacoMagiaCreate(BaseModel):
    circulo: int = Field(ge=1, le=9)
    quantidade_maxima: int = Field(ge=0)
    quantidade_atual: int | None = Field(default=None, ge=0)
    recuperacao: TipoRecuperacao = "DESCANSO_LONGO"


class PersonagemEspacoMagiaUpdate(BaseModel):
    quantidade_maxima: int | None = Field(default=None, ge=0)
    quantidade_atual: int | None = Field(default=None, ge=0)
    recuperacao: TipoRecuperacao | None = None


class PersonagemEspacoMagiaResponse(BaseModel):
    id: int
    personagem_id: int
    circulo: int
    quantidade_maxima: int
    quantidade_atual: int
    recuperacao: str

    model_config = ConfigDict(from_attributes=True)


class GastarEspacoMagia(BaseModel):
    quantidade: int = Field(default=1, ge=1)