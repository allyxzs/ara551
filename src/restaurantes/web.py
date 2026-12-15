"""UI-objeto do ARA 551: lousa de cardápio do dia, escrita a giz, com as
mesas numeradas do salão desenhadas ao lado."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 551 — Restaurantes &amp; Bares · lousa do dia</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Georgia,'Times New Roman',serif;
background:repeating-linear-gradient(90deg,#5a4030 0 90px,#4e3728 90px 180px);
min-height:100vh;padding:26px 14px 44px;color:#f3ecd9}
h1{text-align:center;margin:0;font-size:30px;letter-spacing:2px;color:#f7f1de;
text-shadow:0 2px 6px rgba(0,0,0,.6)}
.sub{text-align:center;margin:6px 0 20px;font-style:italic;color:#e6d9ba}
.lousa{max-width:980px;margin:0 auto;background:#22392e;
border:14px solid #6e4f33;border-radius:8px;padding:24px 30px 28px;
box-shadow:inset 0 0 60px rgba(0,0,0,.45),0 18px 42px rgba(0,0,0,.55);
position:relative}
.lousa:after{content:"";position:absolute;left:30px;right:30px;bottom:-14px;
height:14px;background:#7d5a3a;border-radius:0 0 6px 6px}
.titulo-giz{text-align:center;font-size:26px;letter-spacing:3px;margin:0;
border-bottom:2px dashed rgba(243,236,217,.55);padding-bottom:10px}
.colunas{display:grid;grid-template-columns:1.25fr 1fr;gap:34px;margin-top:18px}
@media(max-width:760px){.colunas{grid-template-columns:1fr}}
h2{font-size:18px;letter-spacing:2px;margin:0 0 10px;color:#ffd98a}
.prato{display:flex;align-items:baseline;gap:8px;padding:5px 0;font-size:16px}
.prato .pontos{flex:1;border-bottom:2px dotted rgba(243,236,217,.5)}
.prato small{color:#cfe0d2}
.prato .alerta{color:#ffb27d;font-weight:bold}
.mesas{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.mesa{aspect-ratio:1;border:3px solid rgba(243,236,217,.75);border-radius:50%;
display:flex;flex-direction:column;align-items:center;justify-content:center;
font-size:20px;background:rgba(255,255,255,.05)}
.mesa small{font-size:11px;letter-spacing:1px}
.mesa.ocupada{background:#8a4b2a;border-color:#ffd98a}
.mesa.livre{color:#bfe3c8}
.linha{display:flex;justify-content:space-between;gap:12px;padding:5px 0;
border-bottom:1px dashed rgba(243,236,217,.35);font-size:15px}
.giz-amarelo{color:#ffd98a}.giz-rosa{color:#ffb7c5}
textarea{width:100%;height:150px;margin-top:16px;background:rgba(0,0,0,.25);
color:#f3ecd9;border:1px dashed rgba(243,236,217,.6);border-radius:4px;
padding:10px;font:13px/1.5 monospace}
button{font:inherit;font-size:15px;margin-top:10px;padding:8px 20px;cursor:pointer;
background:#f3ecd9;color:#22392e;border:none;border-radius:3px;font-weight:bold}
.erro{color:#ffb27d}
</style></head><body>
<h1>ARA 551 · RESTAURANTES &amp; BARES</h1>
<p class="sub">a lousa do dia: cardápio, mesas do salão, delivery e escala — só nesta máquina</p>
<div class="lousa">
  <p class="titulo-giz">~ CARDÁPIO DO DIA ~</p>
  <div class="colunas">
    <section>
      <h2>PRATOS &amp; MARGENS</h2>
      <div id="cardapio">escrevendo a giz…</div>
      <h2 style="margin-top:22px">DELIVERY</h2>
      <div id="delivery"></div>
    </section>
    <section>
      <h2>MESAS DO SALÃO</h2>
      <div class="mesas" id="mesas"></div>
      <div id="mesas-resumo" style="margin-top:12px"></div>
      <h2 style="margin-top:22px">ESCALA DO SALÃO</h2>
      <div id="equipe"></div>
    </section>
  </div>
  <div id="alertas" style="margin-top:18px"></div>
  <textarea id="entrada" aria-label="JSON do restaurante"></textarea>
  <button id="analisar">Apagar e reescrever a lousa</button>
  <p id="erro" class="erro"></p>
</div>
<script>
const fmt = v => "R$ " + Number(v).toFixed(2).replace(".", ",");
let dadosDemo = null;
function desenhar(dados, r) {
  document.getElementById("cardapio").innerHTML = r.cardapio.map(i =>
    `<div class="prato"><span>${i.prato} <small>(${i.categoria})</small></span>` +
    `<span class="pontos"></span><span>${fmt(i.preco)}</span>` +
    `<small class="${i.alerta_margem ? "alerta" : ""}">margem ${i.margem_pct.toFixed(0)}% · lucro/dia ${fmt(i.lucro_dia)}</small></div>`).join("") +
    `<div class="linha giz-amarelo"><span>★ prato estrela</span><b>${r.prato_estrela}</b></div>` +
    `<div class="linha"><span>receita do cardápio/dia</span><b>${fmt(r.receita_cardapio_dia)}</b></div>` +
    `<div class="linha"><span>lucro do cardápio/dia</span><b>${fmt(r.lucro_cardapio_dia)}</b></div>`;
  document.getElementById("mesas").innerHTML = dados.mesas.map(m =>
    `<div class="mesa ${m.ocupada ? "ocupada" : "livre"}">${m.numero}` +
    `<small>${m.ocupada ? fmt(m.consumo) : m.lugares + " lugares"}</small></div>`).join("");
  document.getElementById("mesas-resumo").innerHTML =
    `<div class="linha"><span>ocupação</span><b>${r.mesas.ocupadas}/${r.mesas.total} mesas (${r.mesas.ocupacao_pct.toFixed(0)}%)</b></div>` +
    `<div class="linha"><span>consumo aberto</span><b>${fmt(r.mesas.consumo_aberto)}</b></div>` +
    `<div class="linha"><span>ticket médio por mesa</span><b>${fmt(r.mesas.ticket_medio_mesa)}</b></div>`;
  document.getElementById("delivery").innerHTML = dados.delivery.map(p =>
    `<div class="linha"><span>${p.id} · ${p.cliente}</span>` +
    `<span class="${p.status !== "entregue" && p.minutos > 45 ? "giz-rosa" : ""}">${p.status} · ${p.minutos} min · ${fmt(p.total)}</span></div>`).join("") +
    `<div class="linha giz-amarelo"><span>receita delivery</span><b>${fmt(r.delivery.receita)}</b></div>`;
  document.getElementById("equipe").innerHTML =
    Object.entries(r.equipe.por_turno).map(([turno, nomes]) =>
      `<div class="linha"><span>${turno}</span><span>${nomes.join(", ")}</span></div>`).join("") +
    `<div class="linha"><span>de folga</span><span>${r.equipe.de_folga.join(", ") || "ninguém"}</span></div>`;
  document.getElementById("alertas").innerHTML = r.alertas.map(a =>
    `<div class="linha giz-rosa"><span>⚠ ${a}</span></div>`).join("");
}
fetch("/api/demo").then(r => r.json()).then(d => {
  dadosDemo = d.dados;
  document.getElementById("entrada").value = JSON.stringify(d.dados, null, 2);
  desenhar(d.dados, d.resumo);
});
document.getElementById("analisar").onclick = async () => {
  const erro = document.getElementById("erro");
  try {
    const dados = JSON.parse(document.getElementById("entrada").value);
    const r = await fetch("/api/analisar", {method: "POST",
      headers: {"Content-Type": "application/json"}, body: JSON.stringify(dados)});
    const corpo = await r.json();
    if (!r.ok) throw new Error(corpo.erro || "erro");
    erro.textContent = "";
    desenhar(dados, corpo);
  } catch (e) { erro.textContent = "Não deu para ler a lousa: " + e.message; }
};
</script></body></html>
"""
