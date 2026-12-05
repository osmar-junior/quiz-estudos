import { criarStore } from "./store.js";
import {
  NIVEIS, nomeNivel, DIFICULDADE, TAMANHO_TESTE,
  aplicarResposta, montarTeste, contar, desempenhoPorDificuldade, embaralhar, estado,
} from "./engine.js";

const $app = document.getElementById("app");
const store = criarStore();
const S = { user: null, dados: null, banco: [], assuntos: [], materias: [], materia: null, porId: new Map(), figuras: {}, view: "carregando", teste: null, ultimo: null, outros: [], menu: false };

// ------------------------------------------------------------ utilitários
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
// Marcação mínima do banco: **negrito**, *itálico*, ~subscrito~, ^sobrescrito^
const fmt = (s) => esc(s)
  .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
  .replace(/\*(.+?)\*/g, "<i>$1</i>")
  .replace(/~(.+?)~/g, "<sub>$1</sub>")
  .replace(/\^(.+?)\^/g, "<sup>$1</sup>")
  .replace(/\n/g, "<br>");
const LETRAS = ["A", "B", "C", "D", "E"];
const assunto = (id) => S.assuntos.find((a) => a.id === id);
// Matérias: o escopo "misto:<matéria>" sorteia só da matéria; "misto" (antigo) vale para a primeira.
const ehMisto = (e) => String(e).startsWith("misto");
const materiaDe = (e) => (ehMisto(e) ? String(e).split(":")[1] || S.materias[0]?.id : assunto(e)?.materia);
const materia = (id) => S.materias.find((m) => m.id === id);
const assuntosDa = (m) => S.assuntos.filter((a) => a.materia === m);
const bancoDa = (m) => S.banco.filter((q) => assunto(q.assunto)?.materia === m);
const varias = () => S.materias.length > 1;
const nomeEscopo = (e) => (ehMisto(e)
  ? `Teste misturado${varias() ? ` de ${materia(materiaDe(e))?.nome || ""}` : ""}`
  : assunto(e)?.nome || "");
function lerMateria() {
  let m = null;
  try { m = localStorage.getItem("lamina-materia"); } catch {}
  return materia(m) ? m : S.materias[0]?.id;
}

const LOGO = `<svg viewBox="0 0 30 30" aria-hidden="true"><circle cx="15" cy="15" r="13.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="11" cy="12" r="3.2" fill="var(--resp)"/><circle cx="19" cy="13.5" r="3.2" fill="var(--cardio)"/><circle cx="13.5" cy="19.5" r="3.2" fill="var(--vermes)"/></svg>`;
const ICON = {
  x: `<svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 4l10 10M14 4L4 14"/></svg>`,
  seta: `<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10h12M11 5l5 5-5 5"/></svg>`,
  voltar: `<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 10H4M9 5l-5 5 5 5"/></svg>`,
  certo: `<svg viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 11.5l4 4 8-9"/></svg>`,
  errado: `<svg viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 6l10 10M16 6L6 16"/></svg>`,
  anel: `<svg viewBox="0 0 16 16"><circle cx="8" cy="8" r="5.5" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>`,
  google: `<svg viewBox="0 0 24 24"><path fill="#4285F4" d="M23.5 12.3c0-.8-.1-1.6-.2-2.3H12v4.4h6.5a5.6 5.6 0 0 1-2.4 3.6v3h3.9c2.3-2.1 3.5-5.2 3.5-8.7z"/><path fill="#34A853" d="M12 24c3.2 0 6-1.1 7.9-2.9l-3.9-3c-1.1.7-2.4 1.2-4 1.2-3.1 0-5.7-2.1-6.6-4.9H1.4v3.1A12 12 0 0 0 12 24z"/><path fill="#FBBC05" d="M5.4 14.3a7.2 7.2 0 0 1 0-4.6V6.6h-4a12 12 0 0 0 0 10.8l4-3.1z"/><path fill="#EA4335" d="M12 4.8c1.7 0 3.3.6 4.5 1.8l3.4-3.4A12 12 0 0 0 1.4 6.6l4 3.1C6.3 6.9 8.9 4.8 12 4.8z"/></svg>`,
};
const sinal = (n) => `<span class="sinal s${n}" aria-hidden="true"><b></b><b></b><b></b><b></b></span>`;
const chipDif = (d) => `<span class="chip-dif d${d}"><i aria-hidden="true"><b></b><b></b><b></b></i>${DIFICULDADE[d]}</span>`;

