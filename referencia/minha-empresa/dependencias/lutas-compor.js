#!/usr/bin/env node
/**
 * compor.js — compositor da família `lutas` (Reel a partir de gravação própria de aula de arte marcial).
 *
 * Nasceu em 2026-10-24 com o aulão de defesa pessoal da Hannette Staack (cliente brazil-021). As receitas que ele
 * executa estão em `metodo/investigacoes/jiu-jitsu-edicao/parametros-clonaveis.md`; esta primeira versão cobre
 * a A (contemplativo: voz sobre imagem, cor contida) e a E (legenda palavra a palavra).
 *
 * A diferença para `corte-real.js`, em uma frase: lá imagem e som saem do mesmo trecho da mesma fonte e o b-roll
 * fica numa faixa; aqui a VOZ é uma trilha própria (blocos cortados da fala) e a IMAGEM é outra lista (planos de
 * qualquer take do material), em tela cheia. É o J-cut de documentário: a voz dela atravessa a turma treinando.
 *
 * Uso: node producao/video/lutas/compor.js <peça>/montagem.json
 *   → <peça>/final/final.mp4, final/final.srt, registro/plano-cortes.json, trabalho/*
 *
 * montagem.json:
 *   { chave, cliente, data, item, receitas: ["A","E"],
 *     fontes: { apelido: { arquivo: "caminho.MOV" } },
 *     voz:    [ { fonte, in, out, words: "whisper.json", words_offset: S } ],   // words_offset = início do WAV transcrito no original
 *     planos: [ { fonte, in, dur, zoom: 1.0, fx: 0.5, fy: 0.3, velocidade: 1.0, nota } ], // soma de dur = duração da voz
 *     correcoes: [ { de, para, t } ],                                   // grafia da transcrição (corte-real-legenda.corrigir)
 *     cor: { saturacao: 0.8, contraste: 1.05, brilho: 0.0, quente: 0.03, grao: 5, vinheta: true },
 *     legenda: { y: 1160, corpo: 92, acento: "&H001ED2FF" },
 *     trilha: { gerar: { bpm: 84, seed: 7 } | arquivo: "x.wav", lu_abaixo_da_voz: 9 } }
 *
 * LIMITE HONESTO: corte, nível e sincronia são medidos (verificar.js). Se a peça emociona é ouvido e olho humano.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { agrupar, corrigir, fazerAssDinamica, escreverSrt, textoCorrido } = require('../scripts/corte-real-legenda');
const { gerarTrilha } = require('./trilha');

const RAIZ = path.resolve(__dirname, '..', '..', '..');
const W = 1080, H = 1920, FPS = 30, SR = 48000;
// `cwd` existe porque o caminho da pasta do usuário tem apóstrofo ("Sant'A"): lista do concat e filtro `subtitles`
// quebram com ele, então esses dois rodam dentro de `trabalho/` com nome relativo.
function ff(args, cwd) {
  try { return execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args], { cwd, stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: 1 << 26 }); }
  catch (e) { throw new Error('ffmpeg falhou: ' + String(e.stderr || e.message).slice(-600)); }
}
const abs = (p) => path.isAbsolute(p) ? p : path.join(RAIZ, p);
const r3 = (x) => Number(x.toFixed(3));

function validar(m) {
  const erros = [];
  for (const k of ['chave', 'cliente', 'item', 'fontes', 'voz', 'planos']) if (!m[k]) erros.push(`falta "${k}"`);
  for (const [n, f] of Object.entries(m.fontes || {})) if (!fs.existsSync(abs(f.arquivo))) erros.push(`fonte "${n}": arquivo não existe (${f.arquivo})`);
  const durVoz = (m.voz || []).reduce((s, b) => s + (b.out - b.in), 0);
  const durImg = (m.planos || []).reduce((s, p) => s + p.dur, 0);
  if (Math.abs(durVoz - durImg) > 0.05) erros.push(`imagem (${durImg.toFixed(2)} s) e voz (${durVoz.toFixed(2)} s) não fecham: a soma dos planos tem de ser a duração da voz`);
  (m.voz || []).forEach((b, i) => { if (!m.fontes[b.fonte]) erros.push(`voz ${i}: fonte "${b.fonte}" não declarada`); if (b.out <= b.in) erros.push(`voz ${i}: out <= in`); });
  (m.planos || []).forEach((p, i) => {
    if (!m.fontes[p.fonte]) erros.push(`plano ${i}: fonte "${p.fonte}" não declarada`);
    if ((p.zoom || 1) < 1 || (p.zoom || 1) > 2.2) erros.push(`plano ${i}: zoom ${p.zoom} fora de 1–2,2 (acima disso a imagem 1080 estoura)`);
    if (p.dur < 0.25) erros.push(`plano ${i}: ${p.dur} s é menor que 0,25 s`);
  });
  return { erros, durVoz };
}

// ---------- voz: blocos cortados, tratados e encadeados ----------
function montarVoz(m, trab) {
  const partes = [];
  m.voz.forEach((b, i) => {
    const saida = path.join(trab, `voz-${String(i + 1).padStart(2, '0')}.wav`);
    const d = b.out - b.in;
    // som de sala a vários metros: corta grave de pisada e chiado, tira ruído de fundo e comprime a fala
    ff(['-ss', String(b.in), '-t', String(d), '-i', abs(m.fontes[b.fonte].arquivo), '-vn', '-ac', '1', '-ar', String(SR),
      '-af', `highpass=f=90,lowpass=f=9500,afftdn=nf=-28,acompressor=threshold=-26dB:ratio=3:attack=5:release=150:makeup=4,` +
      `afade=t=in:d=0.02,afade=t=out:st=${(d - 0.04).toFixed(3)}:d=0.04`, saida]);
    partes.push(saida);
  });
  fs.writeFileSync(path.join(trab, 'voz-lista.txt'), partes.map(p => `file '${path.basename(p)}'`).join('\n'));
  ff(['-f', 'concat', '-safe', '0', '-i', 'voz-lista.txt', '-af', 'loudnorm=I=-16:TP=-2:LRA=9', '-ar', String(SR), 'voz.wav'], trab);
  return path.join(trab, 'voz.wav');
}

// ---------- palavras: tempos do Whisper levados para a linha do tempo da peça ----------
// As correções de grafia (`correcoes[].t`) estão no tempo do ARQUIVO, que é onde a transcrição foi conferida;
// por isso corrigem antes de as palavras irem para a linha do tempo da peça.
function palavrasDaPeca(m) {
  const out = []; let t0 = 0;
  m.voz.forEach((b, bi) => {
    const j = JSON.parse(fs.readFileSync(abs(b.words), 'utf8'));
    const off = b.words_offset || 0;
    const doArquivo = [];
    for (const s of j.segments || []) for (const w of s.words || []) {
      const ini = w.start + off, fim = w.end + off;
      // a API marca mal o início da primeira palavra do trecho (cola no começo do áudio enviado) e o fim da última:
      // entra toda palavra que tem som dentro do bloco, com o tempo preso às bordas dele
      if (fim <= b.in + 0.08 || ini >= b.out - 0.05) continue;
      doArquivo.push({ txt: String(w.word).trim(), ini: Math.max(ini, b.in), fim: Math.min(fim, b.out) });
    }
    // correção que devolve duas palavras ("gente" → "A gente") vira duas palavras, com o tempo dividido: a legenda
    // conta palavra, não pedaço de texto (LT8)
    const corrigidas = corrigir(doArquivo, m.correcoes || []).flatMap(w => {
      const partes = w.txt.split(/\s+/).filter(Boolean), d = (w.fim - w.ini) / partes.length;
      return partes.map((txt, k) => ({ txt, ini: w.ini + k * d, fim: w.ini + (k + 1) * d }));
    });
    for (const w of corrigidas) {
      out.push({ txt: w.txt, ini: r3(t0 + Math.max(0, w.ini - b.in)), fim: r3(t0 + Math.min(b.out, w.fim) - b.in), bloco: bi });
    }
    t0 += b.out - b.in;
  });
  return out.filter(w => w.txt);
}

// ---------- imagem: um segmento por plano, tela cheia 1080x1920 ----------
function filtroPlano(p) {
  const z = p.zoom || 1, fx = p.fx ?? 0.5, fy = p.fy ?? 0.5, v = p.velocidade || 1;
  const cw = Math.round(W / z / 2) * 2, ch = Math.round(H / z / 2) * 2;
  const x = Math.round((W - cw) * fx), y = Math.round((H - ch) * fy);
  // a fonte é vertical de fato (rotação na matriz); o ffmpeg já desrotaciona. Força 1080x1920 antes do recorte.
  return [`scale=${W}:${H}:force_original_aspect_ratio=increase`, `crop=${W}:${H}`,
    `crop=${cw}:${ch}:${x}:${y}`, `scale=${W}:${H}:flags=lanczos`,
    v !== 1 ? `setpts=PTS/${v}` : null, `fps=${FPS}`, 'setsar=1'].filter(Boolean).join(',');
}

function montarImagem(m, trab) {
  const segs = [];
  m.planos.forEach((p, i) => {
    const saida = path.join(trab, `plano-${String(i + 1).padStart(2, '0')}.mp4`);
    const fonteDur = p.dur * (p.velocidade || 1);
    ff(['-ss', String(p.in), '-t', String(fonteDur + 0.2), '-i', abs(m.fontes[p.fonte].arquivo), '-an',
      '-vf', filtroPlano(p), '-t', String(p.dur), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida]);
    segs.push(saida);
  });
  fs.writeFileSync(path.join(trab, 'planos-lista.txt'), segs.map(p => `file '${path.basename(p)}'`).join('\n'));
  ff(['-f', 'concat', '-safe', '0', '-i', 'planos-lista.txt', '-c', 'copy', 'imagem.mp4'], trab);
  return path.join(trab, 'imagem.mp4');
}

function filtroCor(c = {}) {
  const f = [`eq=saturation=${c.saturacao ?? 0.82}:contrast=${c.contraste ?? 1.05}:brightness=${c.brilho ?? 0}`];
  if (c.quente) f.push(`colorbalance=rs=${c.quente}:gs=${(c.quente / 3).toFixed(3)}:bs=${-c.quente}:rm=${(c.quente / 2).toFixed(3)}:bm=${(-c.quente / 2).toFixed(3)}`);
  if (c.grao) f.push(`noise=alls=${c.grao}:allf=t`);
  if (c.vinheta) f.push('vignette=angle=PI/5');
  return f.join(',');
}

// ---------- texto de tela (gancho, tarja): caixa escura atrás, no topo da zona segura ----------
// Vem do item de fila (### Texto de tela), escrito pelo time de copy. Fica no mesmo ASS da legenda, em camada acima.
function acrescentarTextos(ass, textos) {
  if (!textos.length) return;
  const hms = (t) => { const h = Math.floor(t / 3600), mi = Math.floor((t % 3600) / 60), s = t % 60; return `${h}:${String(mi).padStart(2, '0')}:${s.toFixed(2).padStart(5, '0')}`; };
  let s = fs.readFileSync(ass, 'utf8');
  const estilos = ['Style: T,Segoe UI Black,74,&H00FFFFFF,&H000000FF,&H8C000000,&H00000000,-1,0,0,0,100,100,0,0,3,18,0,8,90,90,0,1',
    'Style: S,Segoe UI Semibold,50,&H00FFFFFF,&H000000FF,&H8C000000,&H00000000,0,0,0,0,100,100,0,0,3,14,0,8,90,90,0,1'];
  s = s.replace(/(\[V4\+ Styles\][^\n]*\n[^\n]*\n)/, `$1${estilos.join('\n')}\n`);
  // o ASS da legenda não quebra linha (WrapStyle 2), então a quebra vem do texto: "\n" no montagem.json vira \N
  const ev = textos.map(x => `Dialogue: 1,${hms(x.de)},${hms(x.ate)},${x.estilo === 'tarja' ? 'S' : 'T'},,0,0,0,,{\\pos(${W / 2},${x.y ?? 330})\\fad(120,160)}${String(x.texto).replace(/[{}\\]/g, '').replace(/\n/g, '\\N')}`);
  fs.writeFileSync(ass, s.trimEnd() + '\n' + ev.join('\n') + '\n', 'utf8');
}

// ---------- mix: voz na frente, trilha N LU abaixo e comprimida pela voz ----------
function mixar(m, voz, trab, dur) {
  const lu = (m.trilha && m.trilha.lu_abaixo_da_voz) ?? 9;
  let bruta = m.trilha && m.trilha.arquivo ? abs(m.trilha.arquivo) : null;
  if (!bruta) { bruta = path.join(trab, 'trilha-bruta.wav'); gerarTrilha(bruta, dur + 1.5, (m.trilha && m.trilha.gerar) || {}); }
  const trilha = path.join(trab, 'trilha.wav');
  ff(['-i', bruta, '-t', String(dur + 0.6), '-af', `loudnorm=I=${-16 - lu}:TP=-6:LRA=11,afade=t=out:st=${(dur - 1.2).toFixed(2)}:d=1.6`, '-ar', String(SR), '-ac', '2', trilha]);
  const mix = path.join(trab, 'mix.wav');
  ff(['-i', voz, '-i', trilha, '-filter_complex',
    '[0:a]aformat=channel_layouts=stereo,asplit=2[v][sc];' +
    '[1:a][sc]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=400:makeup=1[t];' +
    '[v][t]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', String(SR), mix]);
  return { mix, trilha, lu, gerada: !(m.trilha && m.trilha.arquivo) };
}

function main() {
  const arq = process.argv[2];
  if (!arq) { console.error('uso: node producao/video/lutas/compor.js <peça>/montagem.json'); process.exit(2); }
  const montagem = abs(arq), peca = path.dirname(montagem);
  const m = JSON.parse(fs.readFileSync(montagem, 'utf8'));
  const { erros, durVoz } = validar(m);
  if (erros.length) { console.error('montagem recusada:\n  - ' + erros.join('\n  - ')); process.exit(1); }
  const trab = path.join(peca, 'trabalho'), fin = path.join(peca, 'final'), reg = path.join(peca, 'registro');
  [trab, fin, reg].forEach(d => fs.mkdirSync(d, { recursive: true }));

  console.log(`compondo ${m.chave}: ${m.voz.length} blocos de voz, ${m.planos.length} planos, ${durVoz.toFixed(2)} s`);
  const voz = montarVoz(m, trab);
  const img = montarImagem(m, trab);

  const palavras = palavrasDaPeca(m);
  const grupos = agrupar(palavras, { maxPalavras: 3, maxChars: 20, pausa: 0.45 });
  const ass = path.join(trab, 'legenda.ass');
  const L = m.legenda || {};
  fazerAssDinamica(grupos, ass, { y: L.y ?? 1160, corpo: L.corpo ?? 92, acento: L.acento ?? '&H001ED2FF' });
  acrescentarTextos(ass, m.textos || []);
  escreverSrt(grupos, path.join(fin, 'final.srt'));

  const { mix, lu, gerada } = mixar(m, voz, trab, durVoz);
  ff(['-i', img, '-i', mix, '-filter_complex', `[0:v]${filtroCor(m.cor)},subtitles=legenda.ass[v]`,
    '-map', '[v]', '-map', '1:a', '-t', String(durVoz), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', path.join(fin, 'final.mp4')], trab);

  // plano para os verificadores: cortes de imagem, blocos de voz e a origem de cada plano
  let t = 0; const cortes = [];
  m.planos.forEach((p, i) => { if (i) cortes.push({ t: r3(t), de: m.planos[i - 1].fonte, para: p.fonte, tipo: 'seco' }); t += p.dur; });
  let tv = 0; const blocos = m.voz.map(b => { const x = { t: r3(tv), fonte: b.fonte, in: b.in, out: b.out }; tv += b.out - b.in; return x; });
  fs.writeFileSync(path.join(reg, 'plano-cortes.json'), JSON.stringify({
    familia: 'lutas', receitas: m.receitas || [], chave: m.chave, cliente: m.cliente, item: m.item,
    duracao: r3(durVoz), cortes, voz: blocos,
    planos: m.planos.map(p => ({ fonte: p.fonte, arquivo: m.fontes[p.fonte].arquivo, in: p.in, dur: p.dur, zoom: p.zoom || 1, velocidade: p.velocidade || 1, nota: p.nota || '' })),
    legenda: { y: L.y ?? 1160, corpo: L.corpo ?? 92, pedacos: grupos.length },
    trilha: { gerada, lu_abaixo_da_voz: lu, arquivo: m.trilha && m.trilha.arquivo || 'trabalho/trilha-bruta.wav (sintetizada por trilha.js)' },
    textos: m.textos || [],
    texto_falado: textoCorrido(grupos)
  }, null, 1));
  // registro de mídia no formato de captação (`capa.js` lê `captacao-<apelido>` como fundo da capa)
  fs.writeFileSync(path.join(reg, 'midia-usada.json'), JSON.stringify({
    familia: 'lutas',
    captacao: Object.entries(m.fontes).filter(([n]) => m.planos.some(p => p.fonte === n)).map(([n, f]) => ({
      nome: n, arquivo: f.arquivo, tipo: 'captação própria', licenca: 'própria (gravação do aulão pelo professor da academia)', origem: f.nota || '' })),
    banco: []
  }, null, 1));
  console.log(`ok: ${path.relative(RAIZ, path.join(fin, 'final.mp4'))} · ${grupos.length} pedaços de legenda · trilha ${gerada ? 'sintetizada' : 'do cliente'} ${lu} LU abaixo`);
}

if (require.main === module) main();
module.exports = { validar, palavrasDaPeca, filtroPlano, filtroCor };
