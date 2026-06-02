# Documentação do MercadoGO

## Visão geral

MercadoGO é um sistema didático de supermercado distribuído, com:
- API REST com FastAPI
- Banco de dados via SQLAlchemy
- Frontend estático em HTML/CSS/JS
- Funcionalidades de ERP, PDV, controle de estoque, vendas, sincronização e relatórios

O backend está em `backend/app` e o frontend em `frontend/`.

---

## Backend

### Arquivos principais

- `backend/app/main.py` - ponto de entrada FastAPI.
- `backend/app/database.py` - configura a conexão com banco e o gerenciador de sessão.
- `backend/app/models.py` - define as tabelas ORM.
- `backend/app/schemas.py` - define os schemas Pydantic usados como contratos de API.
- `backend/app/crud.py` - contém a lógica de negócio e acesso ao banco.
- `backend/app/routers/*.py` - define rotas e controllers de cada recurso.

### Inicialização

No startup do FastAPI, o `lifespan` de `main.py` cria todas as tabelas e chama `crud.seed_se_necessario(db)` para inserir:
- 1 loja: `Loja Centro - Goiânia`
- 1 PDV: `PDV 01`
- 5 produtos de exemplo

O frontend está montado como `StaticFiles` e é servido diretamente pela mesma aplicação.

---

## Banco de dados

### Models

#### Loja
- id: inteiro
- nome: string
- endereco: string
- ativa: boolean
- relações: `pdvs`, `vendas`

#### PDV
- id: inteiro
- loja_id: inteiro (FK para `lojas`)
- nome: string
- codigo: string
- ativo: boolean
- ultimo_sync: datetime
- relação: `loja`, `vendas`

#### Produto
- id: inteiro
- codigo_barras: string única
- nome: string
- preco: float
- estoque: inteiro
- estoque_minimo: inteiro
- ativo: boolean
- atualizado_em: datetime
- relação: `itens_venda`

#### Venda
- id: inteiro
- loja_id: inteiro (FK para `lojas`)
- pdv_id: inteiro (FK para `pdvs`)
- data_venda: datetime
- total: float
- forma_pagamento: string
- status_sync: string
- relação: `loja`, `pdv`, `itens`

#### ItemVenda
- id: inteiro
- venda_id: inteiro (FK para `vendas`)
- produto_id: inteiro (FK para `produtos`)
- quantidade: inteiro
- preco_unitario: float
- subtotal: float

#### Sincronizacao
- id: inteiro
- tipo: string
- entidade: string
- entidade_id: inteiro
- descricao: texto
- status: string (`pendente`, `aplicado`)
- criado_em: datetime
- aplicado_em: datetime

---

## Lógica do CRUD

### Sincronização

- `crud.criar_sync(...)` registra entradas na tabela `sincronizacoes` sempre que há alteração relevante.
- Sincronização é simulada por um registro pendente que depois pode ser aplicado por PDV.
- `get_sync_pendentes` lista todas as pendências.
- `get_sync_pdv` retorna as pendências do PDV (no modelo atual, retorna todas as pendências para qualquer PDV).
- `aplicar_sync` marca um registro como aplicado e atualiza `ultimo_sync` do PDV opcional.
- `aplicar_todas_sync` aplica todas as pendências em lote.

### Lojas

- `get_lojas` retorna todas as lojas ordenadas por nome.
- `get_loja` obtém uma loja por id.
- `create_loja` cria nova loja.
- `update_loja` atualiza dados de uma loja existente.

### PDVs

- `get_pdvs` retorna todos os PDVs com dados da loja.
- `get_pdvs_loja` retorna todos os PDVs de uma loja específica.
- `get_pdv` retorna um PDV por id.
- `create_pdv` cria novo PDV e valida existência da loja.
- `update_pdv` atualiza dados do PDV.

### Produtos

- `get_produtos` lista produtos, com opção de filtrar apenas ativos.
- `get_produto_id` busca produto por id.
- `get_produto_codigo` busca produto pelo código de barras.
- `create_produto` cria produto e registra sincronização.
- `update_produto` atualiza qualquer campo do produto e registra os tipos de sincronização apropriados (`preco`, `estoque`, `produto`).
- `delete_produto` apenas desativa produto, marca `ativo = False`, e cria sincronização.

### Estoque

- `get_estoque` retorna todos os produtos.
- `get_estoque_baixo` retorna produtos ativos cujo estoque está igual ou abaixo do mínimo.
- `update_estoque_produto` altera o estoque, valida quantidade não-negativa e cria sincronização de estoque.

### Vendas

- `get_venda`, `get_vendas`, `get_vendas_loja`, `get_vendas_pdv` trazem vendas com relacionamentos carregados (itens, produto, loja, pdv).
- `create_venda` valida:
  - forma de pagamento válida (`dinheiro`, `cartao_credito`, `cartao_debito`, `pix`)
  - existência de loja e PDV
  - PDV pertence à loja informada
  - itens presentes
  - produtos existem e estão ativos
  - estoque suficiente para cada item
- Se válido, cria a venda, reduz o estoque dos produtos, cria itens de venda e registra uma sincronização de venda.

---

## API REST

Base: `http://localhost:8000`

### Rotas gerais

