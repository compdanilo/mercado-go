const API_URL = "";

const msg = document.getElementById("msg");
let produtoAtual = null;
let carrinho = [];

const PAGAMENTO_LABEL = {
  dinheiro: "Dinheiro",
  cartao_credito: "Cartão de crédito",
  cartao_debito: "Cartão de débito",
  pix: "PIX",
};

function mostrar(texto, tipo = "info") {
  msg.textContent = texto;
  msg.className = `msg ${tipo}`;
  msg.classList.remove("hidden");
  setTimeout(() => msg.classList.add("hidden"), 6000);
}

function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function moeda(v) {
  return Number(v).toFixed(2).replace(".", ",");
}

function dataBR(iso) {
  return new Date(iso).toLocaleString("pt-BR");
}

async function api(url, opts = {}) {
  const res = await fetch(`${API_URL}${url}`, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const det = data.detail;
    throw new Error(typeof det === "string" ? det : JSON.stringify(det) || res.statusText);
  }
  return data;
}

function totalCarrinho() {
  return carrinho.reduce((s, i) => s + i.preco * i.quantidade, 0);
}

function renderCarrinho() {
  document.getElementById("tb-carrinho").innerHTML = carrinho
    .map(
      (item, idx) => `<tr>
      <td>${esc(item.codigo_barras)}</td><td>${esc(item.nome)}</td><td>${item.quantidade}</td>
      <td>R$ ${moeda(item.preco)}</td><td>R$ ${moeda(item.preco * item.quantidade)}</td>
      <td><button type="button" class="alerta" data-idx="${idx}">Remover</button></td>
    </tr>`
    )
    .join("");
  document.getElementById("total").textContent = moeda(totalCarrinho());
  document.querySelectorAll("[data-idx]").forEach((btn) => {
    btn.onclick = () => {
      carrinho.splice(parseInt(btn.dataset.idx, 10), 1);
      renderCarrinho();
    };
  });
}

async function carregarLojas() {
  const lojas = await api("/lojas");
  const sel = document.getElementById("sel_loja");
  sel.innerHTML = lojas.map((l) => `<option value="${l.id}">${esc(l.nome)}</option>`).join("");
  sel.onchange = carregarPdvsLoja;
  await carregarPdvsLoja();
}

async function carregarPdvsLoja() {
  const lojaId = document.getElementById("sel_loja").value;
  const pdvs = await api(`/pdvs/loja/${lojaId}`);
  const sel = document.getElementById("sel_pdv");
  sel.innerHTML = pdvs.map((p) => `<option value="${p.id}">${esc(p.nome)} (${esc(p.codigo)})</option>`).join("");
}

async function buscarProduto() {
  const codigo = document.getElementById("codigo").value.trim();
  if (!codigo) return mostrar("Informe o código de barras.", "erro");
  try {
    produtoAtual = await api(`/produtos/${encodeURIComponent(codigo)}`);
    if (!produtoAtual.ativo) throw new Error("Produto inativo.");
    const info = document.getElementById("produto-info");
    info.textContent = `${esc(produtoAtual.nome)} — R$ ${moeda(produtoAtual.preco)} — Estoque: ${produtoAtual.estoque}`;
    info.className = "msg info";
    info.classList.remove("hidden");
  } catch (err) {
    produtoAtual = null;
    mostrar(err.message, "erro");
  }
}

function adicionarCarrinho() {
  if (!produtoAtual) return mostrar("Busque um produto primeiro.", "erro");
  const qtd = parseInt(document.getElementById("qtd").value, 10);
  if (!qtd || qtd < 1) return mostrar("Quantidade inválida.", "erro");

  const existente = carrinho.find((i) => i.produto_id === produtoAtual.id);
  const qtdCarrinho = existente ? existente.quantidade : 0;
  if (qtdCarrinho + qtd > produtoAtual.estoque) {
    return mostrar(`Estoque insuficiente. Disponível: ${produtoAtual.estoque}`, "erro");
  }

  if (existente) existente.quantidade += qtd;
  else {
    carrinho.push({
      produto_id: produtoAtual.id,
      codigo_barras: produtoAtual.codigo_barras,
      nome: produtoAtual.nome,
      preco: produtoAtual.preco,
      quantidade: qtd,
    });
  }
  document.getElementById("codigo").value = "";
  document.getElementById("qtd").value = "1";
  produtoAtual = null;
  document.getElementById("produto-info").classList.add("hidden");
  renderCarrinho();
  mostrar("Item adicionado ao carrinho.", "ok");
}

async function finalizarVenda() {
  if (!carrinho.length) return mostrar("Carrinho vazio.", "erro");
  const loja_id = parseInt(document.getElementById("sel_loja").value, 10);
  const pdv_id = parseInt(document.getElementById("sel_pdv").value, 10);
  const forma_pagamento = document.getElementById("pagamento").value;

  try {
    const venda = await api("/vendas", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        loja_id,
        pdv_id,
        forma_pagamento,
        itens: carrinho.map((i) => ({ produto_id: i.produto_id, quantidade: i.quantidade })),
      }),
    });

    const lojaNome = document.getElementById("sel_loja").selectedOptions[0].text;
    const pdvNome = document.getElementById("sel_pdv").selectedOptions[0].text;
    let linhasItens = "Itens:\n";
    venda.itens.forEach((i) => {
      linhasItens += `${esc(i.produto_nome)} | ${i.quantidade} | R$ ${moeda(i.preco_unitario)} | R$ ${moeda(i.subtotal)}\n`;
    });

    document.getElementById("comprovante").textContent =
      `MercadoGO\n` +
      `Venda Nº: ${venda.id}\n` +
      `Loja: ${lojaNome}\n` +
      `PDV: ${pdvNome}\n` +
      `Data: ${dataBR(venda.data_venda)}\n\n` +
      linhasItens +
      `\nTotal: R$ ${moeda(venda.total)}\n` +
      `Pagamento: ${PAGAMENTO_LABEL[venda.forma_pagamento] || venda.forma_pagamento}`;

    document.getElementById("sec-comprovante").classList.remove("hidden");
    carrinho = [];
    renderCarrinho();
    mostrar("Venda enviada ao ERP. Estoque atualizado.", "ok");
  } catch (err) {
    mostrar(err.message, "erro");
  }
}

async function sincronizar() {
  const pdv_id = document.getElementById("sel_pdv").value;
  try {
    const pendentes = await api(`/sincronizacao/pdv/${pdv_id}`);
    const info = document.getElementById("sync-info");
    if (!pendentes.length) {
      info.textContent = "Nenhuma atualização pendente.";
    } else {
      await api(`/sincronizacao/aplicar-todas?pdv_id=${pdv_id}`, { method: "POST" });
      info.textContent = `${pendentes.length} atualização(ões) aplicada(s).`;
    }
    info.classList.remove("hidden");
  } catch (err) {
    mostrar(err.message, "erro");
  }
}

document.getElementById("btn-buscar").onclick = buscarProduto;
document.getElementById("btn-add").onclick = adicionarCarrinho;
document.getElementById("btn-limpar").onclick = () => {
  carrinho = [];
  renderCarrinho();
};
document.getElementById("btn-finalizar").onclick = finalizarVenda;
document.getElementById("btn-sync").onclick = sincronizar;
document.getElementById("codigo").addEventListener("keypress", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    buscarProduto();
  }
});

carregarLojas().catch((e) => mostrar("API offline? Inicie o backend. " + e.message, "erro"));
renderCarrinho();
