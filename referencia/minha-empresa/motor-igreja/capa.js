#!/usr/bin/env node
/**
 * capa.js — capa (thumbnail 1080x1920) do Reel da família `igreja`, DEPOIS do vídeo.
 *
 * A capa é um quadro real do próprio Reel (trabalho/video-limpo.mp4 = imagem já tratada, sem legenda) com o hook grande
 * por cima, Segoe UI Black, branco, uma palavra em âmbar. O texto vai para onde o rosto não está (acima ou abaixo da
 * cabeça, sempre dentro da zona segura da grade). Só escurece uma faixa suave atrás do texto, no mínimo que o contraste
 * medido exige. Nada de moldura, selo ou imagem gerada por IA.
 *
 * Uso (da raiz do projeto):
 *   node producao/video/igreja/capa.js fundos    <pasta da peça>
 *       capa/fundos.jpg: painel com 12 quadros candidatos (rosto visível, olhos abertos de preferência) + capa/fundos.json
 *   node producao/video/igreja/capa.js propostas <pasta da peça> --item fila/<item>.md --em <s>
 *       uma PRÉVIA por linha `capa_hook` do "### Texto de tela" do item: capa/propostas/opcao-N.png, capa/hooks.json e
 *       capa/propostas/grade.png. Nenhuma é entrega.
 *   node producao/video/igreja/capa.js final    <pasta da peça> --item fila/<item>.md --em <s> [--destaque <palavra>]
 *       exige `capa_hook` e `capa_hook_aprovado_por` no frontmatter do item (recusa sem eles); grava capa/capa.png,
 *       capa/grade.png e capa/registro.json (o que scripts/verificar-capa.js lê).
 *
 * Quem gera não aprova: o gerador nunca escreve no item. A aprovação do hook é humana (skill criar-capa).
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright-core');
const { regrasDoHook, ZONA, REGRAS, frontmatter } = require('../../../scripts/verificar-capa');

const RAIZ = path.resolve(__dirname, '..', '..', '..');
const W = 1080, H = 1920;
const ACENTO = '#FFC83D';
const FONTE_ARQ = 'C:\\Windows\\Fonts\\seguibl.ttf';   // Segoe UI Black, a mais pesada instalada (producao-video.md)
const FONTE_MAX = 190;
const ORIGEM_TXT = 'captação própria do cliente (culto 25/10/2026)';

const ff = (args) => execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', ...args], { stdio: ['ignore', 'pipe', 'pipe'] });
const ler = (arq) => JSON.parse(fs.readFileSync(arq, 'utf8'));
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');
const flag = (a, n) => { const i = a.indexOf(n); return i >= 0 ? a[i + 1] : undefined; };

// ---------- peça ----------

function peca(pasta) {
  const dir = path.resolve(pasta);
  const limpo = path.join(dir, 'trabalho', 'video-limpo.mp4');
  if (!fs.existsSync(dir) || !fs.existsSync(limpo)) throw new Error(`peça sem trabalho/video-limpo.mp4: ${pasta}. A capa vem depois do vídeo (compor.js).`);
  const reg = path.join(dir, 'registro');
  const planos = ler(path.join(reg, 'plano-cortes.json'));
  const corteArq = path.join(reg, 'corte.json');
  let primeira = null;
  if (fs.existsSync(corteArq)) { const c = ler(corteArq); primeira = c.blocos && c.blocos[0] && c.blocos[0].texto; }
  if (!primeira && planos.texto_falado) primeira = String(planos.texto_falado).split(/(?<=[.!?:])\s/)[0];
  return { dir, nome: path.basename(dir), limpo, planos, cliente: planos.cliente || 'igreja', primeira, capa: path.join(dir, 'capa'),
    trabalho: path.join(dir, 'trabalho'), data: planos.data };
}

const dataBr = (iso) => (iso ? iso.split('-').reverse().join('/') : '');

function py(args) {
  return execFileSync('python', [path.join(__dirname, 'capa-rostos.py'), ...args], { encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });
}

// ---------- item ----------

/** Linhas do `capa_hook` do "### Texto de tela": `- A: "hook" Motivo: ...`, `- B (recomendada): "hook" Motivo: ...`. */
function hooksDoItem(txt) {
  const todas = txt.replace(/\r\n/g, '\n').split('\n');
  const ini = todas.findIndex(l => /^###\s+Texto de tela\b/.test(l));
  const linhas = ini < 0 ? [] : todas.slice(ini);               // o frontmatter também tem `capa_hook:`; só vale a seção
  const i0 = linhas.findIndex(l => /^capa_hook\b/.test(l));
  if (i0 < 0) return { hooks: [], palavrasChave: [] };
  const hooks = [];
  for (let i = i0 + 1; i < linhas.length && /^\s*(-|\d+\.)\s/.test(linhas[i]); i++) {
    const m = /^\s*-\s*([A-Za-z0-9]+)\s*(\([^)]*\))?\s*:\s*["“](.+)["”](?=\s*(?:Motivo:|$))/.exec(linhas[i]) || /^\s*-\s*([A-Za-z0-9]+)\s*(\([^)]*\))?\s*:\s*["“](.+?)["”]/.exec(linhas[i]);
    if (m) { hooks.push({ letra: m[1], recomendada: /recomend/i.test(m[2] || ''), hook: m[3].trim() }); continue; }
    // lista numerada do voz: `1. "hook" (7 palavras). Motivo: ... Recomendada.` ou `2. hook com "aspas" dentro (6 palavras). ...`
    const n = /^\s*(\d+)\.\s*(.+?)\s*\(\d+\s+palavras?\)/.exec(linhas[i]);
    if (n) hooks.push({ letra: n[1], recomendada: /recomend/i.test(linhas[i]), hook: n[2].trim().replace(/^["“](.*)["”]$/, '$1') });
  }
  const j0 = linhas.findIndex(l => /^palavras_chave\b/.test(l));
  const palavrasChave = [];
  if (j0 >= 0) for (let i = j0 + 1; i < linhas.length && /^\s*-\s/.test(linhas[i]); i++) palavrasChave.push(linhas[i].replace(/^\s*-\s*/, '').replace(/\s*\(.*$/, '').trim());
  return { hooks, palavrasChave };
}

