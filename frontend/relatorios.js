/**
 * Relatórios - MercadoGO
 */
const API_URL = "http://localhost:8000";

const msg = document.getElementById("msg");

function mostrar(texto, tipo = "erro") {
  msg.textContent = texto;
  msg.className = `msg ${tipo}`;
  msg.classList.remove("hidden");
}

function moeda(v) {
  return Number(v).toFixed(2).replace(".", ",");
}

function dataBR(iso) {
  return new Date(iso).toLocaleString("pt-BR");
}

async function api(url) {
  const res = await fetch(`${API_URL}${url}`);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || res.statusText);
  return data;
}

async function carregar() {
  try {
    const [resumo, vendas, porLoja, porPdv, baixo] = await Promise.all([
      api("/relatorios/resumo"),
      api("/relatorios/vendas-recentes"),
      api("/relatorios/vendas-por-loja"),
      api("/relatorios/vendas-por-pdv"),
      api("/relatorios/estoque-baixo"),
    ]);

    document.getElementById("cards-resumo").innerHTML = `
      <div class="card"><div class="valor">R$ ${moeda(resumo.total_vendido)}</div><div class="rotulo">Total vendido</div></div>
      <div class="card"><div class="valor">${resumo.quantidade_vendas}</div><div class="rotulo">Quantidade de vendas</div></div>
      <div class="card"><div class="valor">${resumo.quantidade_produtos}</div><div class="rotulo">Produtos ativos</div></div>
      <div class="card"><div class="valor">${resumo.produtos_estoque_baixo}</div><div class="rotulo">Estoque baixo</div></div>
    `;

    document.getElementById("tb-vendas").innerHTML =
      vendas.length === 0
        ? "<tr><td colspan='6'>Sem vendas.</td></tr>"
        : vendas
            .map(
              (v) => `<tr>
          <td>${v.id}</td><td>${dataBR(v.data_venda)}</td><td>${v.loja_nome}</td>
          <td>${v.pdv_nome}</td><td>R$ ${moeda(v.total)}</td><td>${v.forma_pagamento}</td>
        </tr>`
            )
            .join("");

    document.getElementById("tb-loja").innerHTML = porLoja
      .map(
        (l) => `<tr><td>${l.loja_nome}</td><td>${l.quantidade_vendas}</td><td>R$ ${moeda(l.total_vendido)}</td></tr>`
      )
      .join("");

    document.getElementById("tb-pdv").innerHTML = porPdv
      .map(
        (p) => `<tr><td>${p.pdv_nome}</td><td>${p.loja_nome}</td><td>${p.quantidade_vendas}</td><td>R$ ${moeda(p.total_vendido)}</td></tr>`
      )
      .join("");

    document.getElementById("tb-baixo").innerHTML =
      baixo.length === 0
        ? "<tr><td colspan='4'>Nenhum produto com estoque baixo.</td></tr>"
        : baixo
            .map(
              (p) => `<tr><td>${p.codigo_barras}</td><td>${p.nome}</td><td>${p.estoque}</td><td>${p.estoque_minimo}</td></tr>`
            )
            .join("");
  } catch (err) {
    mostrar("Erro ao carregar relatórios. Backend rodando? " + err.message);
  }
}

carregar();