- `GET /` - status do sistema
- `GET /painel` - redireciona para `/erp.html`

### Produtos

- `GET /produtos`
  - Retorna lista de produtos.
- `GET /produtos/{codigo_barras}`
  - Busca produto pelo código de barras.
- `POST /produtos`
  - Cria produto.
  - Body:
    - `codigo_barras` (string)
    - `nome` (string)
    - `preco` (float)
    - `estoque` (int)
    - `estoque_minimo` (int)
    - `ativo` (bool, opcional)
- `PUT /produtos/{produto_id}`
  - Atualiza campos do produto.
  - Atualiza `atualizado_em` e cria pendência de sincronização.
- `DELETE /produtos/{produto_id}`
  - Marca produto como inativo.

### Lojas

- `GET /lojas`
  - Lista todas as lojas.
- `POST /lojas`
  - Cria nova loja.
  - Body: `nome`, `endereco`, `ativa`.
- `PUT /lojas/{loja_id}`
  - Atualiza loja especificada.

### PDVs

- `GET /pdvs`
  - Lista todos os PDVs com o nome da loja.
- `GET /pdvs/loja/{loja_id}`
  - Lista PDVs de uma loja.
- `POST /pdvs`
  - Cria novo PDV.
  - Body: `loja_id`, `nome`, `codigo`, `ativo`.
- `PUT /pdvs/{pdv_id}`
  - Atualiza PDV.

### Estoque

- `GET /estoque`
  - Retorna produtos com campos de estoque.
- `GET /estoque/baixo`
  - Retorna produtos cujo estoque está baixo.
- `PUT /estoque/produto/{produto_id}`
  - Ajusta estoque do produto.
  - Body: `estoque`.

### Vendas

- `GET /vendas`
  - Lista todas as vendas.
- `GET /vendas/loja/{loja_id}`
  - Lista vendas de uma loja.
- `GET /vendas/pdv/{pdv_id}`
  - Lista vendas de um PDV.
- `GET /vendas/{venda_id}`
  - Retorna venda específica.
- `POST /vendas`
  - Registra nova venda.
  - Body:
    - `loja_id` (int)
    - `pdv_id` (int)
    - `forma_pagamento` (string)
    - `itens` (lista de `{ produto_id, quantidade }`)

### Sincronização

- `GET /sincronizacao/pendentes`
  - Retorna pendências de sincronização.
- `GET /sincronizacao/pdv/{pdv_id}`
  - Retorna pendências para o PDV (modelo atual: todas as pendências).
- `POST /sincronizacao/aplicar/{sync_id}`
  - Marca pendência como aplicada.
  - Query opcional: `pdv_id`.
- `POST /sincronizacao/aplicar-todas`
  - Aplica todas as pendências.
  - Query opcional: `pdv_id`.

### Relatórios

- `GET /relatorios/resumo`
  - Retorna resumo financeiro e estoque.
- `GET /relatorios/vendas-por-loja`
  - Retorna vendas agregadas por loja.
- `GET /relatorios/vendas-por-pdv`
  - Retorna vendas agregadas por PDV.
- `GET /relatorios/estoque-baixo`
  - Retorna produtos com estoque baixo.
- `GET /relatorios/vendas-recentes`
  - Retorna as vendas mais recentes.

---

## Frontend

### Páginas

- `frontend/erp.html` - painel ERP
- `frontend/pdv.html` - PDV para registrar vendas
- `frontend/relatorios.html` - dashboard de relatórios
- `frontend/style.css` - estilos visuais
- `frontend/erp.js`, `frontend/pdv.js`, `frontend/relatorios.js` - comportamentos JavaScript

### Consumo de API

O frontend usa `http://localhost:8000` como base da API.

#### ERP

- Lista e cria lojas em `/lojas`
- Lista e cria PDVs em `/pdvs`
- Lista, atualiza e desativa produtos em `/produtos`
- Visualiza pendências de sincronização em `/sincronizacao/pendentes`
- Lista vendas no endpoint `/vendas`

#### PDV

- Carrega lojas em `/lojas`
- Carrega PDVs por loja em `/pdvs/loja/{loja_id}`
- Busca produtos por código de barras em `/produtos/{codigo_barras}`
- Registra vendas em `/vendas`
- Sincroniza em `/sincronizacao/pdv/{pdv_id}` e `/sincronizacao/aplicar-todas`

#### Relatórios

- Consome `/relatorios/resumo`
- Consome `/relatorios/vendas-por-loja`
- Consome `/relatorios/vendas-por-pdv`
- Consome `/relatorios/estoque-baixo`
- Consome `/vendas` ou `/vendas-recentes`

---

## Como rodar

### Local

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Docker

```bash
docker compose up --build
```

---

## Variáveis de ambiente

- `DATABASE_URL` - URL do banco, padrão `sqlite:///./mercadogo.db`

---

## Observações importantes

- A `sincronizacao` é uma simulação de fila. Nem toda pendência é específica de um PDV.
- `DELETE /produtos/{produto_id}` não remove o produto do banco; apenas o desativa.
- `POST /vendas` reduz o estoque dos produtos automaticamente.
- `status_sync` da venda é preenchido com `sincronizada`.
- O frontend estático é servido por FastAPI a partir da raiz.