// Placa de Petri: cada ponto é uma questão, em espiral de filotaxia.
function placa({ dom, rev, erro, nova }, rotulo = "") {
  const total = dom + rev + nova;
  const raio = 78, c = raio / Math.sqrt(Math.max(total, 1)), rp = Math.min(6.4, c * 0.44);
  const ang = Math.PI * (3 - Math.sqrt(5));
  let pts = "";
  for (let i = 0; i < total; i++) {
    const r = c * Math.sqrt(i + 0.5), a = i * ang;
    let cls = "nova";
    if (i < dom) cls = "dom";
    else if (i < dom + rev) cls = i - dom < erro ? "erro" : "rev";
    pts += `<circle class="${cls}" cx="${(100 + r * Math.cos(a)).toFixed(1)}" cy="${(100 + r * Math.sin(a)).toFixed(1)}" r="${rp.toFixed(2)}"/>`;
  }
  const aria = `${rotulo ? rotulo + ": " : ""}${dom} dominadas, ${rev} em revisão, ${nova} novas`;
  return `<svg class="placa" viewBox="0 0 200 200" role="img" aria-label="${esc(aria)}"><circle class="aro" cx="100" cy="100" r="97" stroke-width="3"/><circle class="aro2" cx="100" cy="100" r="89" stroke-width="1.5"/>${pts}</svg>`;
}

function figuraHTML(q) {
  const f = q.imagem && S.figuras[q.imagem];
  if (!f) return "";
  const svg = f.svg.replace("<svg ", `<svg aria-label="${esc(f.alt)}" `);
  return `<figure class="figura" data-acao="ampliar" data-fig="${esc(q.imagem)}" role="button" tabindex="0" aria-label="Ampliar figura">${svg}<figcaption><span class="so-mob">Toque</span><span class="so-desk">Clique</span> para ampliar</figcaption></figure>`;
}

function ampliar(nome) {
  const f = S.figuras[nome];
  if (!f) return;
  const veu = document.createElement("div");
  veu.className = "veu zoom";
  veu.setAttribute("data-acao", "fechar-zoom");
  veu.innerHTML = `<div class="figura-grande" role="dialog" aria-modal="true" aria-label="Figura ampliada">${f.svg.replace("<svg ", `<svg aria-label="${esc(f.alt)}" `)}<button class="btn btn-sec btn-largo" data-acao="fechar-zoom">Fechar</button></div>`;
  document.body.appendChild(veu);
  veu.querySelector("button").focus();
}

function quando(ts) {
  const d = new Date(ts), hoje = new Date();
  const hm = d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
  const dia = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  const diff = Math.round((dia(hoje) - dia(d)) / 86400000);
  if (diff === 0) return `Hoje, ${hm}`;
  if (diff === 1) return `Ontem, ${hm}`;
  return `${d.toLocaleDateString("pt-BR", { day: "numeric", month: "numeric" })}, ${hm}`;
}

function aviso(msg) {
  document.querySelector(".aviso")?.remove();
  const el = document.createElement("div");
  el.className = "aviso"; el.setAttribute("role", "status"); el.textContent = msg;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 5000);
}

function gravar(promessa) {
  promessa.catch((e) => {
    console.error(e);
    aviso(e?.code === "permission-denied" ? "Sua conta não tem permissão para salvar o progresso." : "Não foi possível salvar agora. Tente de novo em instantes.");
  });
}

function primeiroNome() { return (S.user?.nome || "").split(" ")[0]; }

function topbar() {
  const inicial = esc((S.user?.nome || S.user?.email || "?").trim()[0]?.toUpperCase() || "?");
  const foto = S.user?.foto ? `<img src="${esc(S.user.foto)}" alt="" referrerpolicy="no-referrer">` : inicial;
  return `<header class="topbar">
    <button class="marca" data-acao="inicio" aria-label="Lâmina, ir para o início">${LOGO}Lâmina</button>
    <button class="avatar" data-acao="menu" aria-label="Conta" aria-expanded="${S.menu}">${foto}</button>
    ${S.menu ? `<div class="menu-conta" role="menu"><strong>${esc(S.user?.nome || "Conta")}</strong><small>${esc(S.user?.email || "")}</small><button class="btn btn-sec" data-acao="sair">Sair da conta</button></div>` : ""}
  </header>`;
}

