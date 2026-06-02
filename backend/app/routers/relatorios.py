from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import (
    ProdutoResponse,
    ResumoRelatorio,
    VendaResponse,
    VendasPorLoja,
    VendasPorPDV,
)
from app.routers.vendas import _venda_resp

router = APIRouter(prefix="/relatorios", tags=["Relatórios"])


@router.get("/resumo", response_model=ResumoRelatorio)
def resumo(db: Session = Depends(get_db)):
    return crud.relatorio_resumo(db)


@router.get("/vendas-por-loja", response_model=list[VendasPorLoja])
def vendas_por_loja(db: Session = Depends(get_db)):
    return crud.relatorio_vendas_por_loja(db)


@router.get("/vendas-por-pdv", response_model=list[VendasPorPDV])
def vendas_por_pdv(db: Session = Depends(get_db)):
    return crud.relatorio_vendas_por_pdv(db)


@router.get("/estoque-baixo", response_model=list[ProdutoResponse])
def estoque_baixo(db: Session = Depends(get_db)):
    return crud.get_estoque_baixo(db)


@router.get("/vendas-recentes", response_model=list[VendaResponse])
def vendas_recentes(db: Session = Depends(get_db)):
    vendas = crud.get_vendas(db)[:20]
    return [_venda_resp(v) for v in vendas]
