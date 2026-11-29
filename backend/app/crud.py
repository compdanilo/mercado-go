from datetime import datetime
from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models import ItemVenda, Loja, PDV, Produto, Sincronizacao, Venda
from app.schemas import (
    EstoqueUpdate,
    LojaCreate,
    LojaUpdate,
    PDVCreate,
    PDVUpdate,
    ProdutoCreate,
    ProdutoUpdate,
    VendaCreate,
)

FORMAS_PAGAMENTO = {"dinheiro", "cartao_credito", "cartao_debito", "pix"}


def criar_sync(
    db: Session,
    tipo: str,
    entidade: str,
    entidade_id: int,
    descricao: str,
):
    sync = Sincronizacao(
        tipo=tipo,
        entidade=entidade,
        entidade_id=entidade_id,
        descricao=descricao,
        status="pendente",
    )
    db.add(sync)
    return sync


def get_lojas(db: Session):
    return db.query(Loja).order_by(Loja.nome).all()


def get_loja(db: Session, loja_id: int):
    return db.query(Loja).filter(Loja.id == loja_id).first()


def create_loja(db: Session, dados: LojaCreate):
    loja = Loja(**dados.model_dump())
    db.add(loja)
    db.commit()
    db.refresh(loja)
    return loja


def update_loja(db: Session, loja_id: int, dados: LojaUpdate):
    loja = get_loja(db, loja_id)
    if not loja:
        raise HTTPException(404, "Loja não encontrada.")
    for k, v in dados.model_dump(exclude_unset=True).items():
        setattr(loja, k, v)
    db.commit()
    db.refresh(loja)
    return loja


def get_pdvs(db: Session):
    return db.query(PDV).options(joinedload(PDV.loja)).order_by(PDV.nome).all()


def get_pdvs_loja(db: Session, loja_id: int):
    return (
        db.query(PDV)
        .options(joinedload(PDV.loja))
        .filter(PDV.loja_id == loja_id)
        .order_by(PDV.codigo)
        .all()
    )


def get_pdv(db: Session, pdv_id: int):
    return db.query(PDV).options(joinedload(PDV.loja)).filter(PDV.id == pdv_id).first()


def _checar_codigo_pdv(db: Session, loja_id: int, codigo: str):
    existe = db.query(PDV).filter(PDV.loja_id == loja_id, PDV.codigo == codigo).first()
    if existe:
        raise HTTPException(400, f"Já existe PDV com código '{codigo}' nesta loja.")


def create_pdv(db: Session, dados: PDVCreate):
    if not get_loja(db, dados.loja_id):
        raise HTTPException(404, "Loja não encontrada.")
    _checar_codigo_pdv(db, dados.loja_id, dados.codigo)
    pdv = PDV(**dados.model_dump())
    db.add(pdv)
    db.commit()
    db.refresh(pdv)
    return get_pdv(db, pdv.id)


def update_pdv(db: Session, pdv_id: int, dados: PDVUpdate):
    pdv = get_pdv(db, pdv_id)
    if not pdv:
        raise HTTPException(404, "PDV não encontrado.")
    if dados.codigo and dados.codigo != pdv.codigo:
        _checar_codigo_pdv(db, pdv.loja_id, dados.codigo)
    for k, v in dados.model_dump(exclude_unset=True).items():
        setattr(pdv, k, v)
    db.commit()
    return get_pdv(db, pdv_id)


def get_produtos(db: Session, apenas_ativos: bool = False):
    q = db.query(Produto)
    if apenas_ativos:
        q = q.filter(Produto.ativo == True)
    return q.order_by(Produto.nome).all()


def get_produto_id(db: Session, produto_id: int):
    return db.query(Produto).filter(Produto.id == produto_id).first()


def get_produto_codigo(db: Session, codigo: str):
    return db.query(Produto).filter(Produto.codigo_barras == codigo).first()


