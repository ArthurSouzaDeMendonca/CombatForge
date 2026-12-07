from pydantic import BaseModel, ConfigDict, Field


class MagiaCatalogoCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    nivel: int = Field(ge=0, le=9)

    escola: str | None = Field(default=None, max_length=50)
    tempo_conjuracao: str | None = Field(default=None, max_length=100)
    alcance: str | None = Field(default=None, max_length=100)
    componentes: str | None = Field(default=None, max_length=50)
    materiais: str | None = None
    duracao: str | None = Field(default=None, max_length=100)

    concentracao: bool = False
    ritual: bool = False

    descricao: str | None = None
    formula_dano: str | None = Field(default=None, max_length=100)
    formula_cura: str | None = Field(default=None, max_length=100)
    tipo_dano: str | None = Field(default=None, max_length=30)

    efeitos_por_circulo: dict = Field(default_factory=dict)

    classe_ids: list[int] = Field(default_factory=list)


class MagiaCatalogoUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    nivel: int | None = Field(default=None, ge=0, le=9)

    escola: str | None = Field(default=None, max_length=50)
    tempo_conjuracao: str | None = Field(default=None, max_length=100)
    alcance: str | None = Field(default=None, max_length=100)
    componentes: str | None = Field(default=None, max_length=50)
    materiais: str | None = None
    duracao: str | None = Field(default=None, max_length=100)

    concentracao: bool | None = None
    ritual: bool | None = None

    descricao: str | None = None
    formula_dano: str | None = Field(default=None, max_length=100)
    formula_cura: str | None = Field(default=None, max_length=100)
    tipo_dano: str | None = Field(default=None, max_length=30)

    efeitos_por_circulo: dict | None = None

    classe_ids: list[int] | None = None


class MagiaCatalogoResponse(BaseModel):
    id: int
    nome: str
    nivel: int

    escola: str | None
    tempo_conjuracao: str | None
    alcance: str | None
    componentes: str | None
    materiais: str | None
    duracao: str | None

    concentracao: bool
    ritual: bool

    descricao: str | None
    formula_dano: str | None
    formula_cura: str | None
    tipo_dano: str | None

    efeitos_por_circulo: dict
    classe_ids: list[int]

    oficial: bool
    usuario_id: int | None

    model_config = ConfigDict(from_attributes=True)