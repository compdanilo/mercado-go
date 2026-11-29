const API_URL = "";

const msg = document.getElementById("msg");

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

async function carregarLojasSelect() {
  const lojas = await api("/lojas");
  const sel = document.getElementById("pdv_loja");
  sel.innerHTML = lojas.map((l) => `<option value="${l.id}">${esc(l.nome)}</option>`).join("");
}

async function carregarProdutos() {
  const lista = await api("/produtos");
  document.getElementById("tb-produtos").innerHTML = lista
    .map(
      (p) => `
    <tr>
      <td>${p.id}</td>
      <td>${esc(p.codigo_barras)}</td>
      <td>${esc(p.nome)}</td>
      <td>R$ ${moeda(p.preco)}</td>
      <td>${p.estoque}</td>
      <td>${p.estoque_minimo}</td>
      <td class="${p.ativo ? "status-ativo" : "status-inativo"}">${p.ativo ? "Ativo" : "Inativo"}</td>
      <td class="acoes-cell">
        <form class="inline" data-id="${p.id}" onsubmit="return editarProduto(event, ${p.id})">
          <input name="preco" type="number" step="0.01" min="0" value="${p.preco}" style="width:70px" title="Preço">
          <input name="estoque" type="number" min="0" value="${p.estoque}" style="width:60px" title="Estoque">
          <button type="submit">Salvar</button>
        </form>
        ${p.ativo ? `<button type="button" class="alerta" onclick="desativarProduto(${p.id})">Desativar</button>` : ""}
      </td>
    </tr>`
    )
    .join("");
}

window.editarProduto = async (e, id) => {
  e.preventDefault();
  const f = e.target;
  try {
    await api(`/produtos/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        preco: parseFloat(f.preco.value),
        estoque: parseInt(f.estoque.value, 10),
      }),
    });
    mostrar("Produto atualizado. Sincronização pendente criada.", "ok");
    carregarProdutos();
    carregarSync();
  } catch (err) {
    mostrar(err.message, "erro");
  }
  return false;
};

window.desativarProduto = async (id) => {
  if (!confirm("Desativar este produto?")) return;
  try {
    await api(`/produtos/${id}`, { method: "DELETE" });
    mostrar("Produto desativado.", "ok");
    carregarProdutos();
    carregarSync();
  } catch (err) {
    mostrar(err.message, "erro");
  }
};

async function carregarLojas() {
  const lista = await api("/lojas");
  document.getElementById("tb-lojas").innerHTML =
    lista.map((l) => `<tr><td>${l.id}</td><td>${esc(l.nome)}</td><td>${esc(l.endereco)}</td><td>${l.ativa ? "Sim" : "Não"}</td></tr>`).join("") ||
    "<tr><td colspan='4'>Nenhuma loja.</td></tr>";
}

async function carregarPdvs() {
  const lista = await api("/pdvs");
  document.getElementById("tb-pdvs").innerHTML = lista
    .map(
      (p) => `<tr>
      <td>${p.id}</td><td>${p.loja_nome || "-"}</td><td>${esc(p.nome)}</td><td>${esc(p.codigo)}</td>
      <td>${p.ativo ? "Sim" : "Não"}</td>
      <td>${p.ultimo_sync ? dataBR(p.ultimo_sync) : "Nunca"}</td>
    </tr>`
    )
    .join("");
}

async function carregarSync() {
  const lista = await api("/sincronizacao/pendentes");
  document.getElementById("tb-sync").innerHTML =
    lista.length === 0
      ? "<tr><td colspan='5'>Nenhuma pendência.</td></tr>"
      : lista
          .map(
            (s) => `<tr>
        <td>${s.id}</td><td>${esc(s.tipo)}</td><td>${esc(s.descricao)}</td>
        <td>${esc(s.status)}</td><td>${dataBR(s.criado_em)}</td>
      </tr>`
          )
          .join("");
}

async function carregarVendas() {
  const lista = await api("/vendas");
  document.getElementById("tb-vendas").innerHTML =
    lista.length === 0
      ? "<tr><td colspan='7'>Nenhuma venda.</td></tr>"
      : lista
          .map(
            (v) => `<tr>
        <td>${v.id}</td><td>${dataBR(v.data_venda)}</td><td>${esc(v.loja_nome)}</td>
        <td>${esc(v.pdv_nome)}</td><td>R$ ${moeda(v.total)}</td><td>${esc(v.forma_pagamento)}</td>
        <td>${v.status_sync}</td>
      </tr>`
          )
          .join("");
}

document.getElementById("form-produto").onsubmit = async (e) => {
  e.preventDefault();
  try {
    await api("/produtos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        codigo_barras: document.getElementById("p_codigo").value.trim(),
        nome: document.getElementById("p_nome").value.trim(),
        preco: parseFloat(document.getElementById("p_preco").value),
        estoque: parseInt(document.getElementById("p_estoque").value, 10),
        estoque_minimo: parseInt(document.getElementById("p_est_min").value, 10),
      }),
    });
    e.target.reset();
    mostrar("Produto cadastrado.", "ok");
    carregarProdutos();
    carregarSync();
  } catch (err) {
    mostrar(err.message, "erro");
  }
};

document.getElementById("form-loja").onsubmit = async (e) => {
  e.preventDefault();
  try {
    await api("/lojas", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        nome: document.getElementById("l_nome").value.trim(),
        endereco: document.getElementById("l_endereco").value.trim(),
      }),
    });
    e.target.reset();
    mostrar("Loja cadastrada.", "ok");
    carregarLojas();
    carregarLojasSelect();
  } catch (err) {
    mostrar(err.message, "erro");
  }
};

document.getElementById("form-pdv").onsubmit = async (e) => {
  e.preventDefault();
  try {
    await api("/pdvs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        loja_id: parseInt(document.getElementById("pdv_loja").value, 10),
        nome: document.getElementById("pdv_nome").value.trim(),
        codigo: document.getElementById("pdv_codigo").value.trim(),
      }),
    });
    e.target.reset();
    mostrar("PDV cadastrado.", "ok");
    carregarPdvs();
  } catch (err) {
    mostrar(err.message, "erro");
  }
};

carregarLojasSelect();
carregarProdutos();
carregarLojas();
carregarPdvs();
carregarSync();
carregarVendas();
setInterval(() => {
  carregarVendas();
  carregarSync();
}, 10000);