// ------------------------------------------------------------ telas de acesso
function telaPorta(conteudo) {
  $app.innerHTML = `<main class="porta"><div class="porta-cartao vermes">${placa({ dom: 9, rev: 7, erro: 2, nova: 14 })}${conteudo}</div></main>`;
}

function renderLogin(erro) {
  telaPorta(`<h1>Lâmina</h1><p>Testes de Biologia que trazem de volta as questões que você errou, até você dominar cada uma.</p>
    <button class="btn btn-primario" data-acao="entrar">${ICON.google}Entrar com Google</button>
    ${erro ? `<p class="erro-msg" role="alert">${esc(erro)}</p>` : ""}`);
}

function renderSemAcesso() {
  telaPorta(`<h1>Sem acesso</h1><p>A conta <span class="conta">${esc(S.user?.email)}</span> não tem permissão para usar este app. Entre com a conta cadastrada.</p>
    <button class="btn btn-primario" data-acao="trocar">${ICON.google}Entrar com outra conta</button>`);
}

function renderFalha(msg) {
  telaPorta(`<h1>Algo falhou</h1><p>${esc(msg)}</p><button class="btn btn-primario" data-acao="recarregar">Tentar de novo</button>`);
}

// ------------------------------------------------------------ início
function saudacao() {
  const h = new Date().getHours();
  const base = h < 5 ? "Boa noite" : h < 12 ? "Bom dia" : h < 18 ? "Boa tarde" : "Boa noite";
  const nome = primeiroNome();
  return nome ? `${base}, ${esc(nome)}.` : `${base}.`;
}

function renderInicio() {
  S.view = "inicio";
  const prog = S.dados.prog;
  const m = S.materia || (S.materia = lerMateria());
  const banco = bancoDa(m), assuntos = assuntosDa(m);
  const geral = contar(banco, prog);
  const vistas = geral.total - geral.nova;
  const sub = geral.dom > 0
    ? `Você já domina ${geral.dom} de ${geral.total} questões.`
    : vistas > 0 ? "As questões que você erra voltam primeiro nos próximos testes." : "Escolha um assunto para fazer o primeiro teste.";

  const cards = assuntos.map((a) => {
    const c = contar(S.banco, prog, a.id);
    return `<article class="assunto ${a.id}">
      ${placa(c, a.nome)}
      <h2>${esc(a.nome)}</h2>
      <div class="legenda">
        <span><i class="l-dom"></i>${c.dom} dominada${c.dom === 1 ? "" : "s"}</span>
        <span><i class="l-rev"></i>${c.rev} em revisão</span>
        <span><i class="l-nova"></i>${c.nova} nova${c.nova === 1 ? "" : "s"}</span>
      </div>
      <div class="acoes">
        <span class="pendentes">${c.erro ? `${ICON.anel}${c.erro} erro${c.erro === 1 ? "" : "s"} para revisar` : ""}</span>
        <button class="btn btn-tema" data-acao="novo-teste" data-escopo="${a.id}">Fazer teste</button>
      </div>
    </article>`;
  }).join("");

  const sessao = lerSessao();
  const continuar = sessao ? `<div class="historico"><h3>Teste em andamento</h3><p class="vazio">${esc(nomeEscopo(sessao.escopo))}, questão ${Math.min(sessao.i + 1, TAMANHO_TESTE)} de ${sessao.itens.length}.</p><button class="btn btn-primario btn-largo" style="margin-top:12px" data-acao="continuar">Continuar teste</button></div>` : "";

  const hist = (S.dados.hist || []).slice(0, 5);
  const historico = `<div class="historico"><h3>Últimos testes</h3>${hist.length
    ? `<ul>${hist.map((h) => `<li><span>${esc(nomeEscopo(h.escopo))}</span><b>${h.acertos}<em>/${h.total}</em></b><small>${quando(h.fim)}</small></li>`).join("")}</ul>`
    : `<p class="vazio">Os resultados aparecem aqui depois do primeiro teste.</p>`}</div>`;

  const dif = desempenhoPorDificuldade(banco, prog);
  const temDif = dif[1].n + dif[2].n + dif[3].n > 0;
  const desempenho = temDif ? `<div class="historico"><h3>Acertos por dificuldade</h3><div class="dif-barras">${[1, 2, 3].map((d) => {
    const p = dif[d].n ? Math.round((100 * dif[d].ok) / dif[d].n) : null;
    return `<div class="dif-barra"><span>${DIFICULDADE[d]}s</span>${p === null ? `<small>sem respostas</small>` : `<b>${p}%</b>`}<span class="trilho"><i style="width:${p || 0}%"></i></span></div>`;
  }).join("")}</div></div>` : "";

  const acompanha = S.outros.length ? `<div class="historico acompanha"><h3>Acompanhamento</h3><ul>${S.outros.map((o) => {
    const c = contar(S.banco, o.prog || {});
    const u = (o.hist || [])[0];
    return `<li><span>${esc(o.nome || o.email)}</span><b>${c.dom}<em>/${c.total}</em></b><small>${o.testes || 0} teste${o.testes === 1 ? "" : "s"}${u ? `. Último: ${esc(nomeEscopo(u.escopo))}, ${u.acertos}/${u.total}, ${quando(u.fim).toLowerCase()}` : ""}</small></li>`;
  }).join("")}</ul></div>` : "";

  const erros = geral.erro;
  const abas = varias() ? `<nav class="materias" role="tablist" aria-label="Matérias">${S.materias.map((x) => `<button role="tab" aria-selected="${x.id === m}" data-acao="materia" data-m="${x.id}">${esc(x.nome)}</button>`).join("")}</nav>` : "";
  $app.innerHTML = `${topbar()}
  <main class="inicio">
    <section class="saudacao"><div><h1>${saudacao()}</h1><p>${sub}</p>${abas}</div></section>
    <section class="assuntos" aria-label="Assuntos">${cards}</section>
    <aside class="lateral">
      <div class="barra-misto">
        <button class="misto" data-acao="novo-teste" data-escopo="misto:${m}">
          <span class="trio" aria-hidden="true">${assuntos.map((a) => `<i style="background:var(--${a.id})"></i>`).join("")}</span>
          <span><strong>Teste misturado</strong><small>${TAMANHO_TESTE} questões de ${assuntos.length > 1 ? "todos os assuntos" : "revisão"}${varias() ? ` de ${esc(materia(m).nome)}` : ""}${erros ? `, começando pelos seus ${erros} erro${erros === 1 ? "" : "s"}` : ""}</small></span>
          <span class="seta"><span class="so-desk">Começar teste</span>${ICON.seta}</span>
        </button>
      </div>
      ${continuar}${historico}${desempenho}${acompanha}
    </aside>
  </main>`;
  window.scrollTo(0, 0);
}

