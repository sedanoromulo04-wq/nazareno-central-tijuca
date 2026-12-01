#!/usr/bin/env node
/**
 * compor.js — compositor da família `igreja` (Reels de culto gravado pela própria igreja).
 * Estende `producao/video/lutas/compor.js` SEM editá-lo: importa `validar` e `filtroPlano`/`filtroCor`, e copia o que
 * precisou mudar (leitura de palavras nos dois formatos de Whisper, legenda com palavras-chave, mix com final preto).
 * Especificação: producao/video/igreja/ESPEC.md. Uso e campos: producao/video/igreja/README.md.
 *
 * Uso: node producao/video/igreja/compor.js <peça>/montagem.json
 *   → <peça>/final/final.mp4, final/final.srt, registro/plano-cortes.json, registro/midia-usada.json, trabalho/*
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync, spawnSync } = require('child_process');
const lutas = require('../lutas/compor');
const { agrupar, corrigir, escreverSrt, textoCorrido } = require('../scripts/corte-real-legenda');
const { gerarTrilha, gerarTrilhaEstilo } = require('../lutas/trilha');
const { gerarTrilhaAdoracao } = require('./trilha-adoracao');

const RAIZ = path.resolve(__dirname, '..', '..', '..');
const W = 1080, H = 1920, FPS = 30, SR = 48000;
const ACENTO = '&H0000C8FF';
const CACHE = path.join(__dirname, 'cache');        // .trf da estabilização (fora do git)
const MODELOS = path.join(__dirname, 'modelos');
const ESTABILIZAR_PX = 0.7;                         // acima disto (px em 1080 de largura, ver medidas.py) o plano é estabilizado
const abs = (p) => path.isAbsolute(p) ? p : path.join(RAIZ, p);
const r3 = (x) => Number(x.toFixed(3));
// `cwd`: o caminho da pasta do usuário tem apóstrofo ("Sant'A"); lista do concat e filtro `subtitles` quebram com ele,
// então esses rodam dentro de `trabalho/` com nome relativo (mesma regra de lutas/compor.js).
function ff(args, cwd) {
  try { return execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args], { cwd, stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: 1 << 26 }); }
  catch (e) { throw new Error('ffmpeg falhou: ' + String(e.stderr || e.message).slice(-700)); }
}

// ---------- largura de texto em Segoe UI Black (em "em"; medida com PIL em seguibl.ttf) ----------
const LARG = {" ":0.28,"!":0.37,"\"":0.58,"#":0.6,"$":0.6,"%":0.9,"&":0.74,"'":0.34,"(":0.42,")":0.42,"*":0.48,"+":0.71,",":0.32,"-":0.41,".":0.32,"/":0.48,"0":0.6,"1":0.48,"2":0.6,"3":0.6,"4":0.62,"5":0.6,"6":0.6,"7":0.6,"8":0.6,"9":0.6,":":0.32,";":0.32,"<":0.71,"=":0.71,">":0.71,"?":0.42,"@":0.95,"A":0.75,"B":0.69,"C":0.63,"D":0.76,"E":0.55,"F":0.54,"G":0.73,"H":0.8,"I":0.35,"J":0.51,"K":0.69,"L":0.54,"M":0.99,"N":0.81,"O":0.77,"P":0.66,"Q":0.77,"R":0.68,"S":0.57,"T":0.64,"U":0.74,"V":0.7,"W":1.05,"X":0.7,"Y":0.65,"Z":0.64,"a":0.56,"b":0.64,"c":0.5,"d":0.64,"e":0.56,"f":0.43,"g":0.64,"h":0.62,"i":0.31,"j":0.31,"k":0.59,"l":0.31,"m":0.95,"n":0.63,"o":0.63,"p":0.64,"q":0.64,"r":0.44,"s":0.48,"t":0.42,"u":0.63,"v":0.59,"w":0.85,"x":0.62,"y":0.57,"z":0.51};
const semAcento = (s) => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '');
const larguraEm = (txt) => [...semAcento(txt)].reduce((s, c) => s + (LARG[c] ?? 0.62), 0);
const norm = (s) => semAcento(String(s).toLowerCase()).replace(/[^a-z0-9]/g, '');

// ---------- validação ----------
// Blocos de voz na linha do tempo da peça.
function blocosVoz(m) { let t = 0; return m.voz.map(b => { const x = { ...b, t0: t, t1: t + (b.out - b.in) }; t = x.t1; return x; }); }

function validar(m) {
  const fontes = Object.keys(m.fontes || {});
  // base: o `validar` de lutas (campos, fontes que existem, soma dos planos = voz, zoom, out > in); os planos de ilustração
  // e voz_sync não têm `fonte`, então entram na base com uma fonte neutra e o zoom 1
  const semCam = (p) => p.imagem || p.animacao;
  const shim = { ...m, planos: (m.planos || []).map(p => ({ dur: p.dur, zoom: semCam(p) ? 1 : (p.zoom || 1), fonte: (p.fonte && !p.voz_sync && !semCam(p)) ? p.fonte : fontes[0] })) };
  const { erros, durVoz } = lutas.validar(shim);
  if (erros.length || !m.voz) return { erros, durVoz };
  const bv = blocosVoz(m);
  const pre = m.final_preto ?? 0.8;
  let t = 0;
  (m.planos || []).forEach((p, i) => {
    const tipos = ['fonte', 'voz_sync', 'imagem', 'animacao'].filter(k => p[k]);
    if (tipos.length !== 1) erros.push(`plano ${i}: use exatamente um entre "fonte", "voz_sync", "imagem" ou "animacao" (veio: ${tipos.join('+') || 'nenhum'})`);
    if (p.animacao) {
      if (!fs.existsSync(abs(p.animacao))) erros.push(`plano ${i}: animação não existe (${p.animacao})`);
      else {
        const d = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', abs(p.animacao)], { encoding: 'utf8' }).trim());
        if (d + 0.02 < (p.in || 0) + p.dur) erros.push(`plano ${i}: animação tem ${d.toFixed(2)} s, o plano pede ${((p.in || 0) + p.dur).toFixed(2)} s`);
      }
    }
    if (p.dur < 0.399) erros.push(`plano ${i}: ${p.dur} s é menor que 0,4 s (abaixo disso só flash)`);
    if (p.voz_sync) {
      if (p.velocidade && p.velocidade !== 1) erros.push(`plano ${i}: voz_sync não admite velocidade (a boca perderia a sincronia)`);
      const b = bv.find(x => t >= x.t0 - 0.04 && t + p.dur <= x.t1 + 0.04);
      if (!b) erros.push(`plano ${i}: voz_sync (${t.toFixed(2)}–${(t + p.dur).toFixed(2)} s) atravessa a fronteira de um bloco de voz`);
    }
    if (p.imagem) {
      if (!fs.existsSync(abs(p.imagem))) erros.push(`plano ${i}: imagem não existe (${p.imagem})`);
      if (p.kenburns && (p.kenburns < 1 || p.kenburns > 1.3)) erros.push(`plano ${i}: kenburns ${p.kenburns} fora de 1–1,3`);
    }
    t += p.dur;
  });
  (m.destaques || []).forEach((d, i) => {
    if (!d.texto || !(d.ate > d.de)) erros.push(`destaque ${i}: precisa de texto e de < ate`);
    else if (d.de < 0 || d.ate > durVoz + 0.05) erros.push(`destaque ${i}: ${d.de}–${d.ate} s fora da voz (0–${durVoz.toFixed(2)} s)`);
    else { try { layoutDestaque(d.texto); } catch (e) { erros.push(`destaque ${i}: ${e.message}`); } }
  });
  (m.flashes || []).forEach((f, i) => { if (f < 0 || f > durVoz + pre) erros.push(`flash ${i}: ${f} s fora da peça`); });
  (m.pb || []).forEach((x, i) => { if (!(x.ate > x.de) || x.de < 0) erros.push(`pb ${i}: intervalo inválido`); });
  if (pre < 0 || pre > 4) erros.push(`final_preto ${pre} fora de 0–4 s`);
  const tg = m.trilha && m.trilha.gerar;
  if (tg && !m.trilha.arquivo && tg.estilo === 'adoracao' && ((tg.bpm ?? 72) < 64 || (tg.bpm ?? 72) > 80)) erros.push(`trilha adoracao: bpm ${tg.bpm} fora de 64–80`);
  return { erros, durVoz };
}

// ---------- tratamento (TRATAMENTO.md): perfil por take medido por analisar.js ----------
const idDoTake = (arquivo) => path.basename(arquivo).replace(/\.[^.]+$/, '');
function carregarTratamento(m) {
  const primeiro = Object.values(m.fontes)[0].arquivo;
  const arq = m.tratamento ? abs(m.tratamento) : path.join(path.dirname(path.dirname(abs(primeiro))), 'catalogo', 'tratamento.json');
  if (!fs.existsSync(arq)) throw new Error(`sem perfil de tratamento (${path.relative(RAIZ, arq)}): rode antes\n  node producao/video/igreja/analisar.js ${path.relative(RAIZ, path.dirname(path.dirname(arq)))}`);
  return { arquivo: arq, j: JSON.parse(fs.readFileSync(arq, 'utf8')) };
}
function perfilDe(trat, fonteArquivo) {
  const id = idDoTake(fonteArquivo), t = trat.j.takes[id];
  if (!t || !t.imagem || !t.audio) throw new Error(`take ${id} sem perfil de imagem e áudio em ${path.relative(RAIZ, trat.arquivo)} (rode analisar.js)`);
  return { id, ...t };
}

// ---------- voz: cadeia de fala de púlpito, parâmetros do perfil de cada take ----------
// highpass -> redução de ruído (arnndn se houver modelo com licença conferida; senão afftdn com o piso medido + anlmdn)
// -> corte do embolado de sala -> presença -> deesser -> compressor de fala -> limitador
function modeloRnnoise() { try { const f = fs.readdirSync(MODELOS).find(x => x.endsWith('.rnnn')); return f || null; } catch { return null; } }
// PCM mono float do arquivo inteiro (decodificado pelo ffmpeg): serve às medidas de nível por bloco e por palavra
function pcmMono(arquivo) {
  const r = spawnSync('ffmpeg', ['-v', 'error', '-i', arquivo, '-vn', '-ac', '1', '-ar', String(SR), '-f', 'f32le', '-'], { maxBuffer: 1 << 28 });
  if (r.status !== 0) throw new Error('ffmpeg não leu ' + arquivo);
  return new Float32Array(r.stdout.buffer, r.stdout.byteOffset, Math.floor(r.stdout.length / 4));
}
const dbRms = (x, a = 0, b = x.length) => { let s = 0; for (let i = a; i < b; i++) s += x[i] * x[i]; return 20 * Math.log10(Math.max(Math.sqrt(s / Math.max(1, b - a)), 1e-6)); };
const percentil = (v, q) => { const o = [...v].sort((a, b) => a - b); return o[Math.min(o.length - 1, Math.floor(q * o.length))]; };
// nível da fala de um bloco no bruto: percentil 90 do RMS em janelas de 100 ms (a mesma ideia do `fala_db` do perfil do take)
function falaDoBloco(x) {
  const j = SR / 10, v = []; for (let i = 0; i + j <= x.length; i += j) v.push(dbRms(x, i, i + j));
  return v.length ? percentil(v, 0.9) : -60;
}
// bloco "suave": fala do bloco pelo menos 4 dB abaixo da fala do take. O gate e o NR do perfil foram calibrados para a fala normal do
// take e tratam esse trecho (voz baixa, citação, oração) como ruído: em 2026-10-27 "Jesus vira pra mim… te fala assim: ainda tem lugar"
// de ainda-tem-lugar saiu 10 a 25 dB mais baixo que no bruto e o usuário não conseguiu ouvir
const LIMITE_SUAVE_DB = 4;
// nivelamento rápido (janela 200 ms): com 300 ms o ganho ainda vinha baixo da palavra anterior e "vira" ficou 17 dB abaixo da mediana
const NIVELA_SUAVE = 'dynaudnorm=f=200:g=5:p=0.9:m=10:s=4';
// gate dos blocos suaves: só para pausas reais, 17 dB abaixo do gate do perfil (o do perfil cortava a própria fala baixa, mesmo nivelada)
const GATE_SUAVE = 'agate=threshold=0.03:ratio=2:range=0.2:attack=5:release=300:knee=3';

// Gate por bloco (2026-10-27). O gate do perfil foi calibrado na fala média do take e corta o fim de frases e palavras baixas
// ("não.", "gente.", "domingo não."): 8 a 13 dB a mais que o resto do bloco. Baixar o limiar em todo bloco devolve as palavras, mas sobe o
// piso de ruído das pausas (IG15), então o motor tenta limiares do mais rígido ao mais suave e fica com o primeiro em que nenhuma palavra
// de fala perde mais de DANO_MAX_DB além da perda típica do bloco (mediana). Palavra que já vem 20 dB abaixo da fala do bloco no bruto
// (silêncio, palavra fantasma da transcrição) não conta: não é fala para proteger.
const DESLOCAMENTOS_GATE = [0, 3, 6, 9], DANO_MAX_DB = 6, MIN_PALAVRA_S = 0.12;
function danoDoGate(xBruto, xTratado, pals) {
  const fa = falaDoBloco(xBruto), d = [];
  for (const w of pals) {
    const a = Math.max(0, Math.floor(w.t * SR)), b = Math.min(xBruto.length, Math.floor((w.t + w.dur) * SR)), nb = dbRms(xBruto, a, b);
    if (b - a >= MIN_PALAVRA_S * SR && nb >= fa - 20) d.push(dbRms(xTratado, a, Math.min(xTratado.length, b)) - nb);
  }
  if (d.length < 3) return { dano: 0, palavras: d.length };
  const med = [...d].sort((x, y) => x - y)[Math.floor(d.length / 2)];
  return { dano: Math.max(0, ...d.map(v => med - v)), palavras: d.length };
}

function cadeiaVoz(pf, d, suave = false, desloc = 0) {
  const p = pf.audio.perfil, rn = modeloRnnoise();
  // bloco suave: NR no máximo 8 dB (NR forte come a fala baixa) e nivelamento (ganho que acompanha a fala, até +18 dB) ANTES do gate,
  // para o gate enxergar a fala já na altura normal
  const nr = suave ? Math.min(p.nr_db, 8) : p.nr_db;
  const ruido = rn ? `arnndn=m=${rn}:mix=${suave ? 0.6 : 0.85}` : `afftdn=nr=${nr}:nf=${p.nf_db}:tn=1,anlmdn=s=${p.anlmdn_s}`;
  const nivela = suave ? NIVELA_SUAVE : null;
  // expansor de pausas: reverberação e ruído de sala entre as palavras caem ~17 dB (o NR sozinho mal mexe no piso medido);
  // limiar a 7,5 dB abaixo da fala do take. Compressor com limiar relativo à fala (limiar fixo comprimia 9 dB de uma fala já quente).
  // gate do perfil; `desloc` (dB) baixa o limiar nos blocos em que o gate come palavras (ver escolherGate)
  const gate = suave ? GATE_SUAVE : p.gate_limiar_db === null || p.gate_limiar_db === undefined ? null : `agate=threshold=${Math.pow(10, (p.gate_limiar_db - desloc) / 20).toFixed(4)}:ratio=3:range=${p.gate_range}:attack=4:release=250:knee=4`;
  return [`highpass=f=80`, ruido, nivela, gate, `equalizer=f=300:t=q:w=1:g=${p.corte_250_350_db}`, `equalizer=f=3500:t=q:w=0.9:g=${p.presenca_db}`,
    `deesser=i=${p.deesser_i}:m=0.5:f=0.5`, `acompressor=threshold=${p.comp_limiar_db}dB:ratio=2.5:attack=5:release=150:makeup=1`, `alimiter=limit=0.841:level=0`,
    `afade=t=in:d=0.02`, `afade=t=out:st=${(d - 0.04).toFixed(3)}:d=0.04`].filter(Boolean).join(',');
}

function montarVoz(m, trab, trat) {
  const partes = [], brutas = [], perfis = [];
  const palavrasTodas = palavrasDaPeca(m), blocosT0 = []; { let t = 0; for (const b of m.voz) { blocosT0.push(t); t += b.out - b.in; } }
  m.voz.forEach((b, i) => {
    const saida = path.join(trab, `voz-${String(i + 1).padStart(2, '0')}.wav`), bruta = path.join(trab, `voz-bruta-${String(i + 1).padStart(2, '0')}.wav`);
    const d = b.out - b.in, arq = abs(m.fontes[b.fonte].arquivo), pf = perfilDe(trat, m.fontes[b.fonte].arquivo);
    // bruto de referência (sem nenhum filtro) para a prova antes/depois e para o IG15
    ff(['-ss', String(b.in), '-t', String(d), '-i', arq, '-vn', '-ac', '1', '-ar', String(SR), '-c:a', 'pcm_f32le', bruta]);
    const xBruto = pcmMono(bruta), faBloco = falaDoBloco(xBruto), faTake = pf.audio.fala_db;
    let suave = faBloco < faTake - LIMITE_SUAVE_DB, motivoSuave = suave ? 'fala do bloco baixa' : null, fracas = 0;
    // palavras deste bloco (tempo relativo ao início dele), para medir o que o gate faz com elas
    const pals = palavrasTodas.filter(w => w.bloco === i).map(w => ({ t: w.ini - blocosT0[i], dur: w.fim - w.ini }));
    let desloc = 0, dano = null;
    const gerar = (dl) => ff(['-ss', String(b.in), '-t', String(d), '-i', arq, '-vn', '-ac', '1', '-ar', String(SR), '-af', cadeiaVoz(pf, d, suave, dl), saida]);
    if (suave || pf.audio.perfil.gate_limiar_db == null) gerar(0);
    else {
      let melhor = null, ultimo = null;
      for (const dl of DESLOCAMENTOS_GATE) {
        gerar(dl); ultimo = dl; const r = danoDoGate(xBruto, pcmMono(saida), pals);
        if (!melhor || r.dano < melhor.r.dano) melhor = { dl, r };
        if (r.dano <= DANO_MAX_DB) break;
      }
      desloc = melhor.dl; dano = melhor.r;
      if (desloc !== ultimo) gerar(desloc);
      // fala baixa DENTRO de um bloco de fala alta (resposta sussurrada, citação): gate nenhum resolve, só nivelamento. Se, com o melhor
      // gate, alguma palavra de fala ainda fica mais de 12 dB abaixo da mediana das palavras do bloco (o mesmo limite do IG18), o bloco passa à cadeia suave
      const xt = pcmMono(saida), validas = pals.filter(w => w.dur >= MIN_PALAVRA_S && dbRms(xBruto, Math.max(0, Math.floor(w.t * SR)), Math.min(xBruto.length, Math.floor((w.t + w.dur) * SR))) >= faBloco - 20);
      if (validas.length >= 3) {
        const niv = validas.map(w => dbRms(xt, Math.max(0, Math.floor(w.t * SR)), Math.min(xt.length, Math.floor((w.t + w.dur) * SR)))), med = [...niv].sort((a, b) => a - b)[Math.floor(niv.length / 2)];
        fracas = niv.filter(v => v < med - 12).length;
        if (fracas) { suave = true; motivoSuave = 'palavras baixas dentro do bloco'; desloc = 0; dano = null; gerar(0); }
      }
    }
    partes.push(saida); brutas.push(bruta);
    perfis.push({ bloco: i, perfil: pf.id, ruido: modeloRnnoise() ? 'arnndn' : 'afftdn+anlmdn', ...pf.audio.perfil,
      fala_bloco_db: Number(faBloco.toFixed(1)), fala_take_db: faTake, suave, ...(suave ? { motivo_suave: motivoSuave } : {}), ...(fracas ? { palavras_baixas_no_bloco: fracas } : {}),
      ...(!suave && dano ? { gate_desloc_db: desloc, gate_limiar_usado_db: Number((pf.audio.perfil.gate_limiar_db - desloc).toFixed(1)), dano_max_gate_db: Number(dano.dano.toFixed(1)), palavras_medidas: dano.palavras } : {}),
      ...(suave ? { nr_db: Math.min(pf.audio.perfil.nr_db, 8), nivelamento: NIVELA_SUAVE + ' (antes do gate)', gate: GATE_SUAVE } : {}) });
  });
  const cat = (lista, nome, wavs) => { fs.writeFileSync(path.join(trab, lista), wavs.map(p => `file '${path.basename(p)}'`).join('\n')); };
  cat('voz-lista.txt', '', partes); cat('voz-bruta-lista.txt', '', brutas);
  // loudnorm em dois passos (linear): a passada dinâmica de um passo levantaria o piso de ruído nas pausas
  const norm = (lista, saida, tp) => {
    const p1 = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-f', 'concat', '-safe', '0', '-i', lista, '-af', `loudnorm=I=-16:TP=${tp}:LRA=9:print_format=json`, '-f', 'null', '-'], { encoding: 'utf8', cwd: trab });
    const j = jsonDoLoudnorm(p1.stderr || '');
    ff(['-f', 'concat', '-safe', '0', '-i', lista, '-af', `loudnorm=I=-16:TP=${tp}:LRA=9:measured_I=${j.input_i}:measured_LRA=${j.input_lra}:measured_TP=${j.input_tp}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`, '-ar', String(SR), saida], trab);
  };
  norm('voz-lista.txt', 'voz.wav', -2); norm('voz-bruta-lista.txt', 'voz-bruta.wav', -2);
  return { voz: path.join(trab, 'voz.wav'), perfis };
}

// ---------- palavras: aceita os DOIS formatos de Whisper ----------
//   API:    { segments: [ { words: [ { word, start, end } ] } ] }           (lutas)
//   local:  { texto, segmentos: [ { palavras: [ { p, ini, fim } ] } ] }     (catalogo/transcricoes do culto)
function lerPalavrasArquivo(arquivo) {
  const j = JSON.parse(fs.readFileSync(abs(arquivo), 'utf8')), out = [];
  if (Array.isArray(j.segments)) { for (const s of j.segments) for (const w of s.words || []) out.push({ txt: String(w.word).trim(), ini: Number(w.start), fim: Number(w.end) }); }
  else if (Array.isArray(j.segmentos)) { for (const s of j.segmentos) for (const w of s.palavras || []) out.push({ txt: String(w.p).trim(), ini: Number(w.ini), fim: Number(w.fim) }); }
  else if (Array.isArray(j.words)) { for (const w of j.words) out.push({ txt: String(w.word ?? w.p).trim(), ini: Number(w.start ?? w.ini), fim: Number(w.end ?? w.fim) }); }
  else throw new Error(`transcrição em formato desconhecido: ${arquivo} (esperado segments[].words[] ou segmentos[].palavras[])`);
  return out.filter(w => w.txt).sort((a, b) => a.ini - b.ini);
}

// Mesma lógica de lutas/compor.js `palavrasDaPeca`, só que lendo pelos dois formatos.
function palavrasDaPeca(m) {
  const out = []; let t0 = 0;
  m.voz.forEach((b, bi) => {
    const off = b.words_offset || 0, doArquivo = [];
    for (const w of lerPalavrasArquivo(b.words)) {
      const ini = w.ini + off, fim = w.fim + off;
      // entra toda palavra que tem som dentro do bloco, com o tempo preso às bordas dele
      if (fim <= b.in + 0.08 || ini >= b.out - 0.05) continue;
      doArquivo.push({ txt: w.txt, ini: Math.max(ini, b.in), fim: Math.min(fim, b.out) });
    }
    const corrigidas = corrigir(doArquivo, m.correcoes || []).flatMap(w => {
      const partes = w.txt.split(/\s+/).filter(Boolean), d = (w.fim - w.ini) / partes.length;
      return partes.map((txt, k) => ({ txt, ini: w.ini + k * d, fim: w.ini + (k + 1) * d }));
    });
    for (const w of corrigidas) out.push({ txt: w.txt, ini: r3(t0 + Math.max(0, w.ini - b.in)), fim: r3(t0 + Math.min(b.out, w.fim) - b.in), bloco: bi });
    t0 += b.out - b.in;
  });
  return out.filter(w => w.txt);
}

// ---------- planos resolvidos: cada um com tipo, tempo de início e quadros exatos ----------
function resolverPlanos(m) {
  const bv = blocosVoz(m);
  let t = 0;
  return m.planos.map((p, i) => {
    const t0 = t; t += p.dur;
    const f0 = Math.round(t0 * FPS), f1 = Math.round(t * FPS);     // fronteiras por quadro: a soma não deriva
    const base = { i, t: r3(t0), dur: p.dur, quadros: f1 - f0, nota: p.nota || '' };
    if (p.voz_sync) {
      const b = bv.find(x => t0 >= x.t0 - 0.04 && t <= x.t1 + 0.04);
      return { ...base, tipo: 'voz_sync', fonte: b.fonte, in: r3(Math.max(b.in, b.in + (t0 - b.t0))), zoom: p.zoom || 1, fx: p.fx, fy: p.fy, velocidade: 1 };
    }
    if (p.imagem) return { ...base, tipo: 'imagem', imagem: p.imagem, caixa: !!p.caixa, kenburns: p.kenburns || 1 };
    if (p.animacao) return { ...base, tipo: 'animacao', animacao: p.animacao, in: p.in || 0, caixa: !!p.caixa };
    return { ...base, tipo: 'video', fonte: p.fonte, in: p.in, zoom: p.zoom || 1, fx: p.fx, fy: p.fy, velocidade: p.velocidade || 1 };
  });
}

// ---------- imagem ----------
const CAIXA = { w: 960, h: 768, raio: 48 };                          // 5:4, cantos de 48 px, centralizada em fundo preto
function mascaraCaixa(trab) {
  const saida = path.join(trab, 'caixa-mascara.png');
  if (fs.existsSync(saida)) return saida;
  // desenhada a 2x e reduzida (borda suave): retângulo arredondado = distância ao núcleo <= raio
  const w2 = CAIXA.w * 2, h2 = CAIXA.h * 2, r2 = CAIXA.raio * 2;
  ff(['-f', 'lavfi', '-i', `color=c=black:s=${w2}x${h2},format=gray,geq=lum='if(lte(pow(max(abs(X-${w2 / 2})-${w2 / 2 - r2},0),2)+pow(max(abs(Y-${h2 / 2})-${h2 / 2 - r2},0),2),${r2 * r2}),255,0)'`,
    '-frames:v', '1', '-vf', `scale=${CAIXA.w}:${CAIXA.h}:flags=area`, saida]);
  return saida;
}

function segmentoImagem(p, saida, trab) {
  const n = p.quadros, K = p.kenburns, z = `(1+(${K}-1)*n/${Math.max(1, n - 1)})`;
  const alvoW = p.caixa ? CAIXA.w : W, alvoH = p.caixa ? CAIXA.h : H;
  const bw = Math.round(alvoW * 1.5), bh = Math.round(alvoH * 1.5);
  const zoomChain = `scale=${bw}:${bh}:force_original_aspect_ratio=increase:flags=lanczos,crop=${bw}:${bh},` +
    `scale=w='trunc(${alvoW}*${z}/2)*2':h='trunc(${alvoH}*${z}/2)*2':eval=frame:flags=bicubic,crop=${alvoW}:${alvoH}`;
  const enc = ['-frames:v', String(n), '-r', String(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida];
  if (!p.caixa) {
    ff(['-loop', '1', '-framerate', String(FPS), '-i', abs(p.imagem), '-vf', `${zoomChain},setsar=1,format=yuv420p`, ...enc]);
    return;
  }
  const masc = mascaraCaixa(trab);
  ff(['-loop', '1', '-framerate', String(FPS), '-i', abs(p.imagem), '-loop', '1', '-framerate', String(FPS), '-i', masc,
    '-f', 'lavfi', '-i', `color=c=black:s=${W}x${H}:r=${FPS}`,
    '-filter_complex', `[0:v]${zoomChain},format=rgba[p];[1:v]format=gray[m];[p][m]alphamerge[pm];[2:v][pm]overlay=${(W - CAIXA.w) / 2}:${(H - CAIXA.h) / 2}:shortest=1,setsar=1,format=yuv420p[o]`,
    '-map', '[o]', ...enc]);
}

// animação (MP4 desenhado por código, sem câmera): mesma caixa 5:4 da ilustração, sem tratamento de câmera nem Ken Burns
function segmentoAnimacao(p, saida, trab) {
  const alvoW = p.caixa ? CAIXA.w : W, alvoH = p.caixa ? CAIXA.h : H;
  const fit = `fps=${FPS},scale=${alvoW}:${alvoH}:force_original_aspect_ratio=increase:flags=lanczos,crop=${alvoW}:${alvoH}`;
  const enc = ['-frames:v', String(p.quadros), '-r', String(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida];
  if (!p.caixa) { ff(['-ss', String(p.in), '-i', abs(p.animacao), '-an', '-vf', `${fit},setsar=1,format=yuv420p`, ...enc]); return; }
  const masc = mascaraCaixa(trab);
  ff(['-ss', String(p.in), '-i', abs(p.animacao), '-loop', '1', '-framerate', String(FPS), '-i', masc,
    '-f', 'lavfi', '-i', `color=c=black:s=${W}x${H}:r=${FPS}`,
    '-filter_complex', `[0:v]${fit},format=rgba[p];[1:v]format=gray[m];[p][m]alphamerge[pm];[2:v][pm]overlay=${(W - CAIXA.w) / 2}:${(H - CAIXA.h) / 2}:shortest=1,setsar=1,format=yuv420p[o]`,
    '-map', '[o]', ...enc]);
}

// ---------- imagem tratada por plano (TRATAMENTO.md, passo 2) ----------
// janela do mapa de tremor do take que cobre [in, in+dur]: média dos rms das janelas de 2 s que a tocam
function tremorDoTrecho(pf, ini, dur) {
  const jan = (pf.imagem.tremor.janelas || []).filter(([t0]) => t0 + 2 > ini && t0 < ini + dur);
  return jan.length ? jan.reduce((s, [, r]) => s + r, 0) / jan.length : pf.imagem.tremor.rms_px;
}
const pontos = (f) => [0, 0.08, 0.2, 0.4, 0.6, 0.78, 0.9, 1].map(x => `${x}/${Math.min(1, Math.max(0, f(x))).toFixed(4)}`).join(' ');
// decisão (ganhos, magenta da pele, gama, realce) da janela de 8 s do take que contém o centro do plano; fora dela, a do take inteiro
function decisaoDoPlano(pf, centro) {
  const im = pf.imagem, j = (im.janelas || []).find(w => centro >= w.t0 && centro < w.t1);
  return j ? { ganhos: j.ganhos, pele_magenta: j.pele_magenta, gama: j.gama, realce: j.realce, janela: [j.t0, j.t1] }
    : { ganhos: im.cor.ganhos, pele_magenta: im.cor.pele_magenta || 0, gama: im.exposicao.gama, realce: im.exposicao.realce, janela: null };
}
// calibração do PRÓPRIO plano: 5 quadros no recorte/zoom dele (analisar.py --plano); cai na janela de 8 s do take se falhar
function calibrarPlano(trat, pf, p, m, fonteDur) {
  try {
    const vf = lutas.filtroPlano({ zoom: p.zoom, fx: p.fx, fy: p.fy, velocidade: 1 });
    const r = spawnSync('python', ['-X', 'utf8', path.join(__dirname, 'analisar.py'), '--plano', trat.arquivo, pf.id, abs(m.fontes[p.fonte].arquivo), String(p.in), String(fonteDur), vf],
      { encoding: 'utf8', maxBuffer: 1 << 24, env: { ...process.env, PYTHONPATH: __dirname } });
    const o = JSON.parse((r.stdout || '').trim().split(String.fromCharCode(10)).map(l => l.trim()).filter(l => l.startsWith('{')).pop());
    if (o.decisao) return { ...o.decisao, origem: `plano (${o.quadros} quadros)` };
  } catch (e) { /* cai na janela */ }
  return null;
}
function curvaExposicao(ex) {
  const g = ex.gama, r = ex.realce || 0;
  // gama (levanta/abaixa o meio) e ombro de realces: o branco máximo desce até 7 % quando a parede estoura
  // pé da curva levantado a 0,055 (≈ 14/255): o escuro nunca vira preto chapado (IG13: esmagado < 6) e o vinheta/grão do look não o esmagam
  return pontos(x => { const y = 0.055 + 0.945 * Math.pow(x, 1 / g); const ombro = x > 0.75 ? (x - 0.75) / 0.25 : 0; return y - 0.07 * r * ombro * ombro; });
}
function filtroPlanoTratado(p, pf, trfNome, dec) {
  const z = p.zoom || 1, fx = p.fx ?? 0.5, fy = p.fy ?? 0.5, v = p.velocidade || 1;
  const cw = Math.round(W / z / 2) * 2, ch = Math.round(H / z / 2) * 2, x = Math.round((W - cw) * fx), y = Math.round((H - ch) * fy);
  const im = pf.imagem, [gr, gg, gb] = dec.ganhos, f = [];
  f.push(`scale=${W}:${H}:force_original_aspect_ratio=increase`, `crop=${W}:${H}`, 'format=yuv420p');
  if (trfNome) f.push(`vidstabtransform=input=${trfNome}:smoothing=15:optzoom=1:interpol=bicubic`);
  // denoise ANTES da curva de exposição: a curva levanta o escuro e levantaria o ruído junto
  if (im.ruido.forca === 2) f.push('nlmeans=s=2.5:p=3:r=7'); else if (im.ruido.forca === 1) f.push('hqdn3d=2:1.5:3:3');
  f.push('format=gbrp', `colorchannelmixer=rr=${gr}:gg=${gg}:bb=${gb}`);
  if (dec.pele_magenta > 0) f.push(`selectivecolor=reds=0 ${dec.pele_magenta} 0 0:yellows=0 ${dec.pele_magenta} 0 0`);
  f.push(`curves=all='${curvaExposicao(dec)}':interp=pchip`, 'format=yuv420p');
  f.push(`crop=${cw}:${ch}:${x}:${y}`, `scale=${W}:${H}:flags=lanczos`, 'cas=0.35');
  if (v !== 1) f.push(`setpts=PTS/${v}`);
  f.push(`fps=${FPS}`, 'setsar=1', 'deband');
  return f.join(',');
}