/** Destaque padrão de uma prévia: a primeira palavra do hook que o item já marcou como palavra-chave (sem inventar). */
function destaqueDe(hook, palavrasChave) {
  const chave = new Set(palavrasChave.map(norm));
  const w = hook.split(/\s+/).find(p => chave.has(norm(p)));
  return w ? w.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, '') : '';
}

// ---------- imagem ----------

function quadro(p, em, destino) {
  ff(['-ss', em.toFixed(3), '-i', p.limpo, '-frames:v', '1', '-vf', `scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H}`, '-y', destino]);
}

function rostoEm(p, em) {
  const r = JSON.parse(py(['rosto', p.limpo, String(em)])).rosto;
  if (!r) return null;
  // cabeça: da testa/cabelo (acima da caixa do detector) até o pescoço
  return { ...r, cabeca: { x: r.x - 0.25 * r.w, y: r.y - 0.5 * r.h, w: 1.5 * r.w, h: 1.7 * r.h } };
}

/** Região vertical do texto: acima ou abaixo da cabeça (a maior), dentro da zona segura. Sem rosto: terço central. */
function regiao(rosto) {
  if (!rosto) return { top: 600, alt: 720, lado: 'centro' };
  const c = rosto.cabeca;
  const acima = { top: ZONA.yMin, alt: Math.max(0, c.y - 24 - ZONA.yMin), lado: 'acima do rosto' };
  const abaixo = { top: c.y + c.h + 24, alt: Math.max(0, ZONA.yMax - (c.y + c.h + 24)), lado: 'abaixo do rosto' };
  const r = abaixo.alt >= acima.alt ? abaixo : acima;
  return { ...r, alt: Math.min(r.alt, 700) };
}

