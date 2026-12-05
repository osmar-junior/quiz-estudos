// Regras de estudo: estágios, espaçamento e montagem dos testes.
//
// Cada questão vista tem um registro:
//   s   estágio (0 = errou/chutou, 1 e 2 = em revisão, 3 = dominada)
//   d   número do teste a partir do qual ela volta a ser cobrada
//   ok, err, n   acertos, erros e tentativas
//   seg acertos seguros seguidos
//   c2  acertos seguros acumulados no estágio 2 (só pesa nas avançadas)
//   u   último nível de segurança marcado (1 a 4)
//   t   momento da última resposta
// Questão sem registro é "nova".

export const TAMANHO_TESTE = 15;
export const MAX_REVISAO = 9;
// Quantos testes depois a questão volta, por estágio.
export const INTERVALO = [1, 2, 4, 8];

export const NIVEIS = [
  { v: 4, nome: "Certeza", dica: "Sei que é essa" },
  { v: 3, nome: "Acho que sim", dica: "Quase certeza" },
  { v: 2, nome: "Na dúvida", dica: "Fiquei entre duas" },
  { v: 1, nome: "Chutei", dica: "Não sabia" },
];
export const nomeNivel = (v) => NIVEIS.find((n) => n.v === v)?.nome ?? "";

export const DIFICULDADE = { 1: "Básica", 2: "Intermediária", 3: "Avançada" };

export function estado(reg) {
  if (!reg) return "nova";
  if (reg.s === 3) return "dom";
  if (reg.s === 0) return "erro";
  return "rev";
}

function voltaEm(n) {
  return n === 1 ? "volta no próximo teste" : `volta daqui a ${n} testes`;
}

// Aplica uma resposta e devolve { reg, efeito, mensagem }.
export function aplicarResposta(regAnterior, { acertou, nivel, dificuldade, numTeste }) {
  const nova = !regAnterior;
  const r = nova ? { s: 0, ok: 0, err: 0, n: 0, seg: 0, c2: 0 } : { ...regAnterior };
  r.n += 1;
  if (acertou) r.ok += 1; else r.err += 1;
  r.u = nivel;
  r.t = Date.now();

  let efeito, mensagem;
  const sAntes = nova ? null : regAnterior.s;

  if (!acertou || nivel === 1) {
    r.s = 0; r.seg = 0; r.c2 = 0;
    efeito = "reinicia";
    if (acertou) mensagem = "Como foi chute, conta como erro e volta no próximo teste.";
    else if (nivel === 4) mensagem = "Você marcou com certeza, então é provável que dois conceitos estejam trocados. Esta questão volta no próximo teste.";
    else mensagem = "Esta questão volta no próximo teste.";
  } else if (nivel === 2) {
    r.seg = 0;
    if (nova) r.s = 1;
    efeito = "mantem";
    mensagem = `Como você marcou na dúvida, a questão continua em revisão e ${voltaEm(INTERVALO[r.s])}.`;
  } else {
    r.seg = (r.seg || 0) + 1;
    if (nova) {
      r.s = 2;
      efeito = "avanca";
    } else if (r.s === 2 && dificuldade === 3) {
      r.c2 = (r.c2 || 0) + 1;
      if (r.c2 >= 2) { r.s = 3; efeito = "domina"; }
      else efeito = "falta-um";
    } else {
      r.s = Math.min(3, r.s + 1);
      efeito = r.s === 3 && sAntes !== 3 ? "domina" : (sAntes === 3 ? "confirma" : "avanca");
    }
    if (efeito === "domina") mensagem = "Questão dominada. Ela só volta de vez em quando, para conferir.";
    else if (efeito === "confirma") mensagem = "Continua dominada.";
    else if (efeito === "falta-um") mensagem = "Questão avançada: mais um acerto seguro e ela fica dominada.";
    else mensagem = `Ela avança um estágio e ${voltaEm(INTERVALO[r.s])}.`;
  }

  // Avançada esperando o acerto extra volta mais cedo.
  const intervalo = efeito === "falta-um" ? 2 : INTERVALO[r.s];
  r.d = numTeste + intervalo;
  return { reg: r, efeito, mensagem };
}

// Embaralhamento com gerador opcional (permite testes reprodutíveis).
export function embaralhar(lista, rnd = Math.random) {
  const a = lista.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

// Monta um teste de 15 questões para o escopo ("misto" ou id do assunto).
export function montarTeste(banco, prog, escopo, numTeste, rnd = Math.random) {
  const pool = banco.filter((q) => escopo === "misto" || q.assunto === escopo);
  const vistas = pool.filter((q) => prog[q.id]);
  const novas = pool.filter((q) => !prog[q.id]);

  const devidas = embaralhar(vistas.filter((q) => prog[q.id].d <= numTeste), rnd).sort((a, b) => {
    const ra = prog[a.id], rb = prog[b.id];
    return ra.s - rb.s || ra.d - rb.d || b.dificuldade - a.dificuldade;
  });

  const limiteRevisao = novas.length ? MAX_REVISAO : TAMANHO_TESTE;
  const selecao = devidas.slice(0, limiteRevisao);

  // Novas entram das mais fáceis para as mais difíceis.
  const novasOrdenadas = embaralhar(novas, rnd).sort((a, b) => a.dificuldade - b.dificuldade);
  selecao.push(...novasOrdenadas.slice(0, TAMANHO_TESTE - selecao.length));

  if (selecao.length < TAMANHO_TESTE) {
    const ja = new Set(selecao.map((q) => q.id));
    const naoDevidas = embaralhar(vistas.filter((q) => prog[q.id].d > numTeste), rnd).sort((a, b) => {
      const ra = prog[a.id], rb = prog[b.id];
      return ra.s - rb.s || ra.d - rb.d;
    });
    for (const q of [...devidas, ...naoDevidas]) {
      if (selecao.length >= TAMANHO_TESTE) break;
      if (!ja.has(q.id)) { selecao.push(q); ja.add(q.id); }
    }
  }
  return embaralhar(selecao, rnd);
}

// Contagens para as placas e legendas.
export function contar(banco, prog, assunto) {
  const c = { dom: 0, rev: 0, erro: 0, nova: 0, total: 0 };
  for (const q of banco) {
    if (assunto && q.assunto !== assunto) continue;
    c.total++;
    const e = estado(prog[q.id]);
    if (e === "dom") c.dom++;
    else if (e === "nova") c.nova++;
    else { c.rev++; if (e === "erro") c.erro++; }
  }
  return c;
}

// Percentual de acerto por dificuldade, considerando todas as tentativas.
export function desempenhoPorDificuldade(banco, prog) {
  const r = { 1: { ok: 0, n: 0 }, 2: { ok: 0, n: 0 }, 3: { ok: 0, n: 0 } };
  for (const q of banco) {
    const reg = prog[q.id];
    if (!reg) continue;
    r[q.dificuldade].ok += reg.ok;
    r[q.dificuldade].n += reg.n;
  }
  return r;
}
