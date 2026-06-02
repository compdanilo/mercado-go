"""Aplicação principal MercadoGO."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.database import Base, SessionLocal, engine
from app import crud
from app.routers import (
    estoque,
    lojas,
    pdvs,
    produtos,
    relatorios,
    sincronizacao,
    vendas,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Cria tabelas e dados de exemplo se banco vazio
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        crud.seed_se_necessario(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="MercadoGO API",
    description="ERP e PDV distribuído para supermercado",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(produtos.router)
app.include_router(lojas.router)
app.include_router(pdvs.router)
app.include_router(vendas.router)
app.include_router(estoque.router)
app.include_router(sincronizacao.router)
app.include_router(relatorios.router)


@app.get("/")
def raiz():
    return {
        "sistema": "MercadoGO",
        "descricao": "ERP e PDV distribuído para supermercado",
        "status": "online",
    }


@app.get("/painel")
def painel():
    """Atalho para o ERP no navegador."""
    return RedirectResponse(url="/erp.html")


def _frontend_dir():
    """Local: mercado-go/frontend | Docker: /app/frontend."""
    base = Path(__file__).resolve().parent.parent
    for path in (base.parent / "frontend", base / "frontend"):
        if path.is_dir():
            return path
    return None


FRONTEND = _frontend_dir()
if FRONTEND:
    app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="frontend")
