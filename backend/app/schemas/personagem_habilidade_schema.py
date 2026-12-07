
from pydantic import BaseModel, ConfigDict, Field


class PersonagemHabilidadeCreate(BaseModel):
    habilidade_id: int = Field(gt=0)
    usos_maximos: int | None = Field(default=None, ge=0)
    usos_atuais: int | None = Field(default=None, ge=0)


class PersonagemHabilidadeUpdate(BaseModel):
    usos_maximos: int | None = Field(default=None, ge=0)
    usos_atuais: int | None = Field(default=None, ge=0)


class PersonagemHabilidadeResponse(BaseModel):
    id: int
    personagem_id: int
    habilidade_id: int
    usos_maximos: int | None
    usos_atuais: int | None

    model_config = ConfigDict(from_attributes=True)