// ------------------------------------------------------------ sessão de teste
const chaveSessao = () => `lamina-teste-${S.user?.uid}`;
function salvarSessao() {
  const t = S.teste;
  if (!t) return;
  const dados = { escopo: t.escopo, num: t.num, inicio: t.inicio, i: t.i, itens: t.itens.map(({ q, ...resto }) => ({ id: q.id, ...resto })) };
  try { localStorage.setItem(chaveSessao(), JSON.stringify(dados)); } catch {}
}
function lerSessao() {
  try {
    const d = JSON.parse(localStorage.getItem(chaveSessao()));
    if (!d || !d.itens?.every((it) => S.porId.has(it.id))) return null;
    if (d.itens.every((it) => it.nivel)) return null;
    return d;
  } catch { return null; }
}
function limparSessao() { try { localStorage.removeItem(chaveSessao()); } catch {} }

async function novoTeste(escopo) {
  S.materia = materiaDe(escopo) || S.materia;
  try { localStorage.setItem("lamina-materia", S.materia); } catch {}
  const num = await store.iniciarTeste(S.dados.testes);
  S.dados.testes = num;
  const qs = ehMisto(escopo)
    ? montarTeste(bancoDa(materiaDe(escopo)), S.dados.prog, "misto", num)
    : montarTeste(S.banco, S.dados.prog, escopo, num);
  S.teste = {
    escopo, num, inicio: Date.now(), i: 0,
    itens: qs.map((q) => ({ q, ordem: embaralhar([0, 1, 2, 3, 4]), escolha: null, nivel: null, revisao: !!S.dados.prog[q.id] })),
  };
  salvarSessao();
  renderQuestao();
}

