/* Gera o conteúdo da área SEDF (banco de questões e apostilas) a partir dos Markdown das duas apostilas.

   npm i katex marked
   SEDF_CHAVE=<base64 de 32 bytes> node ferramentas/sedf_build.mjs ORIGEM SAIDA

   - ORIGEM: pasta com apostila/fontes, apostila-demais-disciplinas/fontes e app-sedf/textos (não fica neste repositório).
   - SAIDA: recebe banco.bin, mat.bin e demais.bin, compactados (gzip) e cifrados (AES-256-GCM, 12 bytes de IV na frente).
   - A chave está em public.sedf_acesso no banco da Mentoria, e só o dono da área consegue ler. Nunca grave a chave no repositório.
   - Com SEDF_TESTE=1 grava também os JSON abertos em SAIDA (só para conferir; não publique).

   Toda resposta é conferida com o gabarito da banca. Se algo não bater, o script para com erro. */
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
const req = createRequire(path.join(process.cwd(), 'x.js'));
const katex = req('katex'), { marked } = req('marked');

const [origem, saida] = process.argv.slice(2);
if (!origem || !saida) { console.error('uso: node sedf_build.mjs ORIGEM SAIDA'); process.exit(1); }
const ler = p => fs.readFileSync(path.join(origem, p), 'utf8');
const trocas = JSON.parse(ler('app-sedf/textos/trocas.json'));
const trocasUsadas = new Set();

/* Os gabaritos, as tabelas de incidência e as figuras já existem nos build.mjs dos PDFs: aproveita o trecho de definições de cada um. */
function definicoes(arq, ate, nomes) {
  const s = ler(arq);
  const fim = s.indexOf(ate);
  if (fim < 0) throw Error(`não achei "${ate}" em ${arq}`);
  const corpo = s.slice(0, fim).replace(/^import .*$/gm, '').replace(/fs\.readFileSync\('(\w+\.json)'\)/g, "LER('$1')");
  return new Function('katex', 'LER', 'console', `${corpo};return {${nomes}}`)(
    katex, f => ler(path.join(path.dirname(arq), f)), { log() {} });
}

/* ---------- texto ---------- */
const tex = (m, bloco) => katex.renderToString(bloco ? m : m.replace(/\\frac/g, '\\dfrac'), { output: 'mathml', displayMode: bloco, throwOnError: true })
  .replace(/^<span class="katex(?:-display)?">(?:<span class="katex">)?/, '').replace(/(<\/span>)+$/, '')
  .replace(/<annotation[\s\S]*?<\/annotation>/, '').replace(/<\/?semantics>/g, '').replace(' xmlns="http://www.w3.org/1998/Math/MathML"', '')
  /* espaço em volta de sen, cos, log...: o navegador não põe sozinho */
  .replace(/<mi(?: mathvariant="normal")?>([a-zA-Zç]{2,})<\/mi>/g, '<mspace width=".14em"/><mi>$1</mi>').replace(/<mo>\u2061<\/mo>/g, '<mspace width=".14em"/>')
  .replace(/<(msup|msub|msubsup|munder)><mspace width="[^"]+"\/>/g, '<mspace width=".14em"/><$1>')
  /* barras de determinante: a fonte não estica o traço, então viram borda da tabela */
  .replace(/<mo [^>]*>[∣|]<\/mo>(<mtable)([^>]*>(?:(?!<\/?mtable)[\s\S])*<\/mtable>)<mo [^>]*>[∣|]<\/mo>/g,
    (_, a, b) => `<mspace width=".15em"/>${a} style="border-left:1.4px solid;border-right:1.4px solid;padding:0 .25em"${b}<mspace width=".15em"/>`);
