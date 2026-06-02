"""Schemas Pydantic v2."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


# --- Loja ---
class LojaBase(BaseModel):
    nome: str
    endereco: str
    ativa: bool = True


class LojaCreate(LojaBase):
    pass


class LojaUpdate(BaseModel):
    nome: Optional[str] = None
    endereco: Optional[str] = None
    ativa: Optional[bool] = None


class LojaResponse(LojaBase):
    id: int

    model_config = {"from_attributes": True}


# --- PDV ---
class PDVBase(BaseModel):
    loja_id: int
    nome: str
    codigo: str
    ativo: bool = True


class PDVCreate(PDVBase):
    pass


class PDVUpdate(BaseModel):
    nome: Optional[str] = None
    codigo: Optional[str] = None
    ativo: Optional[bool] = None


class PDVResponse(PDVBase):
    id: int
    ultimo_sync: Optional[datetime] = None
    loja_nome: Optional[str] = None

    model_config = {"from_attributes": True}


# --- Produto ---
class ProdutoBase(BaseModel):
    codigo_barras: str
    nome: str
    preco: float = Field(ge=0)
    estoque: int = Field(ge=0)
    estoque_minimo: int = Field(ge=0, default=5)
    ativo: bool = True


class ProdutoCreate(ProdutoBase):
    pass


class ProdutoUpdate(BaseModel):
    nome: Optional[str] = None
    preco: Optional[float] = Field(None, ge=0)
    estoque: Optional[int] = Field(None, ge=0)
    estoque_minimo: Optional[int] = Field(None, ge=0)
    ativo: Optional[bool] = None


class ProdutoResponse(ProdutoBase):
    id: int
    atualizado_em: Optional[datetime] = None

    model_config = {"from_attributes": True}


# --- Venda ---
class ItemVendaCreate(BaseModel):
    produto_id: int
    quantidade: int = Field(gt=0)


class VendaCreate(BaseModel):
    loja_id: int
    pdv_id: int
    forma_pagamento: str
    itens: List[ItemVendaCreate]


class ItemVendaResponse(BaseModel):
    id: int
    produto_id: int
    quantidade: int
    preco_unitario: float
    subtotal: float
    produto_nome: Optional[str] = None
    codigo_barras: Optional[str] = None

    model_config = {"from_attributes": True}


class VendaResponse(BaseModel):
    id: int
    loja_id: int
    pdv_id: int
    data_venda: datetime
    total: float
    forma_pagamento: str
    status_sync: str
    loja_nome: Optional[str] = None
    pdv_nome: Optional[str] = None
    itens: List[ItemVendaResponse] = []

    model_config = {"from_attributes": True}


# --- Estoque ---
class EstoqueUpdate(BaseModel):
    estoque: int = Field(ge=0)


class EstoqueResponse(BaseModel):
    produto_id: int
    codigo_barras: str
    nome: str
    estoque: int
    estoque_minimo: int
    ativo: bool

    model_config = {"from_attributes": True}


# --- Sincronização ---
class SincronizacaoResponse(BaseModel):
    id: int
    tipo: str
    entidade: str
    entidade_id: int
    descricao: str
    status: str
    criado_em: datetime
    aplicado_em: Optional[datetime] = None

    model_config = {"from_attributes": True}


# --- Relatórios ---
class ResumoRelatorio(BaseModel):
    total_vendido: float
    quantidade_vendas: int
    quantidade_produtos: int
    produtos_estoque_baixo: int


class VendasPorLoja(BaseModel):
    loja_id: int
    loja_nome: str
    total_vendido: float
    quantidade_vendas: int


class VendasPorPDV(BaseModel):
    pdv_id: int
    pdv_nome: str
    loja_nome: str
    total_vendido: float
    quantidade_vendas: int
