# MercadoGO

Sistema didático de supermercado **distribuído**, com **ERP central**, **múltiplos PDVs** e comunicação por **API REST**. Simula cadastro de produtos, controle de estoque, registro de vendas, sincronização entre pontos de venda e relatórios gerenciais.

## Funcionalidades

- Cadastro de produtos (código de barras único, preço e estoque)
- Cadastro de lojas e PDVs
- PDV com carrinho, pagamento e comprovante
- Vendas enviadas ao ERP com baixa automática de estoque
- Fila simulada de **sincronização** (produto, preço, estoque, venda)
- Relatórios: total vendido, vendas por loja/PDV, estoque baixo
- Layout visual inspirado em sistemas de caixa dos **anos 2000**
- Header com cores inspiradas na **bandeira de Goiás**

## Tecnologias

- Python, FastAPI, SQLAlchemy, Uvicorn
- SQLite (local) / PostgreSQL (Docker)
- HTML, CSS, JavaScript puro
- Docker e Docker Compose

## Estrutura do projeto

```text
mercado-go/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   └── routers/
│   │       ├── produtos.py
│   │       ├── vendas.py
│   │       ├── estoque.py
│   │       ├── lojas.py
│   │       ├── pdvs.py
│   │       ├── sincronizacao.py
│   │       └── relatorios.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── erp.html
│   ├── pdv.html
│   ├── relatorios.html
│   ├── style.css
│   ├── erp.js
│   ├── pdv.js
│   └── relatorios.js
├── docker-compose.yml
├── README.md
└── .gitignore
```

## Como rodar localmente

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

O banco SQLite `mercadogo.db` é criado na pasta `backend/`. Dados de exemplo são inseridos automaticamente na primeira execução.

## Como rodar com Docker

Na raiz do projeto:

```bash
docker compose up --build
```

Isso sobe **PostgreSQL** e a **API** na porta 8000.

## Como acessar

| Recurso | URL |
|---------|-----|
| API | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |
| ERP | http://localhost:8000/erp.html |
| PDV | http://localhost:8000/pdv.html |
| Relatórios | http://localhost:8000/relatorios.html |

**Importante:** use `localhost:8000`, não digite `frontend` na barra de endereço (isso gera erro de DNS).

## Fluxo de uso

1. Cadastre uma **loja** (ou use “Loja Centro - Goiânia” do seed).
2. Cadastre um **PDV** (ou use “PDV 01”).
3. Cadastre **produtos** no ERP (ou use os 5 produtos de exemplo).
4. Abra o **PDV**, selecione loja e PDV.
5. Busque produtos pelo **código de barras** (ex.: `789100000001`).
6. Adicione itens ao carrinho e **finalize a venda**.
7. Veja o **estoque atualizado** no ERP e a venda na lista.
8. No PDV, use **Sincronizar atualizações** para aplicar pendências.
9. Consulte **Relatórios** para totais e estoque baixo.

## Arquitetura

```text
┌─────────────┐
│ ERP Central │  erp.html — cadastro, estoque, vendas
└──────┬──────┘
       │ HTTP/JSON
       ▼
┌─────────────┐
│  API REST   │  FastAPI :8000
└──────┬──────┘
       │ SQLAlchemy
       ▼
┌─────────────┐
│Banco Central│  SQLite ou PostgreSQL
└──────┬──────┘
       │
       │  GET/POST sincronização
       ▼
┌─────────────┐
│  PDV Loja   │  pdv.html — vendas e sync
└─────────────┘
```

A tabela **`sincronizacoes`** simula uma fila de comunicação entre ERP e PDVs: ao alterar produto/preço/estoque ou registrar venda, um registro **pendente** é criado; o PDV aplica via `/sincronizacao/aplicar-todas`.

## Dados iniciais (seed)

- Loja: **Loja Centro - Goiânia**
- PDV: **PDV 01** (código PDV01)
- Produtos: Arroz, Feijão, Café, Leite, Açúcar (códigos 789100000001–005)

## Variáveis de ambiente

| Variável | Padrão |
|----------|--------|
| `DATABASE_URL` | `sqlite:///./mercadogo.db` |

Exemplo Docker (já no compose):

`postgresql+psycopg2://mercadogo:mercadogo123@db:5432/mercadogo`

---

MercadoGO — MVP didático para ensino de sistemas distribuídos.
