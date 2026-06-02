from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import ItemVendaResponse, VendaCreate, VendaResponse

router = APIRouter(prefix="/vendas", tags=["Vendas"])


def _venda_resp(v) -> VendaResponse:
    itens = [
        ItemVendaResponse(
            id=i.id,
            produto_id=i.produto_id,
            quantidade=i.quantidade,
            preco_unitario=i.preco_unitario,
            subtotal=i.subtotal,
            produto_nome=i.produto.nome if i.produto else None,
            codigo_barras=i.produto.codigo_barras if i.produto else None,
        )
        for i in v.itens
    ]
    return VendaResponse(
        id=v.id,
        loja_id=v.loja_id,
        pdv_id=v.pdv_id,
        data_venda=v.data_venda,
        total=v.total,
        forma_pagamento=v.forma_pagamento,
        status_sync=v.status_sync,
        loja_nome=v.loja.nome if v.loja else None,
        pdv_nome=v.pdv.nome if v.pdv else None,
        itens=itens,
    )


@router.get("", response_model=list[VendaResponse])
def listar(db: Session = Depends(get_db)):
    return [_venda_resp(v) for v in crud.get_vendas(db)]


@router.get("/loja/{loja_id}", response_model=list[VendaResponse])
def listar_loja(loja_id: int, db: Session = Depends(get_db)):
    return [_venda_resp(v) for v in crud.get_vendas_loja(db, loja_id)]


@router.get("/pdv/{pdv_id}", response_model=list[VendaResponse])
def listar_pdv(pdv_id: int, db: Session = Depends(get_db)):
    return [_venda_resp(v) for v in crud.get_vendas_pdv(db, pdv_id)]


@router.get("/{venda_id}", response_model=VendaResponse)
def obter(venda_id: int, db: Session = Depends(get_db)):
    v = crud.get_venda(db, venda_id)
    if not v:
        raise HTTPException(404, "Venda não encontrada.")
    return _venda_resp(v)


@router.post("", response_model=VendaResponse, status_code=201)
def registrar(dados: VendaCreate, db: Session = Depends(get_db)):
    return _venda_resp(crud.create_venda(db, dados))
