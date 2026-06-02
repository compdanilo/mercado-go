from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import PDVCreate, PDVResponse, PDVUpdate

router = APIRouter(prefix="/pdvs", tags=["PDVs"])


def _pdv_resp(pdv) -> PDVResponse:
    return PDVResponse(
        id=pdv.id,
        loja_id=pdv.loja_id,
        nome=pdv.nome,
        codigo=pdv.codigo,
        ativo=pdv.ativo,
        ultimo_sync=pdv.ultimo_sync,
        loja_nome=pdv.loja.nome if pdv.loja else None,
    )


@router.get("", response_model=list[PDVResponse])
def listar(db: Session = Depends(get_db)):
    return [_pdv_resp(p) for p in crud.get_pdvs(db)]


@router.get("/loja/{loja_id}", response_model=list[PDVResponse])
def listar_loja(loja_id: int, db: Session = Depends(get_db)):
    return [_pdv_resp(p) for p in crud.get_pdvs_loja(db, loja_id)]


@router.post("", response_model=PDVResponse, status_code=201)
def criar(dados: PDVCreate, db: Session = Depends(get_db)):
    return _pdv_resp(crud.create_pdv(db, dados))


@router.put("/{pdv_id}", response_model=PDVResponse)
def atualizar(pdv_id: int, dados: PDVUpdate, db: Session = Depends(get_db)):
    return _pdv_resp(crud.update_pdv(db, pdv_id, dados))