def create_produto(db: Session, dados: ProdutoCreate):
    if get_produto_codigo(db, dados.codigo_barras):
        raise HTTPException(400, f"Código de barras '{dados.codigo_barras}' já cadastrado.")
    produto = Produto(**dados.model_dump())
    produto.atualizado_em = datetime.utcnow()
    db.add(produto)
    db.flush()
    criar_sync(
        db,
        "produto",
        "produto",
        produto.id,
        f"Novo produto: {produto.nome} ({produto.codigo_barras})",
    )
    db.commit()
    db.refresh(produto)
    return produto


def update_produto(db: Session, produto_id: int, dados: ProdutoUpdate):
    produto = get_produto_id(db, produto_id)
    if not produto:
        raise HTTPException(404, "Produto não encontrado.")
    payload = dados.model_dump(exclude_unset=True)
    if "preco" in payload and payload["preco"] < 0:
        raise HTTPException(400, "Preço não pode ser negativo.")
    if "estoque" in payload and payload["estoque"] < 0:
        raise HTTPException(400, "Estoque não pode ser negativo.")

    tipos_sync = []
    if "preco" in payload:
        tipos_sync.append("preco")
    if "estoque" in payload or "estoque_minimo" in payload:
        tipos_sync.append("estoque")
    if "nome" in payload or "ativo" in payload:
        tipos_sync.append("produto")

    for k, v in payload.items():
        setattr(produto, k, v)
    produto.atualizado_em = datetime.utcnow()

    for tipo in tipos_sync or ["produto"]:
        criar_sync(
            db,
            tipo,
            "produto",
            produto.id,
            f"Atualização {tipo} do produto {produto.nome}",
        )
    db.commit()
    db.refresh(produto)
    return produto


def delete_produto(db: Session, produto_id: int):
    produto = get_produto_id(db, produto_id)
    if not produto:
        raise HTTPException(404, "Produto não encontrado.")
    produto.ativo = False
    produto.atualizado_em = datetime.utcnow()
    criar_sync(
        db,
        "produto",
        "produto",
        produto.id,
        f"Produto desativado: {produto.nome}",
    )
    db.commit()
    return produto


def get_estoque(db: Session):
    return get_produtos(db)


def get_estoque_baixo(db: Session):
    return (
        db.query(Produto)
        .filter(Produto.ativo == True, Produto.estoque <= Produto.estoque_minimo)
        .order_by(Produto.estoque)
        .all()
    )


def update_estoque_produto(db: Session, produto_id: int, dados: EstoqueUpdate):
    produto = get_produto_id(db, produto_id)
    if not produto:
        raise HTTPException(404, "Produto não encontrado.")
    if dados.estoque < 0:
        raise HTTPException(400, "Estoque não pode ser negativo.")
    produto.estoque = dados.estoque
    produto.atualizado_em = datetime.utcnow()
    criar_sync(
        db,
        "estoque",
        "produto",
        produto.id,
        f"Estoque ajustado: {produto.nome} = {produto.estoque}",
    )
    db.commit()
    db.refresh(produto)
    return produto


def get_venda(db: Session, venda_id: int):
    return (
        db.query(Venda)
        .options(
            joinedload(Venda.itens).joinedload(ItemVenda.produto),
            joinedload(Venda.loja),
            joinedload(Venda.pdv),
        )
        .filter(Venda.id == venda_id)
        .first()
    )


def get_vendas(db: Session):
    return (
        db.query(Venda)
        .options(
            joinedload(Venda.itens).joinedload(ItemVenda.produto),
            joinedload(Venda.loja),
            joinedload(Venda.pdv),
        )
        .order_by(Venda.data_venda.desc())
        .all()
    )


def get_vendas_loja(db: Session, loja_id: int):
    return (
        db.query(Venda)
        .options(
            joinedload(Venda.itens).joinedload(ItemVenda.produto),
            joinedload(Venda.loja),
            joinedload(Venda.pdv),
        )
        .filter(Venda.loja_id == loja_id)
        .order_by(Venda.data_venda.desc())
        .all()
    )


