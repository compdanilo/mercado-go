# MercadoGO - notas técnicas

O backend fica em `backend/app` e o front em `frontend/`, servido pela própria API.

## Código

- `main.py`: cria o app, cria as tabelas e roda o seed na subida
- `database.py`: engine e sessão (`DATABASE_URL`)
- `models.py`: tabelas
- `schemas.py`: modelos do Pydantic
- `crud.py`: regras de negócio e consultas
- `routers/`: uma rota por recurso

## Tabelas

`lojas`, `pdvs` (código único dentro da loja), `produtos` (código de barras único), `vendas`, `itens_venda` e `sincronizacoes`.

`sincronizacoes.status` é `pendente` ou `aplicado`.

## Regras de venda

`POST /vendas` recusa a venda se:

- a forma de pagamento não for `dinheiro`, `cartao_credito`, `cartao_debito` ou `pix`
- a loja ou o PDV não existirem, estiverem inativos, ou o PDV não for da loja
- a lista de itens estiver vazia
- algum produto não existir ou estiver inativo
- não houver estoque (itens repetidos do mesmo produto são somados antes)

Se passar, grava a venda, baixa o estoque e cria uma pendência de sincronização.

`DELETE /produtos/{id}` só marca o produto como inativo.

## Rotas

Todas estão documentadas no Swagger (`/docs`). Resumo:

| Recurso | Rotas |
|---|---|
| Produtos | `GET /produtos`, `GET /produtos/{codigo_barras}`, `POST`, `PUT /{id}`, `DELETE /{id}` |
| Lojas | `GET`, `POST`, `PUT /{id}` em `/lojas` |
| PDVs | `GET /pdvs`, `GET /pdvs/loja/{id}`, `POST`, `PUT /{id}` |
| Estoque | `GET /estoque`, `GET /estoque/baixo`, `PUT /estoque/produto/{id}` |
| Vendas | `GET /vendas`, `GET /vendas/loja/{id}`, `GET /vendas/pdv/{id}`, `GET /vendas/{id}`, `POST /vendas` |
| Sincronização | `GET /sincronizacao/pendentes`, `GET /sincronizacao/pdv/{id}`, `POST /sincronizacao/aplicar/{id}`, `POST /sincronizacao/aplicar-todas` |
| Relatórios | `/relatorios/resumo`, `vendas-por-loja`, `vendas-por-pdv`, `estoque-baixo`, `vendas-recentes` |

## Limitações conhecidas

- A sincronização não é por PDV: `GET /sincronizacao/pdv/{id}` devolve todas as pendências e aplicar uma marca como aplicada para todo mundo.
- Aplicar uma pendência só muda o status, não leva dado nenhum para o PDV.
- Valores em dinheiro usam `Float`.
- Não tem autenticação.
- O banco é criado com `create_all`, sem migrations. Mudanças de schema exigem recriar o banco.
