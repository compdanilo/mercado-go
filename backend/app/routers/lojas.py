from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import LojaCreate, LojaResponse, LojaUpdate

router = APIRouter(prefix="/lojas", tags=["Lojas"])


@router.get("", response_model=list[LojaResponse])
def listar(db: Session = Depends(get_db)):
    return crud.get_lojas(db)


@router.post("", response_model=LojaResponse, status_code=201)
def criar(dados: LojaCreate, db: Session = Depends(get_db)):
    return crud.create_loja(db, dados)


@router.put("/{loja_id}", response_model=LojaResponse)
def atualizar(loja_id: int, dados: LojaUpdate, db: Session = Depends(get_db)):
    return crud.update_loja(db, loja_id, dados)