def get_vendas_pdv(db: Session, pdv_id: int):
    return (
        db.query(Venda)
        .options(
            joinedload(Venda.itens).joinedload(ItemVenda.produto),
            joinedload(Venda.loja),
            joinedload(Venda.pdv),
        )
        .filter(Venda.pdv_id == pdv_id)
        .order_by(Venda.data_venda.desc())
        .all()
    )


def create_venda(db: Session, dados: VendaCreate):
    if dados.forma_pagamento not in FORMAS_PAGAMENTO:
        raise HTTPException(400, f"Forma de pagamento inválida. Use: {FORMAS_PAGAMENTO}")
    loja = get_loja(db, dados.loja_id)
    pdv = get_pdv(db, dados.pdv_id)
    if not loja:
        raise HTTPException(404, "Loja não encontrada.")
    if not pdv:
        raise HTTPException(404, "PDV não encontrado.")
    if pdv.loja_id != dados.loja_id:
        raise HTTPException(400, "PDV não pertence à loja informada.")
    if not loja.ativa:
        raise HTTPException(400, "Loja inativa.")
    if not pdv.ativo:
        raise HTTPException(400, "PDV inativo.")
    if not dados.itens:
        raise HTTPException(400, "A venda deve ter pelo menos um item.")

    # soma itens repetidos do mesmo produto
    quantidades = {}
    for item in dados.itens:
        quantidades[item.produto_id] = quantidades.get(item.produto_id, 0) + item.quantidade

    total = 0.0
    linhas = []
    for produto_id, qtd in quantidades.items():
        produto = get_produto_id(db, produto_id)
        if not produto or not produto.ativo:
            raise HTTPException(404, f"Produto id {produto_id} inexistente ou inativo.")
        if qtd > produto.estoque:
            raise HTTPException(
                400,
                f"Estoque insuficiente para '{produto.nome}'. "
                f"Disponível: {produto.estoque}, solicitado: {qtd}.",
            )
        subtotal = round(produto.preco * qtd, 2)
        total += subtotal
        linhas.append((produto, qtd, subtotal))
    total = round(total, 2)

    venda = Venda(
        loja_id=dados.loja_id,
        pdv_id=dados.pdv_id,
        total=total,
        forma_pagamento=dados.forma_pagamento,
        status_sync="sincronizada",
    )
    db.add(venda)
    db.flush()

    for produto, qtd, subtotal in linhas:
        # desconta direto no banco só se ainda tiver estoque
        baixou = (
            db.query(Produto)
            .filter(Produto.id == produto.id, Produto.estoque >= qtd)
            .update(
                {Produto.estoque: Produto.estoque - qtd, Produto.atualizado_em: datetime.utcnow()},
                synchronize_session=False,
            )
        )
        if not baixou:
            db.rollback()
            raise HTTPException(400, f"Estoque insuficiente para '{produto.nome}'.")
        db.add(
            ItemVenda(
                venda_id=venda.id,
                produto_id=produto.id,
                quantidade=qtd,
                preco_unitario=produto.preco,
                subtotal=subtotal,
            )
        )

    criar_sync(
        db,
        "venda",
        "venda",
        venda.id,
        f"Venda #{venda.id} registrada no PDV {pdv.codigo} - Total R$ {total:.2f}",
    )
    pdv.ultimo_sync = datetime.utcnow()
    db.commit()
    return get_venda(db, venda.id)


def get_sync_pendentes(db: Session):
    return (
        db.query(Sincronizacao)
        .filter(Sincronizacao.status == "pendente")
        .order_by(Sincronizacao.criado_em)
        .all()
    )


def get_sync_pdv(db: Session, pdv_id: int):
    # por enquanto todo PDV recebe todas as pendências
    return get_sync_pendentes(db)


