from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import SincronizacaoResponse

router = APIRouter(prefix="/sincronizacao", tags=["Sincronização"])


@router.get("/pendentes", response_model=list[SincronizacaoResponse])
def pendentes(db: Session = Depends(get_db)):
    return crud.get_sync_pendentes(db)


@router.get("/pdv/{pdv_id}", response_model=list[SincronizacaoResponse])
def pendentes_pdv(pdv_id: int, db: Session = Depends(get_db)):
    return crud.get_sync_pdv(db, pdv_id)


@router.post("/aplicar/{sync_id}", response_model=SincronizacaoResponse)
def aplicar(
    sync_id: int,
    pdv_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    return crud.aplicar_sync(db, sync_id, pdv_id)


@router.post("/aplicar-todas", response_model=list[SincronizacaoResponse])
def aplicar_todas(
    pdv_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    return crud.aplicar_todas_sync(db, pdv_id)
