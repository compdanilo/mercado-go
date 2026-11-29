# MercadoGO

Projeto da faculdade: um sistema de supermercado com ERP central, vários PDVs e uma API REST no meio. Dá pra cadastrar produtos, controlar estoque, registrar vendas e ver relatórios. A sincronização entre ERP e PDV é simulada com uma tabela de pendências.

## Stack

Python (FastAPI, SQLAlchemy), SQLite no local e PostgreSQL no Docker, front em HTML/CSS/JS puro.

## Rodando

Local:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Docker (sobe a API e o Postgres):

```bash
docker compose up --build
```

Na primeira execução o banco é criado com uma loja, um PDV e 5 produtos de exemplo (códigos de barras 789100000001 a 789100000005).

## Endereços

- ERP: http://localhost:8000/erp.html
- PDV: http://localhost:8000/pdv.html
- Relatórios: http://localhost:8000/relatorios.html
- Swagger: http://localhost:8000/docs

Acesse pelo `localhost:8000`. Abrir os html direto pela pasta não funciona.

## Como usar

1. No ERP, cadastre loja, PDV e produtos (ou use os do seed).
2. No PDV, escolha loja e PDV, busque o produto pelo código de barras, monte o carrinho e finalize.
3. A venda baixa o estoque e aparece no ERP.
4. O botão "Sincronizar atualizações" do PDV aplica as pendências.
5. Em Relatórios ficam os totais, vendas por loja/PDV e estoque baixo.

## Como a sincronização funciona

Toda alteração de produto, preço ou estoque, e toda venda, cria uma linha `pendente` em `sincronizacoes`. O PDV aplica essas linhas por `/sincronizacao/aplicar-todas`. Hoje a fila é global: não existe controle de qual PDV já recebeu o quê.

## Configuração

`DATABASE_URL` define o banco. Padrão: `sqlite:///./mercadogo.db`.
