from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import ProdutoCreate, ProdutoResponse, ProdutoUpdate

router = APIRouter(prefix="/produtos", tags=["Produtos"])


@router.get("", response_model=list[ProdutoResponse])
def listar(db: Session = Depends(get_db)):
    return crud.get_produtos(db)


@router.get("/{codigo_barras}", response_model=ProdutoResponse)
def buscar_codigo(codigo_barras: str, db: Session = Depends(get_db)):
    p = crud.get_produto_codigo(db, codigo_barras)
    if not p:
        from fastapi import HTTPException
        raise HTTPException(404, f"Produto '{codigo_barras}' não encontrado.")
    return p


@router.post("", response_model=ProdutoResponse, status_code=201)
def criar(dados: ProdutoCreate, db: Session = Depends(get_db)):
    return crud.create_produto(db, dados)


@router.put("/{produto_id}", response_model=ProdutoResponse)
def atualizar(produto_id: int, dados: ProdutoUpdate, db: Session = Depends(get_db)):
    return crud.update_produto(db, produto_id, dados)


@router.delete("/{produto_id}", response_model=ProdutoResponse)
def desativar(produto_id: int, db: Session = Depends(get_db)):
    return crud.delete_produto(db, produto_id)
