
from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.database import get_db

from app.routers import (
    usuario_router,
    autenticacao_router,
    personagem_router,
    criatura_router,
    magia_catalogo_router,
    personagem_magia_router,
    personagem_espaco_magia_router,
    equipamento_router,
    habilidade_router,
    habilidade_catalogo_router,
    personagem_habilidade_router,
    campanha_router,
    condicao_router,
    condicao_aplicada_router,
    campanha_criatura_router,
    especie_router,
    antecedente_router,
)

from fastapi.middleware.cors import CORSMiddleware                        

app = FastAPI(
    title="CombatForge API",
    description="API do sistema CombatForge.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(usuario_router.router)
app.include_router(autenticacao_router.router)
app.include_router(personagem_router.router)
app.include_router(criatura_router.router)
app.include_router(magia_catalogo_router.router)
app.include_router(personagem_magia_router.router)
app.include_router(personagem_espaco_magia_router.router,)
app.include_router(equipamento_router.router)
app.include_router(habilidade_router.router)
app.include_router(campanha_router.router)
app.include_router(condicao_router.router)
app.include_router(condicao_aplicada_router.router)
app.include_router(campanha_criatura_router.router)
app.include_router(habilidade_catalogo_router.router)
app.include_router(personagem_habilidade_router.router)
app.include_router(especie_router.router)
app.include_router(antecedente_router.router)


@app.get("/")
def root(db: Session = Depends(get_db)):
    return {"message": "CombatForge API funcionando"}
