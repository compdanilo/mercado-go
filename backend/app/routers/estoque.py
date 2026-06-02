from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import EstoqueResponse, EstoqueUpdate, ProdutoResponse

router = APIRouter(prefix="/estoque", tags=["Estoque"])


@router.get("", response_model=list[EstoqueResponse])
def listar(db: Session = Depends(get_db)):
    produtos = crud.get_estoque(db)
    return [
        EstoqueResponse(
            produto_id=p.id,
            codigo_barras=p.codigo_barras,
            nome=p.nome,
            estoque=p.estoque,
            estoque_minimo=p.estoque_minimo,
            ativo=p.ativo,
        )
        for p in produtos
    ]


@router.get("/baixo", response_model=list[ProdutoResponse])
def estoque_baixo(db: Session = Depends(get_db)):
    return crud.get_estoque_baixo(db)


@router.put("/produto/{produto_id}", response_model=ProdutoResponse)
def atualizar(produto_id: int, dados: EstoqueUpdate, db: Session = Depends(get_db)):
    return crud.update_estoque_produto(db, produto_id, dados)