function continuarTeste() {
  const d = lerSessao();
  if (!d) return renderInicio();
  S.teste = { ...d, itens: d.itens.map(({ id, ...r }) => ({ q: S.porId.get(id), ...r })) };
  const pendente = S.teste.itens.findIndex((it) => !it.nivel);
  S.teste.i = pendente === -1 ? S.teste.itens.length - 1 : pendente;
  renderQuestao();
}

// ------------------------------------------------------------ questão
function classeResultado(it) {
  if (!it.nivel) return "";
  if (!it.acertou) return "err";
  return it.nivel === 1 ? "chute" : "ok";
}

function opcoesHTML(it, respondida) {
  return it.ordem.map((orig, pos) => {
    const alt = it.q.alternativas[orig];
    const certa = orig === it.q.correta;
    const marcada = it.escolha === pos;
    if (!respondida) {
      return `<li><button class="opcao${marcada ? " marcada" : ""}" data-acao="escolher" data-pos="${pos}" aria-pressed="${marcada}"><span class="letra">${LETRAS[pos]}</span><span class="texto">${fmt(alt.texto)}</span></button></li>`;
    }
    let cls = "neutra", tag = "";
    if (certa && marcada) { cls = "certa"; tag = "Sua resposta, certa"; }
    else if (certa) { cls = "certa"; tag = "Resposta certa"; }
    else if (marcada) { cls = "errada"; tag = "Sua resposta"; }
    return `<li><div class="opcao respondida ${cls}"><span class="letra">${LETRAS[pos]}</span><span class="texto">${tag ? `<span class="tag">${tag}</span><br>` : ""}${fmt(alt.texto)}</span><p class="explica">${fmt(alt.explicacao)}</p></div></li>`;
  }).join("");
}

function vereditoHTML(it) {
  let tipo = "ok", titulo = "Acertou", icone = ICON.certo;
  if (!it.acertou) { tipo = "err"; titulo = "Resposta errada"; icone = ICON.errado; }
  else if (it.nivel === 1) { tipo = "chute"; titulo = "Acertou no chute"; }
  return `<div class="veredito ${tipo}" role="status"><span class="icone">${icone}</span><div><h2>${titulo}</h2><p>${esc(it.mensagem)}</p><span class="selo">${sinal(it.nivel)}${esc(nomeNivel(it.nivel))}</span></div></div>`;
}

function renderQuestao() {
  S.view = "questao";
  const t = S.teste, it = t.itens[t.i], q = it.q;
  const respondida = !!it.nivel;
  const ultima = t.i === t.itens.length - 1;
  const trilha = t.itens.map((x, k) => `<i class="${k === t.i && !respondida ? "atual" : classeResultado(x)}"></i>`).join("");
  const a = assunto(q.assunto);

  const seguranca = `<aside class="seguranca${it.escolha !== null ? " aberta" : ""}" aria-label="Segurança da resposta">
      <h3>Quão seguro você está?</h3>
      <p>${it.escolha === null ? "Escolha uma alternativa primeiro." : "Sua resposta é confirmada quando você escolhe."}</p>
      <div class="niveis">${NIVEIS.map((n) => `<button class="nivel" data-acao="confirmar" data-nivel="${n.v}" ${it.escolha === null ? "disabled" : ""}>${sinal(n.v)}<span>${n.nome}<small>${n.dica}</small></span></button>`).join("")}</div>
    </aside>`;

  const painel = `<aside class="painel">${vereditoHTML(it)}<div class="rodape-acao"><button class="btn btn-primario btn-largo" data-acao="proxima">${ultima ? "Ver resultado" : "Próxima questão"}</button></div></aside>`;

  $app.innerHTML = `<main class="quiz ${q.assunto}${respondida ? " com-rodape respondida-v" : ""}">
    <div class="quiz-topo">
      <button class="sair" data-acao="pedir-saida" aria-label="Sair do teste">${ICON.x}</button>
      <div class="trilha" aria-hidden="true">${trilha}</div>
      <span class="contador">${t.i + 1} de ${t.itens.length}</span>
    </div>
    <section>
      <div class="etiquetas"><span class="chip"><i></i>${esc(a?.nome)}</span>${it.revisao && !respondida ? `<span class="chip-rev">Revisão</span>` : ""}${respondida ? chipDif(q.dificuldade) : ""}</div>
      ${figuraHTML(q)}
      <p class="enunciado">${fmt(q.enunciado)}</p>
      <ul class="opcoes">${opcoesHTML(it, respondida)}</ul>
    </section>
    ${respondida ? painel : seguranca}
  </main>`;
  window.scrollTo(0, 0);
}