function html({ hook: hookReto, destaque, fundoArq, reg, tag, fonteB64 }) {
  // aspas tipográficas só na imagem (o registro guarda o texto exato do item). Aspas simples viram duplas: na Segoe UI
  // Black as simples ficam finas e soltas da palavra; as duplas têm peso para o corpo de 150 px.
  const hook = hookReto.replace(/(^|\s)['"]/g, '$1“').replace(/['"]/g, '”');
  const alvo = norm(destaque || '');
  const marca = (w) => {
    const m = w.match(/^([^\p{L}\p{N}]*)([\p{L}\p{N}].*?[\p{L}\p{N}]|[\p{L}\p{N}])([^\p{L}\p{N}]*)$/u);
    return m ? `${esc(m[1])}<span class="m">${esc(m[2])}</span>${esc(m[3])}` : esc(w);
  };
  const spans = hook.trim().split(/\s+/).map(w => (alvo && norm(w) === alvo ? `<span class="w ac">${marca(w)}</span>` : `<span class="w">${esc(w)}</span>`));
  // trecho entre aspas ('agora não') fica junto na mesma linha: a quebra não separa a citação
  const palavrasHook = hook.trim().split(/\s+/);
  const abre = (w) => /^["'“‘]/.test(w), fecha = (w) => /["'”’][^\p{L}\p{N}]*$/u.test(w);
  let palavras = '', grupo = null;
  const junta = (t) => { palavras += (palavras ? ' ' : '') + t; };
  palavrasHook.forEach((w, i) => {
    if (!grupo && abre(w) && !fecha(w)) grupo = [];
    if (grupo) { grupo.push(spans[i]); if (fecha(w)) { junta(`<span class="g">${grupo.join(' ')}</span>`); grupo = null; } }
    else junta(spans[i]);
  });
  if (grupo) junta(grupo.join(' '));
  return `<!doctype html><html><head><meta charset="utf-8"><style>
  @font-face{font-family:Capa;src:url(data:font/truetype;base64,${fonteB64}) format("truetype");font-weight:900}
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:${W}px;height:${H}px;background:#000;overflow:hidden}
  body{position:relative}
  #bg{position:absolute;inset:0;width:${W}px;height:${H}px}
  :root{--extra:0}
  /* escurecimento suave só atrás do texto; sobe em passos até o contraste medido chegar ao piso */
  #banda{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,0) ${reg.top - 150}px,rgba(0,0,0,var(--extra)) ${reg.top - 30}px,rgba(0,0,0,var(--extra)) ${reg.top + reg.alt + 30}px,rgba(0,0,0,0) ${reg.top + reg.alt + 150}px)}
  #caixa{position:absolute;left:${ZONA.xMin}px;width:${ZONA.xMax - ZONA.xMin}px;top:${reg.top}px;height:${reg.alt}px;display:flex;align-items:center;justify-content:center}
  #texto{width:100%;text-align:center;color:#fff;font-family:Capa;font-weight:900;line-height:1.06;letter-spacing:-0.02em;text-wrap:balance;
    text-shadow:0 4px 28px rgba(0,0,0,.5),0 2px 3px rgba(0,0,0,.55)}
  #texto .ac .m{color:${ACENTO}}
  #texto .g{white-space:nowrap}
  #tag{position:absolute;left:0;right:0;top:90px;text-align:center;color:#fff;font:700 34px/1 "Segoe UI",Arial;letter-spacing:.06em;text-shadow:0 2px 12px rgba(0,0,0,.9)}
  #tag b{color:#ff6b6b}
  </style></head><body>
  <img id="bg" src="${fundoArq}"><div id="banda"></div>
  <div id="caixa"><div id="texto">${palavras}</div></div>
  ${tag ? `<div id="tag">${tag}</div>` : ''}
  </body></html>`;
}

const AJUSTAR = `(() => {
  const t = document.getElementById('texto'), cx = document.getElementById('caixa');
  const linhas = () => new Set([...t.querySelectorAll('.w')].map(e => Math.round(e.getBoundingClientRect().top))).size;
  const cabeNaLargura = () => { const c = cx.getBoundingClientRect(); return [...t.querySelectorAll('.w')].every(e => { const r = e.getBoundingClientRect(); return r.left >= c.left - 1 && r.right <= c.right + 1; }); };
  const cabe = () => t.scrollHeight <= cx.clientHeight && linhas() <= 3 && cabeNaLargura();
  let lo = ${REGRAS.fonteMinPx}, hi = ${FONTE_MAX}, melhor = 0;
  while (hi - lo > 2) { const m = (lo + hi) >> 1; t.style.fontSize = m + 'px'; if (cabe()) { melhor = m; lo = m; } else hi = m; }
  if (!melhor) { t.style.fontSize = ${REGRAS.fonteMinPx} + 'px'; melhor = cabe() ? ${REGRAS.fonteMinPx} : 0; }
  const fonte = melhor || ${REGRAS.fonteMinPx};
  t.style.fontSize = fonte + 'px';
  return { cabe: melhor > 0, fonte_px: fonte, linhas: linhas(), palavras: [...t.querySelectorAll('.w')].map(e => {
    const r = e.getBoundingClientRect(); return { t: e.textContent, x: r.x, y: r.y, w: r.width, h: r.height, ac: e.classList.contains('ac') };
  }) };
})()`;

const lin = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
const lumHex = (hex) => { const n = parseInt(hex.slice(1), 16); return 0.2126 * lin((n >> 16) & 255) + 0.7152 * lin((n >> 8) & 255) + 0.0722 * lin(n & 255); };

/** Contraste do texto contra o PIOR pixel do fundo sob a caixa de cada palavra (percentil 98 da luminância). */
function contraste(pngSemTexto, palavras) {
  const raw = execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-i', pngSemTexto, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], { maxBuffer: 64 * 1024 * 1024 });
  const tab = new Float32Array(256).map((_, i) => lin(i));
  let minimo = Infinity;
  for (const w of palavras) {
    const x0 = Math.max(0, Math.floor(w.x)), x1 = Math.min(W, Math.ceil(w.x + w.w));
    const y0 = Math.max(0, Math.floor(w.y)), y1 = Math.min(H, Math.ceil(w.y + w.h));
    const hist = new Uint32Array(1001); let n = 0;
    for (let y = y0; y < y1; y += 2) for (let x = x0; x < x1; x += 2) {
      const i = (y * W + x) * 3;
      hist[Math.min(1000, Math.round((0.2126 * tab[raw[i]] + 0.7152 * tab[raw[i + 1]] + 0.0722 * tab[raw[i + 2]]) * 1000))]++; n++;
    }
    let acc = 0, Lclaro = 1; for (let b = 0; b <= 1000; b++) { acc += hist[b]; if (acc >= n * 0.98) { Lclaro = b / 1000; break; } }
    const Lt = w.ac ? lumHex(ACENTO) : 1;
    minimo = Math.min(minimo, (Math.max(Lt, Lclaro) + 0.05) / (Math.min(Lt, Lclaro) + 0.05));
  }
  return +minimo.toFixed(2);
}

async function renderizar(pg, dados, saidaPng, tmp) {
  const arq = path.join(tmp, `capa-${process.pid}-${Date.now()}.html`);
  fs.writeFileSync(arq, html(dados), 'utf8');
  await pg.goto(pathToFileURL(arq).href, { waitUntil: 'load' });
  await pg.evaluate(() => document.fonts.ready);
  const medida = await pg.evaluate(AJUSTAR);
  const semTexto = path.join(tmp, `capa-${process.pid}-sem-texto.png`);
  let extra = 0, ct = 0;
  await pg.evaluate(() => { document.getElementById('texto').style.visibility = 'hidden'; const t = document.getElementById('tag'); if (t) t.style.visibility = 'hidden'; });
  for (;;) {
    await pg.evaluate((e) => document.documentElement.style.setProperty('--extra', e), extra);
    await pg.screenshot({ path: semTexto, type: 'png' });
    ct = contraste(semTexto, medida.palavras);
    if (ct >= REGRAS.contrasteMin + 0.3 || extra >= 0.85) break;
    extra = +(extra + 0.08).toFixed(2);
  }
  await pg.evaluate(() => { document.getElementById('texto').style.visibility = 'visible'; const t = document.getElementById('tag'); if (t) t.style.visibility = 'visible'; });
  await pg.screenshot({ path: saidaPng, type: 'png' });
  fs.unlinkSync(semTexto); fs.unlinkSync(arq);
  const x0 = Math.min(...medida.palavras.map(w => w.x)), y0 = Math.min(...medida.palavras.map(w => w.y));
  const x1 = Math.max(...medida.palavras.map(w => w.x + w.w)), y1 = Math.max(...medida.palavras.map(w => w.y + w.h));
  return { cabe: medida.cabe, fonte_px: medida.fonte_px, linhas: medida.linhas, bbox_texto: { x: +x0.toFixed(1), y: +y0.toFixed(1), w: +(x1 - x0).toFixed(1), h: +(y1 - y0).toFixed(1) }, contraste_min: ct, escurecimento: extra };
}

const cobre = (bbox, c) => c && bbox.x < c.x + c.w && bbox.x + bbox.w > c.x && bbox.y < c.y + c.h && bbox.y + bbox.h > c.y;

async function abrirNavegador() {
  const nav = await chromium.launch({ channel: 'chrome', headless: true });
  const pg = await nav.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  return { nav, pg };
}

const fonteB64 = () => fs.readFileSync(FONTE_ARQ).toString('base64');

// ---------- modos ----------

function modoFundos(p) {
  fs.mkdirSync(p.capa, { recursive: true });
  const evitar = { flashes: p.planos.flashes || [], pb: p.planos.pb || [], fim: (p.planos.voz_duracao || p.planos.duracao) };
  const saida = JSON.parse(py(['fundos', p.limpo, p.capa, '12', JSON.stringify(evitar)]));
  console.log(`\n${saida.length} quadros candidatos em ${path.relative(RAIZ, p.capa)}/fundos.jpg (retângulo âmbar = rosto detectado). "olhos" é heurística: confira a olho.`);
  for (const c of saida) console.log(`  ${String(c.n).padStart(2)}  t=${c.t}s  rosto ${Math.round(c.rosto[2])}x${Math.round(c.rosto[3])} em (${Math.round(c.rosto[0])},${Math.round(c.rosto[1])})  olhos ${c.olhos}  nitidez ${c.nitidez}`);
  console.log('\nEscolha o instante e rode: propostas <peça> --item fila/<item>.md --em <s>');
}

function emDe(a, p) {
  const v = flag(a, '--em');
  if (v !== undefined) return parseFloat(v);
  const cfg = path.join(p.capa, 'config.json');
  if (fs.existsSync(cfg)) return ler(cfg).quadro_em_s;
  throw new Error('falta --em <s> (instante do quadro; veja capa/fundos.jpg)');
}

async function modoPropostas(p, a) {
  const itemArq = flag(a, '--item'); if (!itemArq) throw new Error('--item fila/<item>.md é obrigatório');
  const em = emDe(a, p);
  const txt = fs.readFileSync(path.resolve(RAIZ, itemArq), 'utf8');
  const { hooks, palavrasChave } = hooksDoItem(txt);
  if (!hooks.length) throw new Error('o item não tem linhas `capa_hook` com opções (- A: "…") no "### Texto de tela"');
  const dir = path.join(p.capa, 'propostas'); fs.mkdirSync(dir, { recursive: true });
  for (const f of fs.readdirSync(dir)) fs.unlinkSync(path.join(dir, f));
  fs.mkdirSync(p.trabalho, { recursive: true });
  const fundoArq = path.join(p.trabalho, 'capa-fundo.png'); quadro(p, em, fundoArq);
  const rosto = rostoEm(p, em), reg = regiao(rosto);
  console.log(rosto ? `rosto em (${Math.round(rosto.x)},${Math.round(rosto.y)}) ${Math.round(rosto.w)}x${Math.round(rosto.h)}; texto ${reg.lado}, y ${Math.round(reg.top)}–${Math.round(reg.top + reg.alt)}` : 'sem rosto detectado no quadro; texto no terço central');
  const { nav, pg } = await abrirNavegador();
  const b64 = fonteB64(), opcoes = [], arqs = [];
  try {
    for (let i = 0; i < hooks.length; i++) {
      const h = hooks[i], destaque = destaqueDe(h.hook, palavrasChave);
      const r = regrasDoHook(h.hook, { destaque, cliente: p.cliente, primeiraFala: p.primeira });
      const tag = `PRÉVIA ${h.letra} · não aprovada${r.falhas.length ? ' · <b>REPROVA NA RÉGUA</b>' : ''}`;
      const saida = path.join(dir, `opcao-${i + 1}.png`);
      const m = await renderizar(pg, { hook: h.hook, destaque, fundoArq: pathToFileURL(fundoArq).href, reg, tag, fonteB64: b64 }, saida, p.trabalho);
      arqs.push(saida);
      const cob = cobre(m.bbox_texto, rosto && rosto.cabeca);
      opcoes.push({ n: i + 1, letra: h.letra, recomendada_pelo_time: h.recomendada, hook: h.hook, destaque, primeira_fala: p.primeira, passa_regua: !r.falhas.length, regua_falhas: r.falhas, regua_avisos: r.avisos,
        fonte_px: m.fonte_px, linhas: m.linhas, cabe: m.cabe, contraste_min: m.contraste_min, escurecimento: m.escurecimento, cobre_rosto: !!cob, arquivo: path.relative(RAIZ, saida).replace(/\\/g, '/') });
      console.log(`  opção ${i + 1} (${h.letra}): "${h.hook}" · ${m.fonte_px}px, ${m.linhas} linha(s), contraste ${m.contraste_min}:1 (escurecimento ${m.escurecimento})${m.cabe ? '' : ' · NÃO CABE'}${cob ? ' · COBRE O ROSTO' : ''} · régua ${r.falhas.length ? 'REPROVA: ' + r.falhas.join(' | ') : 'ok'}`);
    }
  } finally { await nav.close(); }
  ff([...arqs.flatMap(f => ['-i', f]), '-filter_complex', arqs.map((_, i) => `[${i}:v]crop=${W}:1440:0:240,scale=300:400[g${i}]`).join(';') + ';' + arqs.map((_, i) => `[g${i}]`).join('') + `hstack=inputs=${arqs.length}`, '-frames:v', '1', '-y', path.join(dir, 'grade.png')]);
  fs.writeFileSync(path.join(p.capa, 'hooks.json'), JSON.stringify({ item: itemArq, quadro_em_s: em, origem: 'linhas capa_hook do "### Texto de tela" do item (time de copy); destaque = primeira palavra do hook que o item lista em palavras_chave', rosto, regiao_do_texto: reg, opcoes, gerado_em: new Date().toISOString() }, null, 2));
  fs.writeFileSync(path.join(p.capa, 'config.json'), JSON.stringify({ quadro_em_s: em, fundo: `quadro de trabalho/video-limpo.mp4 em ${em}s`, motivo: 'escolhido por quem rodou o comando; confira em fundos.jpg' }, null, 2));
  console.log(`\nprévias em ${path.relative(RAIZ, dir)} (grade.png = como aparecem no perfil). NENHUMA é entrega.`);
}

async function modoFinal(p, a) {
  const itemArq = flag(a, '--item'); if (!itemArq) throw new Error('--item fila/<item>.md é obrigatório');
  const itemAbs = path.resolve(RAIZ, itemArq);
  if (!fs.existsSync(itemAbs)) throw new Error(`item de fila não existe: ${itemArq}`);
  const fm = frontmatter(fs.readFileSync(itemAbs, 'utf8'));
  if (!fm.capa_hook || !fm.capa_hook_aprovado_por)
    throw new Error(`RECUSADO: o item ${itemArq} não tem \`capa_hook\` e \`capa_hook_aprovado_por\`. O hook precisa ser aprovado por um humano antes de virar imagem final (skill criar-capa).`);
  const bruto = fm.capa_hook;                                   // o que scripts/verificar-capa.js compara com o registro
  const hook = bruto.replace(/^"(.*)"$/, '$1');                 // aspas externas de YAML não vão para a imagem
  const destaqueFlag = flag(a, '--destaque');
  if (destaqueFlag && fm.capa_destaque && norm(destaqueFlag) !== norm(fm.capa_destaque))
    throw new Error(`RECUSADO: --destaque "${destaqueFlag}" difere de capa_destaque "${fm.capa_destaque}" do item. O destaque aprovado é o do item.`);
  const destaque = fm.capa_destaque || destaqueFlag || '';
  if (destaque && !fm.capa_destaque) console.warn(`aviso: o item não tem capa_destaque; o verificador vai reprovar até o item registrar "${destaque}" (o gerador não edita o item).`);
  const excecao = fm.capa_hook_excecao_tamanho || undefined;
  const r = regrasDoHook(hook, { destaque, cliente: p.cliente, primeiraFala: p.primeira, excecaoTamanho: excecao });
  if (r.falhas.length) throw new Error('RECUSADO: o hook aprovado não passa na régua de código: ' + r.falhas.join(' | '));

  const em = emDe(a, p);
  fs.mkdirSync(p.capa, { recursive: true }); fs.mkdirSync(p.trabalho, { recursive: true });
  const fundoArq = path.join(p.trabalho, 'capa-fundo.png'); quadro(p, em, fundoArq);
  const rosto = rostoEm(p, em), reg = regiao(rosto);
  const { nav, pg } = await abrirNavegador();
  const pngSaida = path.join(p.capa, 'capa.png');
  let m;
  try { m = await renderizar(pg, { hook, destaque, fundoArq: pathToFileURL(fundoArq).href, reg, tag: null, fonteB64: fonteB64() }, pngSaida, p.trabalho); }
  finally { await nav.close(); }
  if (!m.cabe) { fs.unlinkSync(pngSaida); throw new Error(`RECUSADO: o hook não cabe em 3 linhas de ${REGRAS.fonteMinPx} px ou mais na região livre (${reg.lado}, ${Math.round(reg.alt)} px de altura). Escolha outro instante (--em) ou outro hook.`); }
  const cob = cobre(m.bbox_texto, rosto && rosto.cabeca);
  if (cob && !a.includes('--aceitar-rosto-coberto')) { fs.unlinkSync(pngSaida); throw new Error('RECUSADO: o texto cobre o rosto neste quadro. Escolha outro instante (--em).'); }
  ff(['-i', pngSaida, '-vf', 'crop=1080:1440:0:240,scale=300:400', '-frames:v', '1', '-y', path.join(p.capa, 'grade.png')]);
  const registro = {
    cliente: p.cliente, peca: p.nome, gerado_em: new Date().toISOString(),
    hook: bruto, hook_exibido: hook, destaque: destaque || null, primeira_fala: p.primeira || null, fonte_numero: null,
    ...(excecao ? { excecao_tamanho: excecao } : {}),
    aprovado_por: fm.capa_hook_aprovado_por, proposto_por: 'time de copy (subagente voz)',
    quadro_em_s: em, fonte_px: m.fonte_px, linhas: m.linhas, bbox_texto: m.bbox_texto, contraste_min: m.contraste_min, escurecimento: m.escurecimento,
    rosto: rosto ? { x: +rosto.x.toFixed(1), y: +rosto.y.toFixed(1), w: +rosto.w.toFixed(1), h: +rosto.h.toFixed(1), score: +rosto.score.toFixed(3) } : null, texto_cobre_rosto: !!cob, texto_em: reg.lado,
    fundo: { fonte: 'captacao', tipo: 'captação própria do cliente', id: `video-limpo-${em}s`, t: em, autor: 'cliente (captação própria)', pagina: null,
      licenca: `${ORIGEM_TXT.replace('25/10/2026', dataBr(p.data) || '25/10/2026')}`, origem: `quadro de ${path.relative(RAIZ, p.limpo).replace(/\\/g, '/')} (imagem do próprio Reel, tratada, sem legenda); nada gerado por IA` },
    layout: { modelo: 'hook-sobre-captacao-igreja', zona_segura: ZONA, fonte: 'Segoe UI Black (seguibl.ttf)', acento: ACENTO, destaque_colorido: !!destaque },
  };
  fs.writeFileSync(path.join(p.capa, 'registro.json'), JSON.stringify(registro, null, 2));
  console.log(`\ncapa: ${path.relative(RAIZ, pngSaida)}  (${m.fonte_px}px, ${m.linhas} linha(s), contraste ${m.contraste_min}:1, texto ${reg.lado})\nhook: "${hook}"  aprovado por ${fm.capa_hook_aprovado_por}\nAgora rode: node scripts/verificar-capa.js ${path.relative(RAIZ, pngSaida).replace(/\\/g, '/')} --item ${itemArq}`);
}

async function main() {
  const a = process.argv.slice(2);
  const [modo, pasta] = a;
  if (!['fundos', 'propostas', 'final'].includes(modo) || !pasta) {
    console.error('uso: node producao/video/igreja/capa.js <fundos|propostas|final> <pasta da peça> [--item fila/<item>.md] [--em <s>] [--destaque <palavra>]'); process.exit(2);
  }
  const p = peca(pasta);
  if (modo === 'fundos') modoFundos(p);
  else if (modo === 'propostas') await modoPropostas(p, a);
  else await modoFinal(p, a);
}

main().catch(e => { console.error('\n' + e.message + '\n'); process.exit(1); });