/* As fórmulas saem antes do Markdown e voltam depois, para o Markdown não mexer nelas. */
function comFormulas(s, usa, f) {
  if (!usa) return f(s);
  const st = [];
  const g = (m, b) => { st.push(b ? m.split(/\\qquad/).map(x => `<div class="fm">${tex(x.trim(), true)}</div>`).join('') : tex(m, false)); return `@@${st.length - 1}@@`; };
  s = s.replace(/\$\$([\s\S]+?)\$\$/g, (_, m) => g(m, true)).replace(/\$([^$\n]+?)\$/g, (_, m) => g(m, false));
  return f(s).replace(/<p>@@(\d+)@@<\/p>/g, (_, i) => st[i]).replace(/@@(\d+)@@([.,;:]+)/g, (_, i, p) => `<span style="white-space:nowrap">${st[i]}${p}</span>`)
    .replace(/@@(\d+)@@/g, (_, i) => st[i]);
}
const semTags = h => h.replace(/<[^>]+>/g, '');
const idTexto = t => 'i-' + crypto.createHash('sha1').update(t).digest('hex').slice(0, 10);

const banco = [], listas = {}, sims = [];
const porId = new Map();
function questao(q) {
  if (porId.has(q.i)) throw Error('questão repetida: ' + q.i);
  porId.set(q.i, q); banco.push(q); return q.i;
}
const pad = n => String(n).padStart(2, '0');

/* Caixa "Pratique no banco de questões", no mesmo formato das apostilas do PAS. */
function caixa(id, sim) {
  const L = listas[id], qs = L.ids.map(i => porId.get(i));
  const n = qs.length, itens = `${n} ${n === 1 ? 'questão' : 'questões'}`;
  if (sim) return `<div class="box bq" data-sim="${sim}"><b class="t">SIMULADO NO APP</b><p><strong>${L.nome}</strong>: ${itens}, com relógio e folha de respostas. O gabarito comentado aparece quando você entregar.</p><button class="bq-go">Começar o simulado</button></div>`;
  const g = new Map();
  qs.forEach(q => { const k = q.y || q.f || 'Inéditas'; if (!g.has(k)) g.set(k, []); g.get(k).push(q); });
  let k = 0;
  /* SEDF da mais nova para a mais antiga, depois outros cargos da SEDF, outros concursos e, por fim, as inéditas */
  const ordem = y => typeof y === 'number' ? y + 1e4 : y === 'Inéditas' ? -1 : +y.slice(-4) + (y.startsWith('SEDF') ? 5e3 : 0);
  const linhas = [...g].sort((a, b) => ordem(b[0]) - ordem(a[0]))
    .map(([y, l]) => `<div class="bq-r${l[0].f ? ' fora' : ''}" data-y="${y}"><b>${y}</b><span>${l.map(q => `<i data-q="${q.i}">${q.n || ++k}</i>`).join('')}</span></div>`).join('');
  const txt = g.has('Inéditas') && g.size === 1 ? 'Itens inéditos, no estilo da banca' : qs.every(q => q.f?.startsWith('SEDF')) ? 'Itens das provas da SEDF para outros cargos de professor'
    : qs.every(q => q.f && !q.f.startsWith('SEDF')) ? 'Itens de outros concursos da Quadrix' : qs.some(q => q.f) ? 'Itens das provas da SEDF e de outras provas da Quadrix' : 'Itens das provas da Quadrix para a SEDF';
  return `<div class="box bq" data-s="${id}"><b class="t">PRATIQUE NO BANCO DE QUESTÕES</b><p>${txt} sobre <strong>${L.nome}</strong> (${itens}). Toque num número para resolver.</p>${linhas}<button class="bq-go">Resolver ${n === 1 ? 'esta questão' : `as ${n} questões`}</button></div>`;
}

/* Provas em que só o gabarito preliminar foi encontrado. */
const PRELIMINAR = ['CRESS-PR 2025', 'SEDF Pedagogia 2025'];

/* Linhas "B|" que só apresentam a lista: não são texto-base das questões. */
const AVISO = /^(Nesta seção|Itens da SEDF e de outros|O SEI nunca caiu|\*\*Sigilo e acesso|\*\*20(18|21)\.\*\* Itens|\*\*2022 e 2025|\*\*Defasagem escolar)/;