function escolher(pos) {
  const it = S.teste.itens[S.teste.i];
  if (it.nivel) return;
  it.escolha = pos;
  // Atualiza só o necessário para manter o painel deslizando.
  document.querySelectorAll(".opcao[data-pos]").forEach((b) => {
    const m = Number(b.dataset.pos) === pos;
    b.classList.toggle("marcada", m);
    b.setAttribute("aria-pressed", m);
  });
  const seg = document.querySelector(".seguranca");
  seg.classList.add("aberta");
  seg.querySelector("p").textContent = "Sua resposta é confirmada quando você escolhe.";
  seg.querySelectorAll("button").forEach((b) => (b.disabled = false));
  salvarSessao();
}

function confirmar(nivel) {
  const t = S.teste, it = t.itens[t.i];
  if (it.nivel || it.escolha === null) return;
  const q = it.q;
  it.nivel = nivel;
  it.acertou = it.ordem[it.escolha] === q.correta;
  const { reg, efeito, mensagem } = aplicarResposta(S.dados.prog[q.id], { acertou: it.acertou, nivel, dificuldade: q.dificuldade, numTeste: t.num });
  S.dados.prog[q.id] = reg;
  it.efeito = efeito; it.mensagem = mensagem;
  gravar(store.salvarResposta(q.id, reg));
  salvarSessao();
  renderQuestao();
}

function proxima() {
  const t = S.teste;
  if (t.i < t.itens.length - 1) { t.i += 1; salvarSessao(); renderQuestao(); }
  else concluir();
}

function concluir() {
  const t = S.teste;
  const resumo = {
    id: `${t.num}-${t.inicio}`, escopo: t.escopo, num: t.num, inicio: t.inicio, fim: Date.now(),
    total: t.itens.length,
    acertos: t.itens.filter((x) => x.acertou).length,
    itens: t.itens.map((x) => ({ q: x.q.id, ok: !!x.acertou, nv: x.nivel, d: x.q.dificuldade })),
  };
  gravar(store.concluirTeste(resumo, S.dados.hist));
  S.dados.hist = [resumo, ...(S.dados.hist || [])].slice(0, 40);
  S.ultimo = t;
  S.teste = null;
  limparSessao();
  renderResultado();
}

function pedirSaida() {
  const veu = document.createElement("div");
  veu.className = "veu";
  veu.innerHTML = `<div class="dialogo" role="dialog" aria-modal="true" aria-labelledby="t-sair"><h3 id="t-sair">Sair do teste?</h3><p>As respostas que você já deu ficam salvas. Você pode continuar este teste depois pela tela inicial.</p><div class="botoes"><button class="btn btn-sec btn-largo" data-acao="fechar-dialogo">Continuar teste</button><button class="btn btn-primario btn-largo" data-acao="sair-teste">Sair</button></div></div>`;
  document.body.appendChild(veu);
  veu.querySelector("button").focus();
}