def aplicar_sync(db: Session, sync_id: int, pdv_id: Optional[int] = None):
    sync = db.query(Sincronizacao).filter(Sincronizacao.id == sync_id).first()
    if not sync:
        raise HTTPException(404, "Registro de sincronização não encontrado.")
    if sync.status != "pendente":
        raise HTTPException(400, "Sincronização já foi aplicada ou está com erro.")
    sync.status = "aplicado"
    sync.aplicado_em = datetime.utcnow()
    if pdv_id:
        pdv = get_pdv(db, pdv_id)
        if pdv:
            pdv.ultimo_sync = datetime.utcnow()
    db.commit()
    db.refresh(sync)
    return sync


def aplicar_todas_sync(db: Session, pdv_id: Optional[int] = None):
    ids = [s.id for s in get_sync_pendentes(db)]
    return [aplicar_sync(db, sid, pdv_id) for sid in ids]


def relatorio_resumo(db: Session):
    total_vendido = db.query(func.coalesce(func.sum(Venda.total), 0)).scalar() or 0
    qtd_vendas = db.query(func.count(Venda.id)).scalar() or 0
    qtd_produtos = db.query(func.count(Produto.id)).filter(Produto.ativo == True).scalar() or 0
    qtd_baixo = len(get_estoque_baixo(db))
    return {
        "total_vendido": float(total_vendido),
        "quantidade_vendas": int(qtd_vendas),
        "quantidade_produtos": int(qtd_produtos),
        "produtos_estoque_baixo": qtd_baixo,
    }


def relatorio_vendas_por_loja(db: Session):
    rows = (
        db.query(
            Loja.id,
            Loja.nome,
            func.coalesce(func.sum(Venda.total), 0),
            func.count(Venda.id),
        )
        .outerjoin(Venda, Venda.loja_id == Loja.id)
        .group_by(Loja.id, Loja.nome)
        .all()
    )
    return [
        {
            "loja_id": r[0],
            "loja_nome": r[1],
            "total_vendido": float(r[2]),
            "quantidade_vendas": int(r[3]),
        }
        for r in rows
    ]


def relatorio_vendas_por_pdv(db: Session):
    rows = (
        db.query(
            PDV.id,
            PDV.nome,
            Loja.nome,
            func.coalesce(func.sum(Venda.total), 0),
            func.count(Venda.id),
        )
        .join(Loja, Loja.id == PDV.loja_id)
        .outerjoin(Venda, Venda.pdv_id == PDV.id)
        .group_by(PDV.id, PDV.nome, Loja.nome)
        .all()
    )
    return [
        {
            "pdv_id": r[0],
            "pdv_nome": r[1],
            "loja_nome": r[2],
            "total_vendido": float(r[3]),
            "quantidade_vendas": int(r[4]),
        }
        for r in rows
    ]


def seed_se_necessario(db: Session):
    if db.query(Loja).count() > 0:
        return
    loja = Loja(nome="Loja Centro - Goiânia", endereco="Av. Goiás, 100 - Centro", ativa=True)
    db.add(loja)
    db.flush()
    pdv = PDV(loja_id=loja.id, nome="PDV 01", codigo="PDV01", ativo=True)
    db.add(pdv)
    produtos = [
        ("789100000001", "Arroz 5kg", 28.90, 50, 10),
        ("789100000002", "Feijão 1kg", 8.99, 80, 15),
        ("789100000003", "Café 500g", 16.50, 40, 10),
        ("789100000004", "Leite 1L", 5.49, 100, 20),
        ("789100000005", "Açúcar 2kg", 7.90, 60, 12),
    ]
    for cod, nome, preco, est, est_min in produtos:
        db.add(
            Produto(
                codigo_barras=cod,
                nome=nome,
                preco=preco,
                estoque=est,
                estoque_minimo=est_min,
                ativo=True,
            )
        )
    db.commit()