/* Itens do simulado de Matemática que não dependem do texto do bloco anterior. */
const AVULSOS = ['Um polígono regular cujo', 'Em um grupo de 50', 'A elipse ', 'A equação $\\log_3', 'O sólido gerado', 'No desenvolvimento de',
  'Um produto que sobe', 'Um capital de 1.000', 'Se cada nota', 'Na BNCC, educação', 'Pedir que'];

/* Texto-base: "**2025 · 71 a 74.**" e "**Itens 44 a 48.**" valem só para esses itens; sem faixa, vale até o próximo. */
function faixas(b) {
  const r = [...b.matchAll(/(?:^\*\*\d{4} · |^(?:Os i|I)tens |\*\*Itens )(\d+)(?: (?:a|e) (\d+))?/g)];
  if (!r.length) return [{ de: 0, ate: 999, txt: b }];
  return r.map((m, k) => ({ de: +m[1], ate: +(m[2] || m[1]), txt: b.slice(m.index, r[k + 1]?.index).trim() }));
}
const baseDe = (F, n) => (F || []).find(f => n >= f.de && n <= f.ate)?.txt || '';

/* ---------- uma apostila ---------- */
function livro({ k, area, titulo, sub, pasta, D, usaTex, tabelas }) {
  const inl = s => comFormulas(s.trim(), usaTex, x => marked.parseInline(x));
  const blk = s => comFormulas(s, usaTex, x => marked.parse(x));
  const secoes = [];
  let parte = '', cap = null, ncap = -1, nl = 0;
  const reais = new Set(), textoSedf = {};
  const lista = (nome, ids, extra) => { const id = `${k}-${cap.n}-${++nl}`; listas[id] = { nome, ids, cap: cap.t, livro: k, ...extra }; return id; };
  const real = (y, n, g, st, com, base, hoje, bloco) => {
    if (D.key(y, n) !== g) throw Error(`gabarito ${y}/${n}: apostila ${g}, banca ${D.key(y, n)}`);
    reais.add(`${y}-${n}`);
    return questao({ i: `${y}-${n}`, a: area, l: k, y, n, tm: cap.t, b: bloco || '', s: inl(st), g, ...(hoje ? { h: hoje } : {}), c: comentario(com), ...(base ? { x: inl(base) } : {}) });
  };
  /* outras provas da Quadrix: "CRO-ES 2024 · 7" */
  const outra = (f, n, g, st, com, base, bloco) => {
    if (D.QX?.[f]?.[n] !== g) throw Error(`gabarito ${f}/${n}: apostila ${g}, banca ${D.QX?.[f]?.[n]}`);
    const pre = PRELIMINAR.includes(f) && !/preliminar/i.test(com) ? ' (Gabarito preliminar.)' : '';
    return questao({ i: `q-${f.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-')}-${n}`, a: area, l: k, y: 0, f, n, tm: cap.t, b: bloco || '', s: inl(st), g, c: comentario(com + pre), ...(base ? { x: inl(base) } : {}) });
  };
  const inedita = (g, st, com, base, bloco) => questao({ i: idTexto(st), a: area, l: k, y: 0, n: 0, tm: cap.t, b: bloco || '', s: inl(st), g, c: comentario(com), ...(base ? { x: inl(base) } : {}) });
  const comentario = c => { const f = []; c = c.replace(/%%SVG_(\w+)%%\s*/g, (_, z) => { f.push(`<div class="fig">${D.fig[z]}</div>`); return ''; }); return f.join('') + inl(c); };

  function capitulo(src) {
    const B = [], put = x => { B.push(x); return `\n\n<div>##${B.length - 1}##</div>\n\n`; };
    let s = src, resumo = '';
    s = s.replace(/^::: inc (.+)$/m, (_, t) => { resumo = inl(t); return ''; });
    /* Matemática: itens reais com :::base e :::item */
    s = s.replace(/^## Itens reais resolvidos\n([\s\S]*?)(?=^## |(?![\s\S]))/gm, (_, b) => {
      let F = null; const ids = [];
      for (const m of b.matchAll(/^:::(base|item)(.*)\n([\s\S]*?)\n:::$/gm)) {
        if (m[1] === 'base') { F = faixas(m[3].trim()); continue; }
        const [l, g] = m[2].split('|').map(x => x.trim()), [y, n] = l.split('·').map(Number), [q, r] = m[3].split('\n===\n');
        ids.push(real(y, n, g, q, r, baseDe(F, n)));
      }
      return put(caixa(lista(cap.t, ids)));
    });
    s = s.replace(/^## (?:Treino inédito|Mini treino legal)\n+(?=:::treino)/gm, '');
    s = s.replace(/^:::(\w+)(.*)\n([\s\S]*?)\n:::$/gm, (_, tp, a, b) => {
      a = a.trim();
      if (tp === 'nota' || tp === 'alerta') return put(`<div class="box ${tp === 'nota' ? 'dica' : 'pega'}"><b class="t">${tp === 'nota' ? 'ANOTE' : 'ATENÇÃO'}</b><h3>${inl(a)}</h3>${blk(b)}</div>`);
      if (tp === 'base') return put(`<div class="texto-base">${blk(b)}</div>`);
      if (!['provas', 'treino', 'sim'].includes(tp)) throw Error('bloco desconhecido: ' + tp);
      const nome = a.replace(/^(Questões das provas|Treino inédito|Treino): /, '').replace(/^Treino avançado: (.+)$/, '$1 (treino avançado)').replace(/^Treino de nível alto: (.+)$/, '$1 (nível alto)');
      const sim = tp === 'sim' || cap.t.startsWith('Simulado');
      let F = null; const ids = [];
      for (const x of b.split('\n')) {
        if (!x.trim()) continue;
        if (x.startsWith('B|')) { const t = x.slice(2).trim(), y = t.match(/^\*\*SEDF (\d{4})\.\*\*/); if (y) textoSedf[y[1]] = inl(t); F = /^\*\*[^*]+\*\*$/.test(t) || AVISO.test(t) ? null : faixas(t); continue; }
        const q = tp === 'provas' && x.match(/^([CE])\| ([A-Z].+? \d{4}) · (\d+) \| (.+?) \|\| (.+)$/);
        if (q) ids.push(outra(q[2], +q[3], q[1], q[4], q[5], F ? baseDe(F, +q[3]) : '', nome));
        else if (tp === 'provas') {
          let z = x.match(/^([CE])(>[CE])? (\d{4})-(\d+)\| (.+)$/), m;
          if (z) m = [z[1], z[2], +z[3], +z[4], '', z[5]];
          else { z = x.match(/^([CE])(>[CE])?\| (\d{4}) · (\d+) \| (.+?) \|\| (.+)$/); if (!z) throw Error('linha: ' + x); m = [z[1], z[2], +z[3], +z[4], z[5], z[6]]; }
          const st = D.TX[`${m[2]}-${m[3]}`] || m[4];
          if (!st) throw Error('sem enunciado: ' + x);
          ids.push(real(m[2], m[3], m[0], st, m[5], baseDe(F, m[3]), m[1]?.slice(1), nome));
        } else {
          const m = x.match(/^([CE])\| (.+?) \|\| (.+)$/); if (!m) throw Error('linha: ' + x);
          if (AVULSOS.some(p => m[2].startsWith(p))) F = null;
          ids.push(inedita(m[1], m[2], m[3], F ? F[0].txt : '', nome));
        }
      }
      if (sim) { const id = `ined-${k}`; lista(cap.t, ids); listas[id] = { nome: cap.t, ids, cap: cap.t, livro: k }; sims.push({ id, nome: cap.t, min: k === 'mat' ? 75 : 105, ids, tipo: 'inedito' }); return put(caixa(id, id)); }
      return put(caixa(lista(nome || cap.t, ids)));
    });
    for (const [n, v] of Object.entries(tabelas)) s = s.replace(`%%${n}%%`, () => put(v));
    let o = blk(s);
    for (let z = 0; z < 3; z++) o = o.replace(/<div>##(\d+)##<\/div>/g, (_, i) => B[i]);
    const sobra = o.replace(/%%(NREAL|NSED|NQX|NIN|NOLD)%%/g, '').match(/.{0,40}(@@|##\d|%%).{0,30}/s);
    if (sobra) throw Error('sobrou marcador em ' + cap.t + ': ' + sobra[0]);
    return `<div class="cap-topo"><span class="num">CAPÍTULO ${pad(cap.n)}</span><h1 style="padding-right:34px">${cap.h}</h1><p>${(resumo || parte).replace(/ \| /g, ' · ')}</p><div class="quad"><i style="background:#EFE61F"></i><i style="background:#1BA65E"></i><i style="background:#5DC5E2"></i><i style="background:#E72F77"></i></div></div>` + o;
  }

  for (const f of fs.readdirSync(path.join(origem, pasta, 'c')).filter(x => x.endsWith('.md')).sort()) {
    let s = f === '00.md' ? ler(`app-sedf/textos/${k}-00.md`) : ler(`${pasta}/c/${f}`);
    trocas.forEach(([arq, de, para], i) => { if (arq === `${k}/${f}`) { if (!s.includes(de)) throw Error('troca não encontrada: ' + de); s = s.replace(de, para); trocasUsadas.add(i); } });
    for (const p of s.split(/^(?=#!? )/m)) {
      if (!p.trim()) continue;
      const m = p.match(/^(#!?) (.+)\n?([\s\S]*)$/);
      if (!m) throw Error('texto antes do título em ' + f);
      if (m[1] === '#!') { parte = m[2].split('|').map(x => x.trim()).join(' · '); if (m[3].trim()) throw Error('texto depois da parte em ' + f); continue; }
      const h = inl(m[2]); cap = { t: semTags(h), h, n: ++ncap }; nl = 0;
      secoes.push(`<section class="cap" data-t="${cap.t.replace(/"/g, '&quot;')}">${capitulo(m[3])}</section>`);
    }
  }
  /* Português: o resumo do texto da prova só aparece no primeiro capítulo; aqui ele acompanha todos os itens daquele texto (o 10 de 2021 usa um ofício) */
  banco.forEach(q => { if (q.l === k && q.y && !q.x && q.tm.startsWith('Português') && textoSedf[q.y] && q.i !== '2021-10') q.x = textoSedf[q.y]; });
  const meus = banco.filter(q => q.l === k), nr = meus.filter(q => q.y).length, nq = meus.filter(q => q.f).length, ns = meus.filter(q => q.f?.startsWith('SEDF')).length;
  const html = secoes.join('').replace(/%%NREAL%%/g, nr).replace(/%%NSED%%/g, ns).replace(/%%NQX%%/g, nq - ns).replace(/%%NIN%%/g, meus.length - nr - nq).replace(/%%NOLD%%/g, meus.filter(q => q.h && q.h !== q.g).length)
    .replace(/\s*\n\s*/g, ' ').replace(/>\s+<(?=\/?(?:div|p|h\d|ul|ol|li|table|t[rdh]|thead|tbody|section))/g, '><');
  return { k, t: titulo, a: sub, html, reais };
}

/* ---------- monta tudo ---------- */
const DM = definicoes('apostila/fontes/build.mjs', 'const md=', 'K,key,TAB,CE,GABS,fig');
const DD = definicoes('apostila-demais-disciplinas/fontes/build.mjs', 'const md=', 'K,key,TAB,CE,TX,QX');
const limpa = t => t.replace(/ class="h"/g, ' class="n"');
const mat = livro({ k: 'mat', area: 'Matemática', titulo: 'Matemática', sub: 'No estilo Quadrix', pasta: 'apostila/fontes', usaTex: true,
  D: DM, tabelas: { TABELA: limpa(DM.TAB), CE: DM.CE, GABS: DM.GABS } });
/* itens que não entraram: precisam ser só os anulados pela banca */
const fora = {}, dem = 'apostila-demais-disciplinas/fontes';
const FAIXA = { 2018: [[1, 68]], 2021: [[1, 60], [91, 100]], 2022: [[1, 70]], 2025: [[1, 70]] };
const usadosDem = new Set();
for (const f of fs.readdirSync(path.join(origem, dem, 'c'))) for (const m of ler(`${dem}/c/${f}`).matchAll(/^[CE](?:>[CE])?(?: (\d{4})-(\d+)\||\| (\d{4}) · (\d+) \|)/gm)) usadosDem.add(`${m[1] || m[3]}-${m[2] || m[4]}`);
for (const [y, F] of Object.entries(FAIXA)) for (const [a, b] of F) for (let i = a; i <= b; i++) if (!usadosDem.has(`${y}-${i}`)) (fora[y] ??= []).push(i);
const demais = livro({ k: 'demais', area: 'Demais disciplinas', titulo: 'Demais disciplinas', sub: 'Tudo além da Matemática', pasta: dem, usaTex: false,
  D: { ...DD, fig: {} }, tabelas: { TABELA: limpa(DD.TAB), CE: DD.CE, FORA: Object.entries(fora).map(([y, a]) => `<b>${y}:</b> ${a.join(', ')}`).join('. ') } });
if (trocasUsadas.size !== trocas.length) throw Error('há trocas que não foram usadas');

/* provas reais como simulado */
const TIPO = { 2018: 'temporário', 2021: 'temporário', 2022: 'efetivo', 2025: 'temporário' }, TOTAL = { 2018: 100, 2021: 100, 2022: 120, 2025: 120 };
for (const y of [2025, 2022, 2021, 2018]) {
  const ids = banco.filter(q => q.y === y).sort((a, b) => a.n - b.n).map(q => q.i);
  sims.push({ id: 'prova-' + y, nome: `Prova de ${y}`, sub: `Professor ${TIPO[y]}`, min: 5 * Math.round(180 * ids.length / 120 / 5), ids, tipo: 'real', total: TOTAL[y] });
}
const capa = 'data:image/webp;base64,' + fs.readFileSync(path.join(origem, 'app-sedf/capa.webp')).toString('base64');
const B = { v: new Date().toISOString().slice(0, 10), prova: '2027-05-16', qs: banco, listas, sims };

fs.mkdirSync(saida, { recursive: true });
const chave = process.env.SEDF_CHAVE ? Buffer.from(process.env.SEDF_CHAVE, 'base64') : null;
if (chave && chave.length !== 32) throw Error('a chave precisa ter 32 bytes');
if (!chave && !process.env.SEDF_TESTE) throw Error('defina SEDF_CHAVE');
for (const [nome, obj] of Object.entries({ banco: B, mat: { k: mat.k, t: mat.t, a: mat.a, capa, html: mat.html }, demais: { k: demais.k, t: demais.t, a: demais.a, capa, html: demais.html } })) {
  const js = JSON.stringify(obj);
  if (process.env.SEDF_TESTE) fs.writeFileSync(path.join(saida, nome + '.json'), js);
  if (!chave) continue;
  const iv = crypto.randomBytes(12), c = crypto.createCipheriv('aes-256-gcm', chave, iv);
  const out = Buffer.concat([iv, c.update(zlib.gzipSync(js, { level: 9 })), c.final(), c.getAuthTag()]);
  fs.writeFileSync(path.join(saida, nome + '.bin'), out);
  console.log(nome + '.bin', out.length, 'bytes');
}
const conta = f => banco.filter(f).length;
console.log({ total: banco.length, reais: conta(q => q.y), outras: conta(q => q.f), ineditas: conta(q => !q.y && !q.f), mat: conta(q => q.l === 'mat'), demais: conta(q => q.l === 'demais'), listas: Object.keys(listas).length, fora });
console.log(sims.map(s => `${s.id}: ${s.ids.length}`).join(' | '));
