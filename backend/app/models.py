from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Loja(Base):
    __tablename__ = "lojas"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    endereco = Column(String(255), nullable=False)
    ativa = Column(Boolean, default=True)

    pdvs = relationship("PDV", back_populates="loja")
    vendas = relationship("Venda", back_populates="loja")


class PDV(Base):
    __tablename__ = "pdvs"
    __table_args__ = (UniqueConstraint("loja_id", "codigo", name="uq_pdv_loja_codigo"),)

    id = Column(Integer, primary_key=True, index=True)
    loja_id = Column(Integer, ForeignKey("lojas.id"), nullable=False)
    nome = Column(String(80), nullable=False)
    codigo = Column(String(40), nullable=False)
    ativo = Column(Boolean, default=True)
    ultimo_sync = Column(DateTime, nullable=True)

    loja = relationship("Loja", back_populates="pdvs")
    vendas = relationship("Venda", back_populates="pdv")


class Produto(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    codigo_barras = Column(String(50), unique=True, index=True, nullable=False)
    nome = Column(String(150), nullable=False)
    preco = Column(Float, nullable=False)
    estoque = Column(Integer, default=0)
    estoque_minimo = Column(Integer, default=5)
    ativo = Column(Boolean, default=True)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    itens_venda = relationship("ItemVenda", back_populates="produto")


class Venda(Base):
    __tablename__ = "vendas"

    id = Column(Integer, primary_key=True, index=True)
    loja_id = Column(Integer, ForeignKey("lojas.id"), nullable=False)
    pdv_id = Column(Integer, ForeignKey("pdvs.id"), nullable=False)
    data_venda = Column(DateTime, default=datetime.utcnow)
    total = Column(Float, nullable=False)
    forma_pagamento = Column(String(30), nullable=False)
    status_sync = Column(String(20), default="sincronizada")

    loja = relationship("Loja", back_populates="vendas")
    pdv = relationship("PDV", back_populates="vendas")
    itens = relationship("ItemVenda", back_populates="venda", cascade="all, delete-orphan")


class ItemVenda(Base):
    __tablename__ = "itens_venda"

    id = Column(Integer, primary_key=True, index=True)
    venda_id = Column(Integer, ForeignKey("vendas.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    quantidade = Column(Integer, nullable=False)
    preco_unitario = Column(Float, nullable=False)
    subtotal = Column(Float, nullable=False)

    venda = relationship("Venda", back_populates="itens")
    produto = relationship("Produto", back_populates="itens_venda")


class Sincronizacao(Base):
    __tablename__ = "sincronizacoes"

    id = Column(Integer, primary_key=True, index=True)
    tipo = Column(String(20), nullable=False)
    entidade = Column(String(40), nullable=False)
    entidade_id = Column(Integer, nullable=False)
    descricao = Column(Text, nullable=False)
    status = Column(String(20), default="pendente")
    criado_em = Column(DateTime, default=datetime.utcnow)
    aplicado_em = Column(DateTime, nullable=True)