// ------------------------------------------------------------ resultado
function renderResultado() {
  S.view = "resultado";
  const t = S.ultimo, itens = t.itens;
  const n = (f) => itens.filter(f).length;
  const seguros = n((x) => x.acertou && x.nivel >= 3);
  const duvida = n((x) => x.acertou && x.nivel === 2);
  const chute = n((x) => x.acertou && x.nivel === 1);
  const erros = n((x) => !x.acertou);
  const acertos = seguros + duvida + chute;
  const dominou = n((x) => x.efeito === "domina");
  const fita = itens.map((x) => `<i class="${!x.acertou ? "err" : x.nivel === 1 ? "chute" : x.nivel === 2 ? "duv" : "ok"}"></i>`).join("");
  const listra = (cor, claro) => `repeating-linear-gradient(135deg,var(${cor}) 0 4px,color-mix(in srgb,var(${cor}) ${claro}%,var(--surface)) 4px 8px)`;

  const porDif = [1, 2, 3].map((d) => {
    const g = itens.filter((x) => x.q.dificuldade === d);
    return g.length ? `<div><small>${DIFICULDADE[d]}s</small><b>${g.filter((x) => x.acertou).length}<em>/${g.length}</em></b></div>` : "";
  }).join("");

  let evolucao;
  const titulo = dominou ? `+${dominou} dominada${dominou === 1 ? "" : "s"}` : "Seu progresso";
  if (ehMisto(t.escopo)) {
    evolucao = `<div class="evolucao misto-ev"><p><strong>${titulo}</strong>Situação de cada assunto depois deste teste.</p><div class="placas">${assuntosDa(materiaDe(t.escopo)).map((a) => `<span class="${a.id}">${placa(contar(S.banco, S.dados.prog, a.id), a.nome)}</span>`).join("")}</div></div>`;
  } else {
    const c = contar(S.banco, S.dados.prog, t.escopo);
    evolucao = `<div class="evolucao ${t.escopo}">${placa(c)}<p><strong>${titulo}</strong>${esc(assunto(t.escopo).nome)} agora tem ${c.dom} dominada${c.dom === 1 ? "" : "s"}, ${c.rev} em revisão e ${c.nova} nova${c.nova === 1 ? "" : "s"}.</p></div>`;
  }

  const rotulo = ehMisto(t.escopo) ? `${nomeEscopo(t.escopo)} concluído` : `Teste de ${assunto(t.escopo).nome} concluído`;
  $app.innerHTML = `${topbar()}
  <main class="resultado ${ehMisto(t.escopo) ? "" : t.escopo}">
    <p class="rotulo">${esc(rotulo)}</p>
    <p class="placar">${acertos}<span>/${itens.length}</span></p>
    <div class="fita" aria-label="Resultado questão a questão">${fita}</div>
    <div class="fita-leg"><span>1ª questão</span><span>${itens.length}ª</span></div>
    <ul class="balanco">
      <li><i class="amostra" style="background:var(--ok)"></i><span><strong>Acertou com segurança</strong><small>Avançam um estágio</small></span><span class="n">${seguros}</span></li>
      <li><i class="amostra" style="background:${listra("--ok", 45)}"></i><span><strong>Acertou na dúvida</strong><small>Continuam em revisão</small></span><span class="n">${duvida}</span></li>
      <li><i class="amostra" style="background:${listra("--eosina", 35)}"></i><span><strong>Acertou no chute</strong><small>Contam como erro</small></span><span class="n">${chute}</span></li>
      <li><i class="amostra" style="background:var(--err)"></i><span><strong>Errou</strong><small>Voltam no próximo teste</small></span><span class="n">${erros}</span></li>
    </ul>
    <div class="por-dif">${porDif}</div>
    ${evolucao}
    <div class="rodape-acao"><div class="botoes">
      <button class="btn btn-sec btn-largo" data-acao="ver-respostas">Ver respostas</button>
      <button class="btn btn-primario btn-largo" data-acao="novo-teste" data-escopo="${t.escopo}">Novo teste</button>
    </div></div>
  </main>`;
  window.scrollTo(0, 0);
}

function renderRevisao() {
  S.view = "revisao";
  const t = S.ultimo;
  $app.innerHTML = `${topbar()}
  <main class="revisao">
    <button class="voltar" data-acao="voltar-resultado">${ICON.voltar}Voltar ao resultado</button>
    <h1>Respostas do teste</h1>
    <p>${esc(nomeEscopo(t.escopo))}, com a explicação de cada alternativa.</p>
    ${t.itens.map((it, k) => `<article class="${it.q.assunto}">
      <div class="etiquetas"><span class="chip"><i></i>Questão ${k + 1}</span>${chipDif(it.q.dificuldade)}</div>
      <p class="resumo-resp">${sinal(it.nivel)}${esc(nomeNivel(it.nivel))}, ${it.acertou ? (it.nivel === 1 ? "acertou no chute" : "acertou") : "errou"}</p>
      ${figuraHTML(it.q)}
      <p class="enunciado">${fmt(it.q.enunciado)}</p>
      <ul class="opcoes">${opcoesHTML(it, true)}</ul>
    </article>`).join("")}
  </main>`;
  window.scrollTo(0, 0);
}

