#!/usr/bin/env node
/**
 * louvor-montar.js — peça de louvor da família `igreja`: cortes de câmera do culto com o ÁUDIO AO VIVO, transições animadas
 * entre os cortes e final preto. Não tem fala de pregador nem legenda; por isso não passa pela cadeia de voz do compor.js
 * (gate e compressor de fala estragam música) nem pelo verificar.js (IG1–IG18 medem voz). Reaproveita do compor.js o
 * tratamento de imagem por plano (estabilização, balanço, exposição, denoise) e o look do cliente.
 *
 * Uso: node producao/video/igreja/louvor-montar.js producao/reels/igreja/<peça>/louvor.json
 *   louvor.json: { chave, cliente, data, fontes: {nome: {arquivo}}, cortes: [{fonte, in, dur, zoom, fx, fy}],
 *                  transicoes: [{arquivo, dur}]   // uma por emenda (cortes.length - 1)
 *                  cor, final_preto, nr_max_db }
 *   → <peça>/final/final.mp4, registro/plano-cortes.json, registro/midia-usada.json, registro/verificacao.json, trabalho/*
 *
 * Áudio: o do próprio take (celular, sala, banda). Cadeia de música, não de fala: sem gate, NR leve, corte leve do embolado de
 * sala, presença, compressor suave, ganho por take para casar os níveis, loudnorm de dois passos a −14 LUFS. Entre cortes o
 * áudio faz crossfade do tamanho da transição (a transição é centrada na emenda), então o som não pula e a duração não muda.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync, spawnSync } = require('child_process');
const C = require('./compor');

const RAIZ = path.resolve(__dirname, '..', '..', '..');
const SR = 48000, FPS = 30;
const abs = (p) => path.isAbsolute(p) ? p : path.join(RAIZ, p);
const r3 = (x) => Number(x.toFixed(3));
function ff(args, cwd) {
  try { return execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args], { cwd, stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: 1 << 26 }); }
  catch (e) { throw new Error('ffmpeg falhou: ' + String(e.stderr || e.message).slice(-700)); }
}
const duracaoDe = (arq) => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', arq], { encoding: 'utf8' }).trim());

// loudness integrado (LUFS) e pico real de um áudio
function medirLoudness(arq, filtro = '') {
  const p = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', arq, '-af', `${filtro ? filtro + ',' : ''}loudnorm=I=-14:TP=-2:LRA=11:print_format=json`, '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 1 << 26 });
  return C.jsonDoLoudnorm(p.stderr || '');
}

function validar(m) {
  const erros = [], n = (m.cortes || []).length, fontes = m.fontes || {};
  if (!m.chave || !n) erros.push('precisa de chave e de cortes');
  (m.cortes || []).forEach((c, i) => {
    if (!fontes[c.fonte]) erros.push(`corte ${i}: fonte "${c.fonte}" não está em fontes`);
    else if (!fs.existsSync(abs(fontes[c.fonte].arquivo))) erros.push(`corte ${i}: arquivo não existe (${fontes[c.fonte].arquivo})`);
    if (!(c.dur >= 0.4)) erros.push(`corte ${i}: dur ${c.dur} < 0,4 s`);
    if (!(c.in >= 0)) erros.push(`corte ${i}: in inválido`);
  });
  if (n > 1 && (m.transicoes || []).length !== n - 1) erros.push(`são ${n} cortes, precisa de ${n - 1} transição(ões) (veio ${(m.transicoes || []).length})`);
  (m.transicoes || []).forEach((t, i) => { if (!fs.existsSync(abs(t.arquivo))) erros.push(`transição ${i}: arquivo não existe (${t.arquivo})`); });
  return erros;
}

// áudio de um corte, já com as sobras (pads) que o crossfade consome; o ganho (dB) casa os takes entre si
function cadeiaMusica(pf, nrMax) {
  const p = pf.audio.perfil, nr = Math.min(p.nr_db, nrMax);
  return ['highpass=f=50', `afftdn=nr=${nr}:nf=${p.nf_db}:tn=1`, `equalizer=f=300:t=q:w=1:g=${Math.max(-2.5, p.corte_250_350_db / 2)}`,
    `equalizer=f=3500:t=q:w=0.9:g=${Math.min(1.5, p.presenca_db)}`, 'acompressor=threshold=-20dB:ratio=2:attack=20:release=250:makeup=1', 'alimiter=limit=0.891:level=0'].join(',');
}

function montarAudio(m, cortes, trat, trab, pre) {
  const nrMax = m.nr_max_db ?? 8, n = cortes.length, partes = [], info = [];
  const xf = (i) => (m.transicoes[i] ? (m.transicoes[i].dur ?? 0.6) : 0) * 0.85;     // crossfade um pouco menor que a transição
  cortes.forEach((c, i) => {
    const arq = abs(m.fontes[c.fonte].arquivo), pf = C.perfilDe(trat, m.fontes[c.fonte].arquivo), srcDur = duracaoDe(arq);
    const padL = i > 0 ? xf(i - 1) / 2 : 0, padR = i < n - 1 ? xf(i) / 2 : pre;
    const ini = Math.max(0, c.in - padL), fim = Math.min(srcDur, c.in + c.dur + padR);
    const bruto = path.join(trab, `audio-${String(i + 1).padStart(2, '0')}-bruto.wav`);
    ff(['-ss', String(ini), '-t', String(fim - ini), '-i', arq, '-vn', '-ac', '2', '-ar', String(SR), '-c:a', 'pcm_f32le', bruto]);
    const trat1 = path.join(trab, `audio-${String(i + 1).padStart(2, '0')}.wav`);
    const cad = cadeiaMusica(pf, nrMax);
    ff(['-i', bruto, '-af', cad, '-ar', String(SR), '-c:a', 'pcm_f32le', trat1]);
    const lufs = Number(medirLoudness(trat1).input_i);
    // o que faltou no começo/fim (take acabou antes do pad) vira silêncio para a duração fechar
    info.push({ i, fonte: c.fonte, perfil: pf.id, ini: r3(ini), fim: r3(fim), padL: r3(c.in - ini), padR: r3(fim - (c.in + c.dur)), lufs, cadeia: cad });
    partes.push(trat1);
  });
  // ganho por take: média dos ganhos dos cortes do mesmo take (cortes contíguos não mudam de volume na emenda)
  const alvo = -16, porFonte = {};
  info.forEach(x => { (porFonte[x.fonte] = porFonte[x.fonte] || []).push(alvo - x.lufs); });
  const ganho = (f) => Math.max(-12, Math.min(18, porFonte[f].reduce((s, v) => s + v, 0) / porFonte[f].length));
  const ajust = partes.map((p, i) => { const o = p.replace('.wav', '-g.wav'); const g = ganho(info[i].fonte); ff(['-i', p, '-af', `volume=${g.toFixed(2)}dB,alimiter=limit=0.891:level=0`, '-ar', String(SR), '-c:a', 'pcm_f32le', o]); info[i].ganho_db = Number(g.toFixed(2)); return o; });
  // crossfade em cadeia
  const total = cortes.reduce((s, c) => s + c.dur, 0) + pre;
  let args = [], filtro = '', ult = '0:a';
  ajust.forEach((p) => { args.push('-i', p); });
  for (let i = 1; i < n; i++) { filtro += `${filtro ? ';' : ''}[${ult}][${i}:a]acrossfade=d=${xf(i - 1).toFixed(3)}:c1=tri:c2=tri[x${i}]`; ult = `x${i}`; }
  const somaCortes = total - pre;
  const bruto = path.join(trab, 'mix-bruto.wav');
  const saida = filtro ? `${filtro};[${ult}]` : '[0:a]';
  ff([...args, '-filter_complex', `${saida}apad=whole_dur=${total.toFixed(3)},afade=t=in:d=0.25,afade=t=out:st=${somaCortes.toFixed(3)}:d=${pre.toFixed(3)}:curve=qsin[a]`, '-map', '[a]', '-t', total.toFixed(3), '-ar', String(SR), bruto]);
  // loudnorm de dois passos (linear), −14 LUFS com folga de pico para o AAC
  const j = medirLoudness(bruto), mix = path.join(trab, 'mix.wav');
  ff(['-i', bruto, '-af', `loudnorm=I=-14:TP=-2:LRA=11:measured_I=${j.input_i}:measured_LRA=${j.input_lra}:measured_TP=${j.input_tp}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`, '-ar', String(SR), mix]);
  return { mix, info, nrMax };
}

function main() {
  const arq = process.argv[2];
  if (!arq) { console.error('uso: node producao/video/igreja/louvor-montar.js <peça>/louvor.json'); process.exit(2); }
  const montagem = abs(arq), peca = path.dirname(montagem), m = JSON.parse(fs.readFileSync(montagem, 'utf8'));
  const erros = validar(m);
  if (erros.length) { console.error('louvor.json recusado:\n  - ' + erros.join('\n  - ')); process.exit(1); }
  const pre = m.final_preto ?? 0.8, trab = path.join(peca, 'trabalho'), fin = path.join(peca, 'final'), reg = path.join(peca, 'registro');
  [trab, fin, reg].forEach(d => fs.mkdirSync(d, { recursive: true }));
  const soma = m.cortes.reduce((s, c) => s + c.dur, 0), total = soma + pre;
  console.log(`louvor ${m.chave}: ${m.cortes.length} cortes, ${soma.toFixed(2)} s + preto ${pre} s`);
  let trat; try { trat = C.carregarTratamento({ fontes: m.fontes, tratamento: m.tratamento }); } catch (e) { console.error(e.message); process.exit(1); }

  // imagem: o mesmo tratamento por plano do compor.js (planos de câmera, sem voz)
  const planos = C.resolverPlanos({ planos: m.cortes.map(c => ({ fonte: c.fonte, in: c.in, dur: c.dur, zoom: c.zoom, fx: c.fx, fy: c.fy, nota: c.nota })), voz: [] });
  const img = C.montarImagem(planos, m, trab, trat);
  const { cor, compLook } = C.cadeiaCor(m), cadeia = [cor.join(',')];
  if (pre > 0) cadeia.push(`tpad=stop_mode=add:stop_duration=${pre}:color=black`);
  ff(['-i', img, '-filter_complex', `[0:v]${cadeia.join(',')}[v]`, '-map', '[v]', '-t', total.toFixed(3), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', 'video-limpo.mp4'], trab);

  const au = montarAudio(m, m.cortes, trat, trab, pre);

  // final: video-limpo + transições (alfa, -itsoffset, centradas na emenda) + áudio
  const trans = []; let t = 0;
  m.cortes.slice(0, -1).forEach((c, i) => { t += c.dur; const x = m.transicoes[i]; trans.push({ t: r3(t), arquivo: x.arquivo, dur: x.dur ?? 0.6 }); });
  const ent = trans.flatMap(x => ['-itsoffset', Math.max(0, x.t - x.dur / 2).toFixed(3), '-i', abs(x.arquivo)]);
  let g = '', ult = '0:v';
  trans.forEach((_, k) => { g += `${g ? ';' : ''}[${ult}][${2 + k}:v]overlay=eof_action=pass:format=auto[tr${k}]`; ult = `tr${k}`; });
  ff(['-i', 'video-limpo.mp4', '-i', au.mix, ...ent, ...(g ? ['-filter_complex', `${g};[${ult}]format=yuv420p[v]`, '-map', '[v]'] : ['-map', '0:v']), '-map', '1:a',
    '-t', total.toFixed(3), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', String(SR), '-movflags', '+faststart', path.join(fin, 'final.mp4')], trab);

  const usadas = [...new Set(m.cortes.map(c => c.fonte))];
  fs.writeFileSync(path.join(reg, 'plano-cortes.json'), JSON.stringify({
    familia: 'igreja', tipo: 'louvor', chave: m.chave, cliente: m.cliente, data: m.data, duracao: r3(total), final_preto: pre,
    cortes: planos.map(p => ({ t: p.t, dur: p.dur, fonte: p.fonte, arquivo: m.fontes[p.fonte].arquivo, in: p.in, zoom: p.zoom, fx: p.fx, fy: p.fy, perfil: p.perfil, estabilizado: p.estabilizado,
      estabilizacao_revertida: p.estabilizacao_revertida, tremor_antes_px: p.tremor_antes_px, tratamento: p.tratamento, nota: p.nota })),
    transicoes: trans, look_compensacao_neutro: compLook,
    audio: { origem: 'áudio ao vivo do culto (celular), uma faixa por corte com crossfade', nr_max_db: au.nrMax, cortes: au.info, loudness_alvo_lufs: -14, direito_audio: m.direito_audio || 'pendente (louvor de terceiros ao vivo; aceite do usuário e da liderança por escrito antes de publicar)' }
  }, null, 1));
  fs.writeFileSync(path.join(reg, 'midia-usada.json'), JSON.stringify({
    familia: 'igreja', captacao: usadas.map(n => ({ nome: n, arquivo: m.fontes[n].arquivo, tipo: 'captação própria', licenca: 'própria (gravação do culto pela igreja)', origem: m.fontes[n].nota || '' })),
    ilustracoes: trans.map(x => ({ arquivo: x.arquivo, tipo: 'transição animada autoral (código, kit MIT)', t: x.t })), banco: []
  }, null, 1));
  console.log(`ok: ${path.relative(RAIZ, path.join(fin, 'final.mp4'))} · ${trans.length} transição(ões) · ${total.toFixed(2)} s`);
  const v = spawnSync('node', [__filename, '--verificar', arq], { encoding: 'utf8' });
  console.log((v.stdout || '') + (v.stderr || ''));
}

// verificação por código (os IG de voz não se aplicam): duração, formato, loudness, pico, exposição, final preto, A/V
function verificar(arq) {
  const montagem = abs(arq), peca = path.dirname(montagem), m = JSON.parse(fs.readFileSync(montagem, 'utf8'));
  const fin = path.join(peca, 'final', 'final.mp4'), trab = path.join(peca, 'trabalho'), res = [], ok = (id, b, msg) => res.push({ id, ok: !!b, msg });
  const pre = m.final_preto ?? 0.8, esperado = m.cortes.reduce((s, c) => s + c.dur, 0) + pre;
  const sonda = (sel, campos) => execFileSync('ffprobe', ['-v', 'error', '-select_streams', sel, '-show_entries', campos, '-of', 'default=nw=1:nk=1', fin], { encoding: 'utf8' }).trim().split(/\r?\n/);
  const d = duracaoDe(fin), dv = Number(sonda('v:0', 'stream=duration')[0]);
  const da = Number(sonda('a:0', 'stream=duration')[0]);
  ok('L1 duração 12–90 s', d >= 12 && d <= 90, `${d.toFixed(2)} s`);
  ok('L2 duração = cortes + preto (±0,15 s) e áudio = vídeo (±0,1 s)', Math.abs(d - esperado) <= 0.15 && Math.abs(dv - da) <= 0.1, `arquivo ${d.toFixed(2)}, esperado ${esperado.toFixed(2)}, vídeo ${dv.toFixed(2)}, áudio ${da.toFixed(2)}`);
  ok('L3 corte >= 0,4 s', m.cortes.every(c => c.dur >= 0.4), `menor ${Math.min(...m.cortes.map(c => c.dur)).toFixed(2)} s`);
  const wh = sonda('v:0', 'stream=width,height').join('x');
  ok('L4 1080x1920', wh === '1080x1920', wh);
  const j = medirLoudness(fin);
  ok('L5 −14 ± 1,5 LUFS e pico real <= −1 dBTP', Math.abs(Number(j.input_i) + 14) <= 1.5 && Number(j.input_tp) <= -1, `${j.input_i} LUFS, pico ${j.input_tp} dBTP`);
  const ys = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', path.join(trab, 'video-limpo.mp4'), '-vf', `select='not(mod(n\\,15))',signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-`, '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 1 << 26 });
  const luma = [...String(ys.stdout).matchAll(/YAVG=([\d.]+)/g)].map(x => Number(x[1])), corpo = luma.slice(0, Math.max(1, luma.length - Math.ceil(pre * FPS / 15)));
  const media = corpo.reduce((s, v) => s + v, 0) / corpo.length;
  ok('L6 luma média 70–150 (imagem tratada)', media >= 70 && media <= 150, `${media.toFixed(1)}`);
  const ultimos = luma.slice(-Math.max(1, Math.floor(pre * FPS / 15) - 1));
  ok('L7 final preto (luma < 20 nos últimos quadros)', ultimos.every(v => v < 20), `${ultimos.map(v => v.toFixed(0)).join('/')}`);
  const pc = JSON.parse(fs.readFileSync(path.join(peca, 'registro', 'plano-cortes.json'), 'utf8'));
  ok('L8 todo plano de câmera tem perfil de tratamento', pc.cortes.every(c => c.perfil && c.tratamento), `${pc.cortes.length} plano(s)`);
  fs.writeFileSync(path.join(peca, 'registro', 'verificacao.json'), JSON.stringify({ em: new Date().toISOString(), resultados: res }, null, 1));
  res.forEach(r => console.log(`${r.ok ? 'OK    ' : 'REPROVA'} ${r.id}  ${r.msg}`));
  const reprov = res.filter(r => !r.ok).length;
  console.log(reprov ? `${reprov} critério(s) reprovado(s)` : 'louvor: todos os critérios passaram (L1–L8)');
  process.exit(reprov ? 1 : 0);
}

if (process.argv[2] === '--verificar') verificar(process.argv[3]);
else if (require.main === module) main();