// estabilização em duas passadas; o .trf fica em cache por (take, in, duração lida)
function estabilizar(p, m, pf) {
  const fonteDur = p.quadros / FPS * (p.velocidade || 1) + 0.5, nome = `${pf.id}_${p.in}_${fonteDur.toFixed(2)}.trf`;
  fs.mkdirSync(CACHE, { recursive: true });
  const dest = path.join(CACHE, nome);
  if (!fs.existsSync(dest)) {
    ff(['-ss', String(p.in), '-t', String(fonteDur), '-i', abs(m.fontes[p.fonte].arquivo), '-an', '-vf',
      `scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},format=yuv420p,vidstabdetect=shakiness=5:accuracy=15:result=${nome}`, '-f', 'null', '-'], CACHE);
  }
  return nome;
}

function montarImagem(planos, m, trab, trat) {
  const segs = [];
  planos.forEach((p, i) => {
    const saida = path.join(trab, `plano-${String(i + 1).padStart(2, '0')}.mp4`);
    if (p.tipo === 'imagem') { segmentoImagem(p, saida, trab); p.perfil = null; }
    else if (p.tipo === 'animacao') { segmentoAnimacao(p, saida, trab); p.perfil = null; }
    else {
      const pf = perfilDe(trat, m.fontes[p.fonte].arquivo);
      const fonteDur = p.quadros / FPS * (p.velocidade || 1);
      // plano < 1,5 s não é estabilizado: o suavizador (15 quadros de cada lado) não tem o que suavizar e só acrescenta tremor
      const trem = tremorDoTrecho(pf, p.in, fonteDur), estab = trem > ESTABILIZAR_PX && p.dur >= 1.5;
      const trf = estab ? estabilizar(p, m, pf) : null;
      p.perfil = pf.id; p.tremor_antes_px = Number(trem.toFixed(2)); p.estabilizado = estab; p.trf = trf;
      const cal = calibrarPlano(trat, pf, p, m, fonteDur);
      const dec = cal ? { ganhos: cal.ganhos, pele_magenta: cal.pele_magenta, gama: cal.gama, realce: cal.realce, janela: cal.origem } : { ...decisaoDoPlano(pf, p.in + fonteDur / 2), janela: 'janela de 8 s do take (calibração do plano falhou)' };
      p.tratamento = { ganhos: dec.ganhos, pele_magenta: dec.pele_magenta, gama: dec.gama, realce: dec.realce, janela_do_take: dec.janela, denoise: pf.imagem.ruido.forca };
      const render = (t) => ff(['-ss', String(p.in), '-t', String(fonteDur + 0.5), '-i', abs(m.fontes[p.fonte].arquivo), '-an',
        '-vf', filtroPlanoTratado(p, pf, t, dec), '-frames:v', String(p.quadros), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', saida], t ? CACHE : undefined);
      render(trf);
      if (estab) {
        // a estabilização só fica se de fato reduz o tremor no MESMO enquadramento (>= 10 %); senão o plano sai sem ela
        const dm = String(Math.max(0.5, p.dur - 0.1));
        const medir = (...a) => JSON.parse(execFileSync('python', ['-X', 'utf8', path.join(__dirname, 'medidas.py'), 'tremor', ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] })).rms_px;
        const depois = medir(saida, '0', dm), bruto = medir(abs(m.fontes[p.fonte].arquivo), String(p.in), dm, lutas.filtroPlano({ zoom: p.zoom, fx: p.fx, fy: p.fy, velocidade: 1 }));
        p.tremor_depois_px = Number(depois.toFixed(2)); p.tremor_bruto_enquadrado_px = Number(bruto.toFixed(2));
        if (depois > 1.0 && depois > bruto * 0.9) { render(null); p.estabilizado = false; p.trf = null; p.estabilizacao_revertida = `piorou ou não ajudou (${depois.toFixed(2)} px com, ${bruto.toFixed(2)} px sem)`; console.log(`plano ${i}: estabilização revertida — ${p.estabilizacao_revertida}`); }
      }
    }
    segs.push(saida);
  });
  fs.writeFileSync(path.join(trab, 'planos-lista.txt'), segs.map(p => `file '${path.basename(p)}'`).join('\n'));
  ff(['-f', 'concat', '-safe', '0', '-i', 'planos-lista.txt', '-c', 'copy', 'imagem.mp4'], trab);
  return path.join(trab, 'imagem.mp4');
}

// ---------- ASS: legenda dinâmica (com palavras-chave), destaques e textos ----------
const hms = (t) => { const s = Math.max(0, t), h = Math.floor(s / 3600), mi = Math.floor((s % 3600) / 60), x = s % 60; return `${h}:${String(mi).padStart(2, '0')}:${x.toFixed(2).padStart(5, '0')}`; };
const esc = (s) => String(s).replace(/[{}\\]/g, '').replace(/\n/g, ' ');
const corAss = (c) => { const h = String(c).replace(/^&H/i, '').replace(/&$/, ''); return `&H${h.slice(-6)}&`; };   // "&H002B2BE6" -> "&H2B2BE6&"

// Destaque: caixa alta, a mais pesada instalada (Segoe UI Black), largura <= 940 px. Uma linha se couber a 170 px; senão
// duas linhas balanceadas e o corpo cai até caber (piso 96 px).
const DEST = { y: 860, corpoMax: 170, corpoMin: 96, larguraMax: 920 };   // 920 = 940 menos o contorno de 10 px de cada lado
// `y` por destaque (ou `destaque_y` da montagem): em plano fechado o centro 860 cai no queixo do pregador; 1040 fica abaixo dele.
function layoutDestaque(texto, y = DEST.y) {
  const t = String(texto).toUpperCase().trim().replace(/\s+/g, ' '), pal = t.split(' ');
  const cand = [[t]];
  for (let k = 1; k < pal.length; k++) cand.push([pal.slice(0, k).join(' '), pal.slice(k).join(' ')]);
  let melhor = null;
  for (const linhas of cand) {
    const em = Math.max(...linhas.map(larguraEm)), corpo = Math.min(DEST.corpoMax, Math.floor(DEST.larguraMax / em));
    // maior corpo; em empate, menos linhas
    if (!melhor || corpo > melhor.corpo || (corpo === melhor.corpo && linhas.length < melhor.linhas.length)) melhor = { linhas, corpo, em };
  }
  if (melhor.corpo < DEST.corpoMin) throw new Error(`"${texto}" não cabe em 940 px com corpo >= ${DEST.corpoMin} (encurte o texto)`);
  const alt = melhor.linhas.length * melhor.corpo * 1.22;
  return { linhas: melhor.linhas, corpo: melhor.corpo, largura: Math.round(melhor.em * melhor.corpo), y, y_topo: Math.round(y - alt / 2), y_base: Math.round(y + alt / 2) };
}

// Legenda não pode passar de 960 px: pedaço largo (palavra-chave a 1,25x pesa) é dividido; palavra sozinha encolhe o corpo.
function larguraGrupo(pal, corpo, chaves) { return pal.reduce((s, p) => s + larguraEm(p.txt) * corpo * (chaves.has(norm(p.txt)) ? 1.25 : 1), 0) + Math.max(0, pal.length - 1) * LARG[' '] * corpo; }
function ajustarGrupos(grupos, corpo, chaves, lim = 960) {
  const saida = [];
  const rec = (pal) => {
    if (pal.length > 1 && larguraGrupo(pal, corpo, chaves) > lim) {
      let k = 1, melhor = Infinity;
      for (let j = 1; j < pal.length; j++) { const d = Math.abs(larguraGrupo(pal.slice(0, j), corpo, chaves) - larguraGrupo(pal.slice(j), corpo, chaves)); if (d < melhor) { melhor = d; k = j; } }
      rec(pal.slice(0, k)); rec(pal.slice(k));
    } else saida.push({ ini: pal[0].ini, fim: pal[pal.length - 1].fim, palavras: pal, fs: Math.min(corpo, Math.floor(corpo * lim / Math.max(1, larguraGrupo(pal, corpo, chaves)))) });
  };
  for (const g of grupos) { rec(g.palavras); saida[saida.length - 1].fim = Math.max(saida[saida.length - 1].fim, g.fim); }
  return saida;
}

function subtrair([a, b], janelas) {
  let partes = [[a, b]];
  for (const [ja, jb] of janelas) partes = partes.flatMap(([x, y]) => (y <= ja || x >= jb) ? [[x, y]] : [[x, Math.min(y, ja)], [Math.max(x, jb), y]].filter(([u, v]) => v - u > 0.03));
  return partes;
}

function escreverAss(destino, grupos, m, destaquesLay) {
  const L = m.legenda || {}, y = L.y ?? 1180, corpo = L.corpo ?? 88, acento = L.acento ?? ACENTO, claro = '&H00FFFFFF';
  const chaves = new Set((m.palavras_chave || []).map(norm));
  const janelas = (m.destaques || []).map(d => [d.de, d.ate]);
  const estilos = [
    `Style: D,Segoe UI Black,${corpo},${claro},&H000000FF,&H00000000,&HB4000000,-1,0,0,0,100,100,0,0,1,9,4,2,0,0,0,1`,
    'Style: T,Segoe UI Black,74,&H00FFFFFF,&H000000FF,&H8C000000,&H00000000,-1,0,0,0,100,100,0,0,3,18,0,8,90,90,0,1',
    'Style: S,Segoe UI Semibold,50,&H00FFFFFF,&H000000FF,&H8C000000,&H00000000,0,0,0,0,100,100,0,0,3,14,0,8,90,90,0,1',
    `Style: G,Segoe UI Black,${DEST.corpoMax},&H00FFFFFF,&H000000FF,&H00000000,&HA0000000,-1,0,0,0,100,100,0,0,1,6,3,5,0,0,0,1`];   // contorno 6 (era 10): menos cara de modelo pronto
  const ev = [];
  for (const g of grupos) {
    for (let i = 0; i < g.palavras.length; i++) {
      const p = g.palavras[i], fim = i === g.palavras.length - 1 ? g.fim : g.palavras[i + 1].ini;
      if (fim <= p.ini + 0.01) continue;
      const texto = g.palavras.map((q, j) => {
        const chave = chaves.has(norm(q.txt)), c = (j === i || chave) ? acento : claro;
        return chave ? `{\\c${c}\\fscx125\\fscy125}${esc(q.txt)}{\\c${claro}\\fscx100\\fscy100}` : `{\\c${c}}${esc(q.txt)}{\\c${claro}}`;
      }).join(' ');
      const fsz = g.fs < corpo ? `\\fs${g.fs}` : '';
      // só o primeiro evento do pedaço anima; destaque na tela apaga a legenda (não disputa)
      subtrair([p.ini, fim], janelas).forEach(([a, b], k) => {
        const entrada = i === 0 && k === 0 && a === p.ini ? '\\fscx88\\fscy88\\t(0,110,\\fscx100\\fscy100)' : '';
        ev.push(`Dialogue: 0,${hms(a)},${hms(b)},D,,0,0,0,,{\\pos(${W / 2},${y})${fsz}${entrada}}${texto}`);
      });
    }
  }
  (m.textos || []).forEach(x => ev.push(`Dialogue: 1,${hms(x.de)},${hms(x.ate)},${x.estilo === 'tarja' ? 'S' : 'T'},,0,0,0,,{\\pos(${W / 2},${x.y ?? 330})\\fad(120,160)}${String(x.texto).replace(/[{}\\]/g, '').replace(/\n/g, '\\N')}`));
  (m.destaques || []).forEach((d, i) => {
    const lay = destaquesLay[i], cor = corAss(d.cor || acento);
    ev.push(`Dialogue: 2,${hms(d.de)},${hms(d.ate)},G,,0,0,0,,{\\an5\\pos(${W / 2},${lay.y})\\fs${lay.corpo}\\c${cor}\\fscx115\\fscy115\\t(0,200,\\fscx100\\fscy100)\\fad(0,150)}${lay.linhas.map(esc).join('\\N')}`);
  });
  fs.writeFileSync(destino,
    `[Script Info]\nScriptType: v4.00+\nPlayResX: ${W}\nPlayResY: ${H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n` +
    `[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n${estilos.join('\n')}\n\n` +
    `[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n${ev.join('\n')}\n`, 'utf8');
}

// ---------- legenda "vermelho-gigante" (referência Dd_9u, pedido do usuário em 2026-10-27) ----------
// Duas camadas, ambas só com a palavra no instante em que é dita (é legenda, não tarja: FC7 continua valendo):
//   fundo  — palavra-chave em VERMELHO gigante (Anton), 1 a 3 palavras, enche a largura e passa ATRÁS do pregador
//            (máscara da pessoa por recorte.py); nos planos sem câmera fica no alto, acima da caixa da ilustração
//   frente — as outras palavras em BRANCO grande (Archivo Black), reveladas palavra a palavra, com entrada em escala
const FONTES = path.join(__dirname, 'fontes');
const LF = JSON.parse(fs.readFileSync(path.join(FONTES, 'larguras.json'), 'utf8'));
const larguraF = (fonte, txt) => [...semAcento(txt)].reduce((s, c) => s + (LF[fonte][c] ?? LF[fonte]['n']), 0);
// o libass dimensiona \fs pela altura usWinAscent+usWinDescent: corpo em px (o em) = fs / _fator_ass. Sem isso o Anton sai a 58%
// do tamanho calculado (primeiro teste de 2026-10-27: "POSTO" ocupou 60% da largura e sumiu atrás da cabeça)
const fsAss = (fonte, corpo) => Math.round(corpo * LF[fonte]._fator_ass);
const VG = { vermelho: '&H1A14D7&', branco: '&HFFFFFF&', larguraMax: 1000, corpoMaxV: 620, capMax: 820, capMaxImagem: 290,
  yVImagem: 425, corpoB: 112, corpoMinB: 72, larguraB: 980, yB: 1180, minV: 0.6, maxV: 2.4,
  fscyMax: 230, entre: 1.05, topoMin: 120, folgaCabeca: 24, capMaxAcima: 620, capMinAcima: 200 };
const capsV = (s) => String(s).toUpperCase().replace(/[^\p{L}\p{N} ]/gu, '').trim();

// janelas em que a imagem não é de câmera (ilustração/animação): ali o vermelho vai ao alto e não há recorte de pessoa
function janelasSemCamera(planos) { return planos.filter(p => p.tipo === 'imagem' || p.tipo === 'animacao').map(p => [p.t, r3(p.t + p.dur)]); }

// palavras-chave (entrada pode ter frase de até 3 palavras) → eventos vermelhos no tempo da fala
function eventosVermelhos(grupos, m, planos) {
  const frases = (m.palavras_chave || []).map(k => String(k).split(/\s+/).map(norm).filter(Boolean)).filter(f => f.length).sort((a, b) => b.length - a.length);
  const todas = grupos.flatMap((g, gi) => g.palavras.map(p => ({ ...p, gi })));
  const usados = new Set(), ev = [];
  for (let i = 0; i < todas.length; i++) {
    if (usados.has(i)) continue;
    const f = frases.find(fr => fr.every((x, k) => todas[i + k] && norm(todas[i + k].txt) === x));
    if (!f) continue;
    const pal = todas.slice(i, i + f.length); pal.forEach((_, k) => usados.add(i + k));
    const g = grupos[pal[pal.length - 1].gi];
    ev.push({ idx: [...Array(f.length).keys()].map(k => i + k), texto: capsV(pal.map(p => p.txt).join(' ')), de: pal[0].ini, ate: Math.min(pal[0].ini + VG.maxV, Math.max(g.fim, pal[0].ini + VG.minV)) });
  }
  ev.forEach((e, k) => { if (ev[k + 1] && e.ate > ev[k + 1].de - 0.02) e.ate = ev[k + 1].de - 0.02; e.de = r3(e.de); e.ate = r3(e.ate); });
  const semCam = janelasSemCamera(planos);
  return { eventos: ev.map(e => ({ ...e, em_imagem: semCam.some(([a, b]) => e.de >= a - 0.02 && e.de < b) })), usados };
}

// medidas de um bloco vermelho que cabe em `wmax` px: corpo (em, px), esticamento vertical e altura de maiúscula por linha
function medirVermelho(linhas, wmax, capMax) {
  const cap = LF.Anton._altura_maiuscula, n = linhas.length, em = Math.max(...linhas.map(l => larguraF('Anton', l)));
  let corpo = Math.min(VG.corpoMaxV, Math.floor(wmax / em));
  const fscy = Math.max(100, Math.min(VG.fscyMax, Math.floor(100 * capMax / (corpo * cap * (n + (n - 1) * (VG.entre - 1))))));
  const altLinha = () => corpo * cap * fscy / 100, alt = () => altLinha() * (n + (n - 1) * (VG.entre - 1));
  if (alt() > capMax) corpo = Math.floor(corpo * capMax / alt());
  return { linhas, corpo, fscy, w: Math.round(em * corpo), alt: Math.round(alt()), altLinha: altLinha() };
}

// fração da caixa (x0..x1, y0..y1 em px) que NÃO é pessoa, pela grade média da máscara (ocupacao.py, células de 20 px)
function visivelNaGrade(grade, x0, x1, y0, y1) {
  if (!grade) return 1;
  const c0 = Math.max(0, Math.floor(x0 / 20)), c1 = Math.min(53, Math.ceil(x1 / 20) - 1), l0 = Math.max(0, Math.floor(y0 / 20)), l1 = Math.min(95, Math.ceil(y1 / 20) - 1);
  let s = 0, n = 0;
  for (let l = l0; l <= l1; l++) for (let c = c0; c <= c1; c++) { s += grade[l][c]; n++; }
  return n ? 1 - s / n : 1;
}

// topo da pessoa (px) na janela: primeira linha da grade "maximo" (percentil 95 no tempo) com célula acima de 0,3
function topoPessoa(maximo) {
  if (!maximo) return null;
  const l = maximo.findIndex(linha => linha.some(v => v > 0.3));
  return l < 0 ? null : l * 20;
}

// posição da palavra vermelha, sempre centrada e com a maior letra que cabe em 1000 px.
// Na ilustração: faixa do alto, acima da caixa. Na câmera: ACIMA DA CABEÇA do pregador (pedido do usuário em 2026-10-27,
// "a palavra BANQUETE parece que está atravessando o pastor... quero que esteja acima da sua cabeça"): a base do bloco fica
// `folgaCabeca` px acima do topo da pessoa medido na máscara, e o topo não sobe além de `topoMin`. Se o espaço acima da cabeça
// for menor que `capMinAcima` (plano fechado), a palavra mantém essa altura mínima encostada no alto e a parte que encosta no
// cabelo passa por trás (máscara); nunca vai na frente da pessoa nem atravessa o corpo.
// Histórico: a versão do mesmo dia escolhia a caixa de maior área visível atrás do corpo (centro/lados) e, abaixo de 50%
// visível, punha a palavra na frente; foi recusada pela impressão de a palavra cortar o pastor ao meio
function layoutVermelho(texto, emImagem, grade) {
  const pal = texto.split(' '), cand = [[texto]];
  if (pal.length > 1) for (let k = 1; k < pal.length; k++) cand.push([pal.slice(0, k).join(' '), pal.slice(k).join(' ')]);
  if (pal.length > 2) cand.push(pal);
  const topoP = emImagem ? null : topoPessoa(grade && grade.maximo);
  let capMax, base, encosta = false;
  if (emImagem) { capMax = VG.capMaxImagem; base = VG.yVImagem + capMax / 2; }
  else if (topoP == null) { capMax = VG.capMaxAcima; base = VG.topoMin + capMax; }
  else {
    base = topoP - VG.folgaCabeca; capMax = Math.min(VG.capMaxAcima, base - VG.topoMin);
    if (capMax < VG.capMinAcima) { capMax = VG.capMinAcima; base = VG.topoMin + capMax; encosta = true; }
  }
  const md = cand.map(linhas => medirVermelho(linhas, VG.larguraMax, capMax)).sort((a, b) => b.w * b.alt - a.w * a.alt)[0];
  // na ilustração o bloco é centrado na faixa; na câmera, a base encosta na cabeça (a palavra "pousa" sobre ela)
  const y1 = emImagem ? Math.round(base - (capMax - md.alt) / 2) : Math.round(base), y0 = y1 - md.alt;
  const x0 = W / 2 - md.w / 2, x1 = W / 2 + md.w / 2;
  return { ...md, x: W / 2, y: Math.round((y0 + y1) / 2), x0: Math.round(x0), x1: Math.round(x1), y_topo: Math.round(y0), y_base: y1, lado: 'centro',
    topo_pessoa: topoP, encosta_na_cabeca: encosta, visivel: Number(visivelNaGrade(grade && grade.media, x0, x1, y0, y1).toFixed(3)),
    posicao: emImagem ? 'ilustracao' : 'acima', em_imagem: emImagem };
}

// eventos ASS de um bloco vermelho: uma linha por evento, cada uma no centro da sua maiúscula (o entrelinhas do Anton esticado
// pelo \N seria de quase o dobro da letra), com entrada em escala de 106% em 90 ms
function assVermelho(e, camada) {
  const sy = e.fscy, pop = `\\fscx106\\fscy${Math.round(sy * 1.06)}\\t(0,90,\\fscx100\\fscy${sy})`;
  return e.linhas.map((l, i) => {
    const yc = Math.round(e.y_topo + e.altLinha * (i * VG.entre + 0.5));
    return `Dialogue: ${camada},${hms(e.de)},${hms(e.ate)},V,,0,0,0,,{\\an5\\pos(${e.x},${yc})\\fs${fsAss('Anton', e.corpo)}\\fscy${sy}${pop}}${esc(l)}`;
  });
}

// grupos brancos: sem as palavras que estão em vermelho; o corpo cai até caber em 980 px (piso 72), senão o grupo se divide
function gruposBrancos(grupos, usados) {
  let k = 0; const out = [];
  for (const g of grupos) {
    const pal = g.palavras.map(p => ({ ...p, vermelha: usados.has(k++) }));
    const rec = (ps) => {
      const vis = ps.filter(p => !p.vermelha);
      const larg = (c) => vis.reduce((s, p) => s + larguraF('Archivo Black', p.txt) * c, 0) + Math.max(0, vis.length - 1) * LF['Archivo Black'][' '] * c;
      const corpo = vis.length ? Math.min(VG.corpoB, Math.floor(VG.corpoB * VG.larguraB / Math.max(1, larg(VG.corpoB)))) : VG.corpoB;
      if (vis.length > 1 && corpo < VG.corpoMinB) { const m = Math.ceil(ps.length / 2); rec(ps.slice(0, m)); rec(ps.slice(m)); return; }
      out.push({ ini: ps[0].ini, fim: ps[ps.length - 1].fim, palavras: ps, corpo });
    };
    rec(pal);
    out[out.length - 1].fim = Math.max(out[out.length - 1].fim, g.fim);
  }
  return out;
}

function cabecalhoAss(estilos) {
  return `[Script Info]\nScriptType: v4.00+\nPlayResX: ${W}\nPlayResY: ${H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n` +
    `[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n${estilos.join('\n')}\n\n` +
    `[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n`;
}

// precisa de trabalho/video-limpo.mp4 (a máscara é tirada dele). Devolve eventos com posição, o recorte e o total de brancos
function escreverAssVermelhoGigante(trab, grupos, m, planos) {
  const ev = eventosVermelhos(grupos, m, planos), usados = ev.usados;
  const naCamera = ev.eventos.filter(e => !e.em_imagem);
  const recorte = naCamera.length ? mascaraPessoa(trab, ev.eventos, planos) : null;
  const grades = naCamera.length ? ocupacaoPessoa(trab, naCamera) : [];
  const eventos = ev.eventos.map(e => ({ ...e, ...layoutVermelho(e.texto, e.em_imagem, e.em_imagem ? null : grades[naCamera.indexOf(e)]) }));
  const fundo = eventos.filter(e => e.posicao !== 'frente').flatMap(e => assVermelho(e, 0));
  const brancos = gruposBrancos(grupos, usados), frente = eventos.filter(e => e.posicao === 'frente').flatMap(e => assVermelho(e, 0));
  for (const g of brancos) {
    const vis = g.palavras.filter(p => !p.vermelha);
    vis.forEach((p, i) => {
      const fim = i === vis.length - 1 ? g.fim : vis[i + 1].ini;
      if (fim <= p.ini + 0.01) return;
      // revela palavra a palavra; só a palavra que acabou de entrar anima (escala 78 → 100 em 90 ms)
      const txt = vis.slice(0, i + 1).map((q, j) => j === i ? `{\\fscx78\\fscy78\\t(0,90,\\fscx100\\fscy100)}${esc(q.txt)}` : esc(q.txt)).join(' ');
      frente.push(`Dialogue: 1,${hms(p.ini)},${hms(fim)},B,,0,0,0,,{\\an5\\pos(${W / 2},${VG.yB})\\fs${fsAss('Archivo Black', g.corpo)}}${txt}`);
    });
  }
  (m.textos || []).forEach(x => frente.push(`Dialogue: 2,${hms(x.de)},${hms(x.ate)},T,,0,0,0,,{\\pos(${W / 2},${x.y ?? 330})\\fad(120,160)}${String(x.texto).replace(/[{}\\]/g, '').replace(/\n/g, '\\N')}`));
  const fsV = fsAss('Anton', VG.corpoMaxV), fsB = fsAss('Archivo Black', VG.corpoB);
  const estV = `Style: V,Anton,${fsV},&H00${VG.vermelho.slice(2, 8)},&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1`;
  fs.writeFileSync(path.join(trab, 'legenda-fundo.ass'), cabecalhoAss([estV]) + fundo.join('\n') + '\n', 'utf8');
  fs.writeFileSync(path.join(trab, 'legenda-frente.ass'), cabecalhoAss([estV,
    `Style: B,Archivo Black,${fsB},&H00FFFFFF,&H000000FF,&H64000000,&H8C000000,0,0,0,0,100,100,0,0,1,4,3,5,0,0,0,1`,
    `Style: T,Archivo Black,${fsAss('Archivo Black', 74)},&H00FFFFFF,&H000000FF,&H8C000000,&H00000000,0,0,0,0,100,100,0,0,3,18,0,8,90,90,0,1`]) + frente.join('\n') + '\n', 'utf8');
  return { eventos, brancos: brancos.length, recorte, atras: eventos.some(e => e.posicao === 'acima') };
}

// máscara da pessoa só nas janelas vermelhas sobre câmera (recorte.py). Se as janelas e o video-limpo não mudaram desde a
// última máscara, ela é reaproveitada (o recorte em CPU é a etapa mais lenta da peça)
function mascaraPessoa(trab, eventos, planos) {
  const jan = eventos.filter(e => !e.em_imagem).map(e => [r3(Math.max(0, e.de - 0.05)), r3(e.ate + 0.05)]);
  const cfg = path.join(trab, 'recorte-janelas.json'), saida = path.join(trab, 'mascara-pessoa.mp4'), info = path.join(trab, 'recorte-info.json');
  const conteudo = JSON.stringify({ fps: FPS, w: W, h: H, janelas: jan, sem_pessoa: janelasSemCamera(planos) });
  const limpo = fs.statSync(path.join(trab, 'video-limpo.mp4')).mtimeMs;
  const normal = (s) => { const o = JSON.parse(s); return JSON.stringify([o.fps, o.w, o.h, o.janelas.map(j => j.map(r3)), (o.sem_pessoa || []).map(j => j.map(r3))]); };
  if (fs.existsSync(saida) && fs.existsSync(info) && fs.existsSync(cfg) && normal(fs.readFileSync(cfg, 'utf8')) === normal(conteudo) && fs.statSync(saida).mtimeMs > limpo)
    return { ...JSON.parse(fs.readFileSync(info, 'utf8')), reaproveitada: true };
  fs.writeFileSync(cfg, conteudo);
  const r = spawnSync('python', ['-X', 'utf8', path.join(__dirname, 'recorte.py'), path.join(trab, 'video-limpo.mp4'), saida, cfg],
    { encoding: 'utf8', maxBuffer: 1 << 24 });
  if (r.status !== 0) throw new Error('recorte.py falhou: ' + String(r.stderr || '').slice(-600));
  const res = JSON.parse((r.stdout || '').trim().split('\n').filter(l => l.startsWith('{')).pop());
  fs.writeFileSync(info, JSON.stringify(res));
  return res;
}

// grade média da pessoa (ocupacao.py) na janela de cada palavra vermelha sobre câmera, para escolher onde ela fica visível
function ocupacaoPessoa(trab, eventos) {
  const cfg = path.join(trab, 'ocupacao-janelas.json');
  fs.writeFileSync(cfg, JSON.stringify({ fps: FPS, janelas: eventos.map(e => [e.de, e.ate]) }));
  const r = spawnSync('python', ['-X', 'utf8', path.join(__dirname, 'ocupacao.py'), path.join(trab, 'mascara-pessoa.mp4'), cfg], { encoding: 'utf8', maxBuffer: 1 << 26 });
  if (r.status !== 0) throw new Error('ocupacao.py falhou: ' + String(r.stderr || '').slice(-600));
  return JSON.parse(r.stdout).janelas;
}

// ---------- trilha e mix ----------
function gerarBruta(m, trab, dur) {
  const t = m.trilha || {};
  if (t.arquivo) return { arquivo: abs(t.arquivo), gerada: false, estilo: 'arquivo do cliente' };
  const g = t.gerar || {}, estilo = g.estilo || 'adoracao', bruta = path.join(trab, 'trilha-bruta.wav');
  if (estilo === 'adoracao') gerarTrilhaAdoracao(bruta, dur, { bpm: g.bpm ?? 72, tom: g.tom ?? 'D', seed: g.seed ?? 3 });
  else if (estilo === 'manifesto') gerarTrilha(bruta, dur, { bpm: g.bpm ?? 84, seed: g.seed ?? 7 });
  else gerarTrilhaEstilo(bruta, dur, { estilo, bpm: g.bpm, seed: g.seed ?? 7 });
  return { arquivo: bruta, gerada: true, estilo };
}

function compensacaoLook(eq) {
  const out = ff(['-f', 'lavfi', '-i', `color=c=0xBEBEBE:s=64x64:d=0.1,format=yuv420p,${eq},format=rgb24`, '-frames:v', '1', '-f', 'rawvideo', '-']);
  let r = 0, g = 0, b = 0; const n = out.length / 3;
  for (let i = 0; i < out.length; i += 3) { r += out[i]; g += out[i + 1]; b += out[i + 2]; }
  r /= n; g /= n; b /= n;
  return [g / r, 1, g / b].map(v => Number(v.toFixed(4)));
}

// look do cliente (`cor` da montagem) como lista de filtros; serve ao compor e ao louvor-montar.js
function cadeiaCor(m) {
  const corM = { ...(m.cor || {}) }; if (corM.grao > 2) corM.grao = 2;
  if (corM.quente) { console.log(`aviso: cor.quente=${corM.quente} ignorado com tratamento (o IG12 exige neutro cinza; a pele já é levada ao eixo pelo perfil)`); delete corM.quente; }
  const cor = lutas.filtroCor(corM).split(','), ig = cor.findIndex(x => x.startsWith('noise'));
  if (ig >= 0) cor.splice(ig, 0, 'format=yuv420p');
  // o `eq` do look (saturation < 1) deixa um cinza com tinta (R-G ~ -2, B-G ~ -3): mede o desvio num cinza de luma de parede e
  // devolve o ganho que o anula logo depois do eq, para o neutro sair neutro (IG12)
  const ie = cor.findIndex(x => x.startsWith('eq=')), compLook = ie >= 0 ? compensacaoLook(cor[ie]) : null;
  if (compLook) cor.splice(ie + 1, 0, 'format=gbrp', `colorchannelmixer=rr=${compLook[0]}:gg=1:bb=${compLook[2]}`, 'format=yuv420p');
  return { cor, compLook };
}

function jsonDoLoudnorm(stderr) { const i = stderr.lastIndexOf('{'), j = stderr.lastIndexOf('}'); return JSON.parse(stderr.slice(i, j + 1)); }

// voz na frente, trilha N LU abaixo comprimida pela voz; a trilha segue durante o preto final e faz fade-out nele.
function mixar(m, voz, trab, durVoz, pre) {
  const total = durVoz + pre, lu = (m.trilha && m.trilha.lu_abaixo_da_voz) ?? 12;
  const b = gerarBruta(m, trab, total + 2);
  const trilha = path.join(trab, 'trilha.wav');
  // fade-out ao longo do final preto (se não houver preto, 1,2 s antes do fim, como lutas)
  const fo = pre > 0.2 ? `afade=t=out:st=${durVoz.toFixed(3)}:d=${pre.toFixed(3)}:curve=qsin` : `afade=t=out:st=${(total - 1.2).toFixed(3)}:d=1.2`;
  ff(['-i', b.arquivo, '-t', String(total), '-af', `loudnorm=I=${-16 - lu}:TP=-6:LRA=11,afade=t=in:d=0.8,${fo}`, '-ar', String(SR), '-ac', '2', trilha]);
  const bruto = path.join(trab, 'mix-bruto.wav');
  ff(['-i', voz, '-i', trilha, '-filter_complex',
    `[0:a]apad=whole_dur=${total.toFixed(3)},aformat=channel_layouts=stereo,asplit=2[v][sc];` +
    '[1:a][sc]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=400:makeup=1[t];' +
    '[v][t]amix=inputs=2:duration=first:normalize=0', '-t', total.toFixed(3), '-ar', String(SR), bruto]);
  // normalização em dois passos (linear): −14 LUFS com folga de pico para o AAC
  const p1 = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', bruto, '-af', 'loudnorm=I=-14:TP=-2:LRA=11:print_format=json', '-f', 'null', '-'], { encoding: 'utf8' });
  const j = jsonDoLoudnorm(p1.stderr || '');
  const mix = path.join(trab, 'mix.wav');
  ff(['-i', bruto, '-af', `loudnorm=I=-14:TP=-2:LRA=11:measured_I=${j.input_i}:measured_LRA=${j.input_lra}:measured_TP=${j.input_tp}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`, '-ar', String(SR), mix]);
  return { mix, lu, ...b };
}

// final.mp4 = video-limpo + legenda(s) + transições animadas + mix. Com "vermelho-gigante": vermelho de fundo (atrás da pessoa
// pela máscara) → transições → branco e vermelho "na frente". Transição em alfa entra como -itsoffset, centrada no corte
function comporFinal(m, trab, fin, vg, mix, total) {
  const trans = (m.transicoes || []).map(x => ({ ...x, dur: x.dur ?? 0.6 }));
  const entTrans = trans.flatMap(x => ['-itsoffset', Math.max(0, x.t - x.dur / 2).toFixed(3), '-i', abs(x.arquivo)]);
  const fontsdir = path.relative(trab, FONTES).split(path.sep).join('/');
  let grafo;
  if (vg) {
    const recorte = vg.recorte && vg.atras, entMasc = recorte ? ['-i', 'mascara-pessoa.mp4'] : [];
    const baseT = recorte ? 3 : 2;
    let g = recorte
      ? `[0:v]split[a][b];[a]subtitles=legenda-fundo.ass:fontsdir=${fontsdir}[bg];[2:v]format=gray[mk];[b][mk]alphamerge[p];[bg][p]overlay=format=auto[c0]`
      : `[0:v]subtitles=legenda-fundo.ass:fontsdir=${fontsdir}[c0]`;
    let ult = 'c0';
    trans.forEach((_, k) => { g += `;[${ult}][${baseT + k}:v]overlay=eof_action=pass:format=auto[tr${k}]`; ult = `tr${k}`; });
    grafo = { args: [...entMasc, ...entTrans], filtro: `${g};[${ult}]subtitles=legenda-frente.ass:fontsdir=${fontsdir}[v]` };
  } else {
    let g = '', ult = '0:v';
    trans.forEach((_, k) => { g += `${g ? ';' : ''}[${ult}][${2 + k}:v]overlay=eof_action=pass:format=auto[tr${k}]`; ult = `tr${k}`; });
    grafo = { args: entTrans, filtro: `${g ? g + ';' : ''}[${ult}]subtitles=legenda.ass[v]` };
  }
  ff(['-i', 'video-limpo.mp4', '-i', mix, ...grafo.args, '-filter_complex', grafo.filtro,
    '-map', '[v]', '-map', '1:a', '-t', total.toFixed(3), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-ar', String(SR), '-movflags', '+faststart', path.join(fin, 'final.mp4')], trab);
  return trans;
}

const registroLegendaVG = (estilo, grupos, vg) => ({ estilo, y: VG.yB, corpo: VG.corpoB, pedacos: grupos.length, pedacos_brancos: vg.brancos,
  fonte_branca: 'Archivo Black (OFL, fontes/)', fonte_vermelha: 'Anton (OFL, fontes/)', cor_vermelha: VG.vermelho, recorte_pessoa: vg.recorte,
  posicao_vermelho: 'acima da cabeça: base a ' + VG.folgaCabeca + ' px do topo da pessoa medido na máscara (ocupacao.py, percentil 95), topo ≥ ' + VG.topoMin + ' px; plano fechado: altura mínima ' + VG.capMinAcima + ' px encostada no alto, cabelo por cima (máscara)' });
const registroVermelhas = (vg) => vg.eventos.map(e => ({ texto: e.texto, linhas: e.linhas, de: e.de, ate: e.ate, corpo: e.corpo, fs_ass: fsAss('Anton', e.corpo), fscy: e.fscy,
  x: e.x, y: e.y, x0: e.x0, x1: e.x1, y_topo: e.y_topo, y_base: e.y_base, posicao: e.posicao, topo_pessoa: e.topo_pessoa, encosta_na_cabeca: e.encosta_na_cabeca, visivel: e.visivel, atras_da_pessoa: e.posicao === 'acima' }));

// nível (RMS, dB) de cada palavra falada na voz tratada final (voz.wav, já normalizada): é o que o IG18 confere. Palavras com menos
// de 120 ms ficam de fora (o RMS de uma sílaba curta não diz nada sobre se dá para ouvir)
function niveisPorPalavra(vozWav, grupos) {
  const x = pcmMono(vozWav);
  return grupos.flatMap(g => g.palavras).filter(p => p.fim - p.ini >= 0.12)
    .map(p => ({ txt: p.txt, t: r3(p.ini), dur: r3(p.fim - p.ini), db: Number(dbRms(x, Math.max(0, Math.floor(p.ini * SR)), Math.min(x.length, Math.floor(p.fim * SR))).toFixed(1)) }));
}

// --so-legenda: refaz só a legenda e o final sobre o video-limpo e o mix que já existem (mesma montagem, mesmos planos).
// --so-voz: o mesmo, mas antes refaz a voz (cadeia de tratamento) e o mix. Serve para trocar legenda ou tratamento de voz sem
// re-tratar a imagem; o registro da peça é atualizado só nos campos de legenda e de voz
function soLegenda(m, peca, planos, total, soVoz = false, durVoz = 0, pre = 0) {
  const modo = soVoz ? '--so-voz' : '--so-legenda';
  const trab = path.join(peca, 'trabalho'), fin = path.join(peca, 'final'), reg = path.join(peca, 'registro');
  const pcArq = path.join(reg, 'plano-cortes.json');
  for (const f of [path.join(trab, 'video-limpo.mp4'), path.join(trab, 'mix.wav'), pcArq]) if (!fs.existsSync(f)) { console.error(`${modo} precisa de ${path.relative(RAIZ, f)} (rode a peça inteira antes)`); process.exit(1); }
  const pc = JSON.parse(fs.readFileSync(pcArq, 'utf8'));
  if (Math.abs(pc.duracao - total) > 0.05) { console.error(`${modo}: a montagem mudou (duração ${r3(total)} s, registro ${pc.duracao} s); rode a peça inteira`); process.exit(1); }
  if ((m.legenda || {}).estilo && m.legenda.estilo !== 'vermelho-gigante') { console.error(`${modo} só serve à legenda vermelho-gigante`); process.exit(1); }
  if ((m.destaques || []).length) { console.error('legenda vermelho-gigante não convive com "destaques"'); process.exit(1); }
  const grupos = agrupar(palavrasDaPeca(m), { maxPalavras: 3, maxChars: 16, pausa: 0.45 });
  escreverSrt(grupos, path.join(fin, 'final.srt'));
  let mix = path.join(trab, 'mix.wav'), vz = null, mx = null;
  if (soVoz) { vz = montarVoz(m, trab, carregarTratamento(m)); mx = mixar(m, vz.voz, trab, durVoz, pre); mix = mx.mix; }
  const vg = escreverAssVermelhoGigante(trab, grupos, m, planos);
  const trans = comporFinal(m, trab, fin, vg, mix, total);
  Object.assign(pc, { legenda: registroLegendaVG('vermelho-gigante', grupos, vg), vermelhas: registroVermelhas(vg), transicoes: trans,
    palavras_chave: m.palavras_chave || [], destaques: [], texto_falado: textoCorrido(grupos), legenda_refeita: { em: new Date().toISOString(), modo } });
  if (soVoz) {
    pc.tratamento = { ...pc.tratamento, voz_cadeia: vz.perfis };
    pc.trilha = { ...pc.trilha, lu_abaixo_da_voz: mx.lu };
    pc.voz_refeita = { em: new Date().toISOString(), blocos_suaves: vz.perfis.map((p, i) => p.suave ? i : null).filter(i => i !== null) };
  }
  pc.voz_palavras = niveisPorPalavra(path.join(trab, 'voz.wav'), grupos);
  fs.writeFileSync(pcArq, JSON.stringify(pc, null, 1));
  if (soVoz) { const ad = spawnSync('node', [path.join(__dirname, 'antes-depois.js'), peca], { encoding: 'utf8' }); console.log((ad.stdout || '').trim() || ('antes-depois falhou: ' + (ad.stderr || '').slice(-400))); }
  const pos = vg.eventos.map(e => `${e.texto}(${e.posicao} ${e.y_topo}–${e.y_base}${e.encosta_na_cabeca ? ' encosta' : ''})`).join(' ');
  console.log(`ok (${modo.slice(2)}): ${path.relative(RAIZ, path.join(fin, 'final.mp4'))} · ${grupos.length} pedaços${soVoz ? ' · blocos suaves: ' + (pc.voz_refeita.blocos_suaves.join(',') || 'nenhum') : ''} · vermelhas: ${pos}`);
}

function main() {
  const arq = process.argv[2];
  if (!arq) { console.error('uso: node producao/video/igreja/compor.js <peça>/montagem.json [--so-legenda | --so-voz]'); process.exit(2); }
  const montagem = abs(arq), peca = path.dirname(montagem);
  const m = JSON.parse(fs.readFileSync(montagem, 'utf8'));
  const { erros, durVoz } = validar(m);
  if (erros.length) { console.error('montagem recusada:\n  - ' + erros.join('\n  - ')); process.exit(1); }
  const pre = m.final_preto ?? 0.8, total = durVoz + pre;
  const trab = path.join(peca, 'trabalho'), fin = path.join(peca, 'final'), reg = path.join(peca, 'registro');
  [trab, fin, reg].forEach(d => fs.mkdirSync(d, { recursive: true }));

  const planos = resolverPlanos(m);
  if (process.argv.includes('--so-legenda')) return soLegenda(m, peca, planos, total);
  if (process.argv.includes('--so-voz')) return soLegenda(m, peca, planos, total, true, durVoz, pre);
  console.log(`compondo ${m.chave}: ${m.voz.length} blocos de voz, ${planos.length} planos, voz ${durVoz.toFixed(2)} s + preto ${pre} s`);
  let trat;
  try { trat = carregarTratamento(m); } catch (e) { console.error(e.message); process.exit(1); }
  const vz = montarVoz(m, trab, trat), voz = vz.voz;
  const img = montarImagem(planos, m, trab, trat);

  // legenda: "vermelho-gigante" (padrão da igreja desde 2026-10-27) ou "simples" (a de antes, num ASS só)
  const L = m.legenda || {}, estilo = L.estilo || 'vermelho-gigante', corpo = L.corpo ?? 88, chaves = new Set((m.palavras_chave || []).map(norm));
  const lay = (m.destaques || []).map(d => layoutDestaque(d.texto, d.y ?? m.destaque_y ?? DEST.y));
  let grupos, vg = null;
  if (estilo === 'vermelho-gigante') {
    if ((m.destaques || []).length) { console.error('legenda vermelho-gigante não convive com "destaques" (a palavra vermelha já é o destaque, no tempo da fala)'); process.exit(1); }
    grupos = agrupar(palavrasDaPeca(m), { maxPalavras: 3, maxChars: 16, pausa: 0.45 });
    // os ASS saem depois do video-limpo: a posição do vermelho depende da máscara da pessoa, tirada dele
  } else {
    grupos = ajustarGrupos(agrupar(palavrasDaPeca(m), { maxPalavras: 3, maxChars: 18, pausa: 0.45 }), corpo, chaves);
    escreverAss(path.join(trab, 'legenda.ass'), grupos, m, lay);
  }
  escreverSrt(grupos, path.join(fin, 'final.srt'));

  const mx = mixar(m, voz, trab, durVoz, pre);

  // vídeo: cor → P&B nos trechos → flashes → quadros pretos no fim (limpos, sem grão) → legenda/destaques
  // `filtroCor` de lutas entrega colorbalance (que sai em RGB planar) direto no `noise`, e o ffmpeg 8.1 estraga os últimos
  // 8 px da direita (tarja vermelha de 1072 a 1080). Voltar a yuv420p antes do grão resolve; o `filtroCor` de lutas não é editado.
  // com tratamento, o grão fino não passa de 2 (grão forte devolveria à plateia escura o ruído que o denoise tirou) e o
  // aquecimento do look fica por conta do `quente` da montagem (o neutro medido no IG12 diz se passou da conta)
  const { cor, compLook } = cadeiaCor(m);
  const cadeia = [cor.join(',')];
  for (const x of m.pb || []) cadeia.push(`hue=s=0:enable='between(t,${x.de},${x.ate})'`);
  for (const f of m.flashes || []) cadeia.push(`drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,${(f - 0.001).toFixed(3)},${(f + 2 / FPS - 0.004).toFixed(3)})'`);
  if (pre > 0) cadeia.push(`tpad=stop_mode=add:stop_duration=${pre}:color=black`);
  // 1) imagem tratada, com look, P&B, flashes e preto, SEM texto (é nela que o verificador mede cor e exposição: o branco da
  //    legenda não é da imagem); 2) legenda e destaques por cima + áudio = final
  ff(['-i', img, '-filter_complex', `[0:v]${cadeia.join(',')}[v]`, '-map', '[v]', '-t', total.toFixed(3), '-an',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', 'video-limpo.mp4'], trab);
  if (estilo === 'vermelho-gigante') vg = escreverAssVermelhoGigante(trab, grupos, m, planos);
  const trans = comporFinal(m, trab, fin, vg, mx.mix, total);

  // registro
  const blocos = blocosVoz(m).map((b, i) => ({ t: r3(b.t0), fonte: b.fonte, arquivo: m.fontes[b.fonte].arquivo, in: b.in, out: b.out, perfil: vz.perfis[i].perfil }));
  const cortes = planos.slice(1).map((p, i) => ({ t: p.t, de: planos[i].fonte || 'imagem', para: p.fonte || 'imagem', tipo: 'seco' }));
  fs.writeFileSync(path.join(reg, 'plano-cortes.json'), JSON.stringify({
    familia: 'igreja', receitas: m.receitas || [], chave: m.chave, cliente: m.cliente, item: m.item, data: m.data,
    duracao: r3(total), voz_duracao: r3(durVoz), final_preto: pre, cortes, voz: blocos,
    tratamento: { arquivo: path.relative(RAIZ, trat.arquivo).split(path.sep).join('/'), versao: trat.j.versao, alvo: trat.j.alvo, voz_cadeia: vz.perfis, video_limpo: 'trabalho/video-limpo.mp4', voz_bruta: 'trabalho/voz-bruta.wav' },
    planos: planos.map(p => ({ tipo: p.tipo, t: p.t, dur: p.dur, quadros: p.quadros, fonte: p.fonte, arquivo: p.fonte ? m.fontes[p.fonte].arquivo : undefined, in: p.in,
      zoom: p.zoom, fx: p.fx, fy: p.fy, velocidade: p.velocidade, imagem: p.imagem, animacao: p.animacao, caixa: p.caixa, kenburns: p.kenburns, nota: p.nota,
      estabilizacao_revertida: p.estabilizacao_revertida, tremor_depois_px: p.tremor_depois_px, tremor_bruto_enquadrado_px: p.tremor_bruto_enquadrado_px,
      perfil: p.tipo === 'imagem' ? 'n/a (ilustração autoral: sem câmera)' : p.tipo === 'animacao' ? 'n/a (animação autoral: sem câmera)' : p.perfil, estabilizado: p.estabilizado, tremor_antes_px: p.tremor_antes_px, trf: p.trf, tratamento: p.tratamento })),
    legenda: vg ? registroLegendaVG(estilo, grupos, vg) : { estilo, y: L.y ?? 1180, corpo, pedacos: grupos.length, acento: L.acento ?? ACENTO },
    vermelhas: vg ? registroVermelhas(vg) : [],
    transicoes: trans,
    palavras_chave: m.palavras_chave || [],
    voz_palavras: niveisPorPalavra(path.join(trab, 'voz.wav'), grupos),
    destaques: (m.destaques || []).map((d, i) => ({ ...d, ...lay[i], fonte_tipografica: 'Segoe UI Black (seguibl.ttf)' })),
    flashes: m.flashes || [], pb: m.pb || [],
    trilha: { gerada: mx.gerada, estilo: mx.estilo, ...(mx.gerada ? { sintetizada: true, direitos_de_terceiros: 'nenhum (sintetizada em código, sem amostra)', bpm: m.trilha?.gerar?.bpm ?? 72, tom: m.trilha?.gerar?.tom ?? 'D', seed: m.trilha?.gerar?.seed ?? 3 } : { arquivo: m.trilha.arquivo }), lu_abaixo_da_voz: mx.lu },
    look_compensacao_neutro: compLook,
    textos: m.textos || [],
    texto_falado: textoCorrido(grupos)
  }, null, 1));
  const usadas = new Set([...planos.filter(p => p.fonte).map(p => p.fonte), ...m.voz.map(b => b.fonte)]);
  fs.writeFileSync(path.join(reg, 'midia-usada.json'), JSON.stringify({
    familia: 'igreja',
    captacao: [...usadas].map(n => ({ nome: n, arquivo: m.fontes[n].arquivo, tipo: 'captação própria', licenca: 'própria (gravação do culto pela igreja)', origem: m.fontes[n].nota || '' })),
    ilustracoes: [...planos.filter(p => p.imagem).map(p => ({ arquivo: p.imagem, tipo: 'ilustração autoral', caixa: p.caixa })),
      ...planos.filter(p => p.animacao).map(p => ({ arquivo: p.animacao, tipo: 'animação autoral (código, kit MIT)', caixa: p.caixa })),
      ...trans.map(x => ({ arquivo: x.arquivo, tipo: 'transição animada autoral (código, kit MIT)', t: x.t }))],
    banco: []
  }, null, 1));
  const ad = spawnSync('node', [path.join(__dirname, 'antes-depois.js'), peca], { encoding: 'utf8' });
  console.log((ad.stdout || '').trim() || ('antes-depois falhou: ' + (ad.stderr || '').slice(-400)));
  console.log(`ok: ${path.relative(RAIZ, path.join(fin, 'final.mp4'))} · legenda ${estilo}, ${grupos.length} pedaços · ${vg ? vg.eventos.length + ' palavra(s) vermelha(s)' : (m.destaques ? m.destaques.length : 0) + ' destaque(s)'} · ${trans.length} transição(ões) · trilha ${mx.gerada ? 'sintetizada (' + mx.estilo + ')' : 'do cliente'} ${mx.lu} LU abaixo`);
}

if (require.main === module) main();
module.exports = { validar, resolverPlanos, palavrasDaPeca, lerPalavrasArquivo, layoutDestaque, larguraEm, montarImagem, carregarTratamento, perfilDe, cadeiaCor, jsonDoLoudnorm };