// ------------------------------------------------------------ eventos
document.addEventListener("click", async (ev) => {
  const el = ev.target.closest("[data-acao]");
  if (S.menu && !ev.target.closest(".menu-conta") && el?.dataset.acao !== "menu") { S.menu = false; rerender(); }
  if (!el || el.disabled) return;
  const acao = el.dataset.acao;
  try {
    switch (acao) {
      case "entrar": await store.entrar(); break;
      case "trocar": await store.sair(); await store.entrar(); break;
      case "sair": S.menu = false; await store.sair(); break;
      case "recarregar": location.reload(); break;
      case "menu": S.menu = !S.menu; rerender(); break;
      case "inicio": if (S.view !== "questao") renderInicio(); else pedirSaida(); break;
      case "novo-teste": el.disabled = true; await novoTeste(el.dataset.escopo); break;
      case "continuar": continuarTeste(); break;
      case "materia":
        S.materia = el.dataset.m;
        try { localStorage.setItem("lamina-materia", S.materia); } catch {}
        renderInicio(); break;
      case "escolher": escolher(Number(el.dataset.pos)); break;
      case "confirmar": confirmar(Number(el.dataset.nivel)); break;
      case "proxima": proxima(); break;
      case "pedir-saida": pedirSaida(); break;
      case "fechar-dialogo": el.closest(".veu").remove(); break;
      case "sair-teste": el.closest(".veu").remove(); S.teste = null; renderInicio(); break;
      case "ver-respostas": renderRevisao(); break;
      case "ampliar": ampliar(el.dataset.fig); break;
      case "fechar-zoom": if (ev.target === el || el.tagName === "BUTTON") el.closest(".veu")?.remove(); break;
      case "voltar-resultado": renderResultado(); break;
    }
  } catch (e) {
    console.error(e);
    if (acao === "entrar" || acao === "trocar") renderLogin(mensagemErroLogin(e));
    else aviso("Algo deu errado. Tente de novo.");
  }
});

document.addEventListener("keydown", (ev) => {
  if ((ev.key === "Enter" || ev.key === " ") && ev.target.matches?.(".figura")) { ev.preventDefault(); ampliar(ev.target.dataset.fig); }
  if (ev.key === "Escape") { document.querySelector(".veu")?.remove(); if (S.menu) { S.menu = false; rerender(); } }
});

function rerender() {
  ({ inicio: renderInicio, questao: renderQuestao, resultado: renderResultado, revisao: renderRevisao })[S.view]?.();
}

function mensagemErroLogin(e) {
  if (e?.code === "auth/unauthorized-domain") return "Este endereço não está autorizado no Firebase. Confira os domínios autorizados no Authentication.";
  if (e?.code === "auth/network-request-failed") return "Sem conexão. Verifique a internet e tente de novo.";
  return "Não foi possível entrar. Tente de novo.";
}

// ------------------------------------------------------------ início do app
async function carregarBanco() {
  const r = await fetch("data/banco.json", { cache: "no-cache" });
  const b = await r.json();
  S.materias = b.materias || [{ id: "bio", nome: b.materia || "Biologia" }];
  S.assuntos = b.assuntos.map((a) => ({ materia: S.materias[0].id, ...a }));
  S.banco = b.questoes;
  S.porId = new Map(b.questoes.map((q) => [q.id, q]));
  const nomes = [...new Set(b.questoes.map((q) => q.imagem).filter(Boolean))];
  await Promise.all(nomes.map(async (n) => {
    try {
      const svg = await (await fetch(`img/${n}.svg`)).text();
      S.figuras[n] = { svg: svg.replace(/<\?xml[^>]*>/, ""), alt: b.figuras?.[n] || "Figura da questão" };
    } catch { /* sem a figura, a questão aparece só com o texto */ }
  }));
}

async function aoMudarUsuario(user) {
  S.user = user;
  S.menu = false;
  if (!user) { S.dados = null; return renderLogin(store.erroLogin ? mensagemErroLogin(store.erroLogin) : ""); }
  try {
    S.dados = await store.carregar();
  } catch (e) {
    console.error(e);
    if (e?.code === "permission-denied") return renderSemAcesso();
    return renderFalha("Não foi possível carregar seu progresso. Verifique a conexão.");
  }
  renderInicio();
  store.outrosUsuarios().then((o) => { S.outros = o; if (S.view === "inicio") renderInicio(); });
}

(async function iniciar() {
  try {
    await carregarBanco();
    await store.iniciar(aoMudarUsuario);
  } catch (e) {
    console.error(e);
    renderFalha("Não foi possível abrir o app. Verifique a conexão e tente de novo.");
  }
})();

if ("serviceWorker" in navigator && location.protocol === "https:") {
  navigator.serviceWorker.register("sw.js").catch(() => {});
}
