#!/usr/bin/env node
/**
 * verificar.js — portão de código da família `igreja` (critérios IG). Roda depois de `compor.js`.
 *
 * Uso: node producao/video/igreja/verificar.js <peça>      (ex.: producao/reels/igreja/_teste-motor)
 *
 * IG1  duração entre 12 e 90 s
 * IG2  voz + final_preto fecha com o arquivo (± 0,15 s); soma dos planos = duração da voz (± 0,15 s)
 * IG3  nenhum plano abaixo de 0,4 s (abaixo disso só flash)
 * IG4  todo plano de vídeo vem de clientes/igreja/material-recebido/; toda imagem, de producao/reels/igreja/<peça>/ilustracoes/
 * IG5  legenda, destaques e palavras vermelhas gigantes na zona segura: y entre 270 e 1250 (bloco: topo e base; vermelha acima da cabeça pode subir até 120)
 * IG17 palavra vermelha sobre câmera acima da cabeça do pregador, nunca atravessando o corpo (registro: posicao, y_base, topo_pessoa)
 * IG6  trilha 6 a 16 LU abaixo da voz (medido em trabalho/voz.wav e trabalho/trilha.wav)
 * IG7  final em −14 ± 1,5 LUFS e pico real <= −1 dBTP
 * IG8  final.srt existe e cada pedaço tem no máximo 3 palavras
 * IG9  último 0,5 s do vídeo é preto (luma média < 20)
 * IG10 rotação: o primeiro quadro do final é 1080x1920 e a fonte desrotacionada não é deitada (largura < altura)
 * Tratamento (TRATAMENTO.md; medidas em medidas.py, sobre trabalho/video-limpo.mp4 = imagem tratada sem legenda, e trabalho/voz*.wav):
 * IG11 tratamento aplicado: cada plano de câmera e cada bloco de voz registra o perfil (id em tratamento.json); sem perfil, reprova
 * IG12 cor neutra: neutro a <= 4 (0-255) de cinza em R-G e B-G; pele (quando detectada) a 123° ± 12°
 * IG13 exposição: luma média 70-150; estourado (>250) <= 2 % e esmagado (<6) <= 6 % por quadro de prova
 * IG14 estabilidade: tremor residual (> ~4 Hz) dos planos estabilizados <= 1,0 px (régua do analisar)
 * IG15 voz limpa: piso >= 30 dB abaixo da fala; energia em 250-350 Hz <= a do bruto; sem clipping
 * IG16 consistência entre takes: ΔE (Lab, média do quadro) entre planos de câmera consecutivos <= 8
 * IG18 inteligibilidade: nenhuma palavra falada mais de 12 dB abaixo da mediana das palavras da peça (voz tratada, medida por palavra)
 *
 * Peça de louvor (tem louvor.json): os IG de voz não se aplicam; delega para `louvor-montar.js --verificar` (L1–L8).
 * Regra mais nova que a peça: `registro/regras-anteriores.json` ({"IG18": {"vigente_desde", "peca_verificada_em",
 * "palavras": [...] , "motivo"}}) faz o critério sair como ANTERIOR (visível, não conta como reprovação) SÓ se a falha
 * atual estiver contida no que foi registrado (as mesmas palavras, ou "sem_medida": true). Falha nova reprova.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync, spawnSync } = require('child_process');

const RAIZ = path.resolve(__dirname, '..', '..', '..');
const abs = (p) => path.isAbsolute(p) ? p : path.join(RAIZ, p);
const norm = (p) => String(p).replace(/\\/g, '/');

function medir(arquivo) {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', arquivo, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' });
  const s = r.stderr || '';
  const i = s.match(/I:\s+(-?[0-9.]+) LUFS/g), p = s.match(/Peak:\s+(-?[0-9.]+) dBFS/g);
  return { I: i ? parseFloat(i[i.length - 1].split(/\s+/)[1]) : null, TP: p ? parseFloat(p[p.length - 1].split(/\s+/)[1]) : null };
}
const duracaoDe = (a) => parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a], { encoding: 'utf8' }));

// dimensões efetivas (com a rotação dos metadados aplicada) do primeiro fluxo de vídeo
function dimensoes(arquivo) {
  const j = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_streams', '-of', 'json', arquivo], { encoding: 'utf8' })).streams[0];
  let rot = 0;
  for (const sd of j.side_data_list || []) if (sd.rotation !== undefined) rot = Number(sd.rotation);
  if (j.tags && j.tags.rotate) rot = Number(j.tags.rotate);
  const gira = Math.abs(rot) % 180 === 90;
  return { w: gira ? j.height : j.width, h: gira ? j.width : j.height, rot };
}

// luma média (0–255) dos quadros de [t, fim], reduzidos a 1 pixel
function lumaMedia(arquivo, t) {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-ss', String(t), '-i', arquivo, '-an', '-vf', 'scale=1:1:flags=area,format=gray', '-f', 'rawvideo', '-'], { maxBuffer: 1 << 24 });
  const b = r.stdout; if (!b || !b.length) return null;
  let s = 0; for (const x of b) s += x; return { media: s / b.length, quadros: b.length };
}

const py = (args) => JSON.parse(execFileSync('python', ['-X', 'utf8', path.join(__dirname, 'medidas.py'), ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26 }));

function main() {
  const peca = abs(process.argv[2] || '');
  // louvor: outra montagem (louvor.json, sem voz falada); o verificador dele é o L1–L8 do louvor-montar.js
  if (fs.existsSync(path.join(peca, 'louvor.json'))) {
    const r = spawnSync(process.execPath, [path.join(__dirname, 'louvor-montar.js'), '--verificar', path.join(peca, 'louvor.json')], { stdio: 'inherit' });
    process.exit(r.status == null ? 1 : r.status);
  }
  const plano = JSON.parse(fs.readFileSync(path.join(peca, 'registro', 'plano-cortes.json'), 'utf8'));
  let anteriores = {};
  try { anteriores = JSON.parse(fs.readFileSync(path.join(peca, 'registro', 'regras-anteriores.json'), 'utf8')); } catch (_) {}
  const final = path.join(peca, 'final', 'final.mp4');
  const res = [], ck = (id, ok, txt) => res.push({ id, ok, txt });

  const dur = duracaoDe(final);
  ck('IG1', dur >= 12 && dur <= 90, `duração ${dur.toFixed(2)} s (12–90)`);

  const somaVoz = plano.voz.reduce((s, b) => s + (b.out - b.in), 0), somaImg = plano.planos.reduce((s, p) => s + p.dur, 0), pre = plano.final_preto ?? 0;
  ck('IG2', Math.abs(somaVoz + pre - dur) <= 0.15 && Math.abs(somaImg - somaVoz) <= 0.15,
    `voz ${somaVoz.toFixed(2)} + preto ${pre} = ${(somaVoz + pre).toFixed(2)} s, arquivo ${dur.toFixed(2)} s; planos ${somaImg.toFixed(2)} s`);

  const curtos = plano.planos.filter(p => p.dur < 0.399);
  ck('IG3', curtos.length === 0, curtos.length ? `${curtos.length} plano(s) abaixo de 0,4 s` : `${plano.planos.length} planos, menor ${Math.min(...plano.planos.map(p => p.dur)).toFixed(2)} s`);

  const dirIlus = `producao/reels/igreja/${path.basename(peca)}/ilustracoes/`;
  // animação e transição animada são desenho por código: vivem em ilustracoes/ da peça, como a imagem
  const semCamera = (p) => p.tipo === 'imagem' || p.tipo === 'animacao';
  const videos = plano.planos.filter(p => !semCamera(p)), imagens = plano.planos.filter(semCamera);
  const foraV = videos.filter(p => !norm(p.arquivo).includes(`clientes/${plano.cliente}/material-recebido/`));
  const arqIlus = [...imagens.map(p => p.imagem || p.animacao), ...(plano.transicoes || []).map(x => x.arquivo)];
  const foraI = arqIlus.filter(a => !norm(a).includes(dirIlus) || !fs.existsSync(abs(a)));
  ck('IG4', foraV.length === 0 && foraI.length === 0,
    foraV.length || foraI.length ? `fora da origem: ${[...foraV.map(p => p.arquivo), ...foraI].join(', ')}` : `${videos.length} plano(s) de vídeo do material do cliente, ${arqIlus.length} desenho(s)/animação(ões) em ${dirIlus}`);

  // IG5: a legenda branca, os destaques (estilo simples) e as palavras vermelhas gigantes (topo e base do bloco) na zona segura
  const y = plano.legenda && plano.legenda.y;
  // (a palavra vermelha sobre câmera vai acima da cabeça desde 2026-10-27: pode subir até y=120, acima da zona da legenda)
  const blocos = [...(plano.destaques || []), ...(plano.vermelhas || [])];
  const dz = blocos.filter(d => !(d.y_topo >= (d.posicao === 'acima' ? 120 : 270) && d.y_base <= 1250));
  ck('IG5', y >= 270 && y <= 1250 && dz.length === 0, `legenda em y=${y}; ${(plano.destaques || []).length} destaque(s), ${(plano.vermelhas || []).length} vermelha(s) ${blocos.map(d => `${d.y_topo}–${d.y_base}`).join(', ') || '-'}`);

  // IG17: palavra vermelha sobre câmera ACIMA da cabeça (pedido do usuário, 2026-10-27): nunca na frente da pessoa, e a base do
  // bloco não desce abaixo do topo da pessoa medido na máscara, salvo plano fechado (encosta_na_cabeca: cabelo passa por cima)
  const verm = (plano.vermelhas || []).filter(v => v.posicao !== 'ilustracao');
  const cruza = verm.filter(v => v.posicao !== 'acima' || (!v.encosta_na_cabeca && v.topo_pessoa != null && v.y_base > v.topo_pessoa));
  if (verm.length) ck('IG17', cruza.length === 0, cruza.length
    ? `atravessa a pessoa: ${cruza.map(v => `${v.texto} ${v.posicao || '?'} base ${v.y_base} / cabeça ${v.topo_pessoa}`).join('; ')}`
    : `${verm.length} vermelha(s) acima da cabeça (${verm.filter(v => v.encosta_na_cabeca).length} encostada(s) em plano fechado)`);

  const voz = medir(path.join(peca, 'trabalho', 'voz.wav')), tri = medir(path.join(peca, 'trabalho', 'trilha.wav'));
  const margem = voz.I !== null && tri.I !== null ? voz.I - tri.I : null;
  ck('IG6', margem !== null && margem >= 6 && margem <= 16, `voz ${voz.I} LUFS, trilha ${tri.I} LUFS, margem ${margem === null ? '?' : margem.toFixed(1)} LU`);

  const fin = medir(final);
  ck('IG7', fin.I !== null && Math.abs(fin.I + 14) <= 1.5 && fin.TP !== null && fin.TP <= -1, `final ${fin.I} LUFS, pico real ${fin.TP} dBTP`);

  const srt = path.join(peca, 'final', 'final.srt');
  let okSrt = fs.existsSync(srt), maior = 0, pedacos = 0;
  if (okSrt) for (const bloco of fs.readFileSync(srt, 'utf8').trim().split(/\r?\n\r?\n/)) { pedacos++; maior = Math.max(maior, bloco.split(/\r?\n/).slice(2).join(' ').split(/\s+/).filter(Boolean).length); }
  ck('IG8', okSrt && maior <= 3, okSrt ? `final.srt, ${pedacos} pedaços, até ${maior} palavras por pedaço` : 'final.srt ausente');

  const luma = lumaMedia(final, Math.max(0, dur - 0.5));
  ck('IG9', luma !== null && luma.media < 20, luma ? `luma média ${luma.media.toFixed(1)} nos últimos ${luma.quadros} quadros (< 20)` : 'não foi possível ler os quadros finais');

  const dFinal = dimensoes(final);
  const primeiro = plano.planos.find(p => p.arquivo);
  const dFonte = primeiro ? dimensoes(abs(primeiro.arquivo)) : null;
  ck('IG10', dFinal.w === 1080 && dFinal.h === 1920 && (!dFonte || dFonte.w < dFonte.h),
    `final ${dFinal.w}x${dFinal.h}` + (dFonte ? `; fonte ${path.basename(primeiro.arquivo)} desrotacionada ${dFonte.w}x${dFonte.h} (rotação ${dFonte.rot})` : '; sem fonte de vídeo'));

  // ---------------- tratamento (IG11 a IG16)
  const trat = plano.tratamento;
  let tj = null;
  try { tj = JSON.parse(fs.readFileSync(abs(trat.arquivo), 'utf8')); } catch { /* IG11 reprova abaixo */ }
  const camera = plano.planos.filter(p => !semCamera(p));
  const semPerfil = [...camera.filter(p => !p.perfil || !tj || !tj.takes[p.perfil] || p.perfil !== path.basename(p.arquivo).replace(/\.[^.]+$/, '')).map(p => `plano t=${p.t}`),
    ...plano.voz.filter(b => !b.perfil || !tj || !tj.takes[b.perfil]).map((b, i) => `voz ${i}`)];
  const semTrf = camera.filter(p => p.estabilizado && !(p.trf && fs.existsSync(path.join(__dirname, 'cache', p.trf))));
  const limpo = path.join(peca, 'trabalho', 'video-limpo.mp4');
  ck('IG11', !!trat && !!tj && semPerfil.length === 0 && semTrf.length === 0 && fs.existsSync(limpo),
    !trat || !tj ? 'plano-cortes.json sem bloco "tratamento" ou tratamento.json ausente (rode analisar.js e compor.js)'
      : semPerfil.length || semTrf.length ? `sem perfil: ${semPerfil.join(', ') || '-'}; estabilização sem .trf: ${semTrf.length}`
        : `${camera.length} plano(s) de câmera e ${plano.voz.length} bloco(s) de voz com perfil (${[...new Set([...camera.map(p => p.perfil), ...plano.voz.map(b => b.perfil)])].join(', ')}); ${camera.filter(p => p.estabilizado).length} estabilizado(s)`);

  const flashes = plano.flashes || [], pbs = plano.pb || [];
  const livre = (t) => !flashes.some(f => t >= f - 0.1 && t <= f + 0.2) && !pbs.some(x => t >= x.de - 0.1 && t <= x.ate + 0.1);
  const provas = [];   // {p, t, k}
  camera.forEach(p => { [0.5, 0.35, 0.65, 0.2, 0.8].filter(f => livre(p.t + p.dur * f)).slice(0, 2).forEach((f, k) => provas.push({ p, t: p.t + p.dur * f, k })); });
  let medQ = [];
  if (fs.existsSync(limpo) && provas.length) medQ = py(['quadro', limpo, ...provas.map(x => x.t.toFixed(3))]);
  provas.forEach((x, i) => { x.m = medQ[i]; });
  const ok_ = provas.filter(x => x.m && !x.m.erro);

  // IG12
  const nm = ok_.filter(x => x.m.neutro && x.m.neutro_frac >= 0.03), pl = ok_.filter(x => x.m.pele_angulo !== null && x.m.pele_angulo !== undefined);
  const mal = [...nm.filter(x => Math.abs(x.m.neutro_rg) > 4 || Math.abs(x.m.neutro_bg) > 4).map(x => `t=${x.t.toFixed(1)} neutro R−G ${x.m.neutro_rg.toFixed(1)} B−G ${x.m.neutro_bg.toFixed(1)}`),
    ...pl.filter(x => Math.abs(x.m.pele_angulo - 123) > 12).map(x => `t=${x.t.toFixed(1)} pele ${x.m.pele_angulo.toFixed(0)}°`)];
  const mx = (xs) => xs.length ? Math.max(...xs).toFixed(1) : '-';
  ck('IG12', ok_.length > 0 && mal.length === 0,
    ok_.length === 0 ? 'sem quadro de prova medido' : mal.length ? `fora da faixa: ${mal.join('; ')}` :
      `${nm.length} quadro(s) com neutro (pior |R−G| ${mx(nm.map(x => Math.abs(x.m.neutro_rg)))}, |B−G| ${mx(nm.map(x => Math.abs(x.m.neutro_bg)))}; limite 4)` + (nm.length ? '' : ' [sem área neutra mensurável: não aplicável ao neutro]') +
      `; ${pl.length} quadro(s) com pele (ângulo ${pl.length ? pl.map(x => x.m.pele_angulo.toFixed(0)).join('/') : '-'}°; faixa 111–135)` + (pl.length ? '' : ' [nenhum rosto detectado: pele não medida]'));

  // IG13
  const lumaV = ok_.length ? ok_.reduce((s, x) => s + x.m.luma, 0) / ok_.length : null;
  const mE = ok_.filter(x => x.m.estourado > 0.02), mS = ok_.filter(x => x.m.esmagado > 0.06);
  ck('IG13', lumaV !== null && lumaV >= 70 && lumaV <= 150 && mE.length === 0 && mS.length === 0,
    lumaV === null ? 'sem quadro de prova' : `luma média ${lumaV.toFixed(1)} (70–150); estourado máx ${(100 * Math.max(...ok_.map(x => x.m.estourado))).toFixed(2)} % (≤ 2); esmagado máx ${(100 * Math.max(...ok_.map(x => x.m.esmagado))).toFixed(2)} % (≤ 6) em ${ok_.length} quadros` +
      (mE.length || mS.length ? ` — fora: ${[...mE.map(x => `t=${x.t.toFixed(1)} estourado`), ...mS.map(x => `t=${x.t.toFixed(1)} esmagado`)].join(', ')}` : ''));

  // IG14: a medida é o movimento global de alta frequência (fluxo óptico); em enquadramento fechado o assunto em movimento também entra nela.
  // Por isso o plano passa se o residual ficou <= 1,0 px OU se não ficou pior que o do bruto no MESMO enquadramento (recorte/zoom do plano).
  const lutasC = require('../lutas/compor');
  const est = camera.filter(p => p.estabilizado), trem = est.map(p => {
    const r = py(['tremor', limpo, String(p.t), String(Math.max(0.5, p.dur - 0.1))]).rms_px;
    let b = null;
    if (r > 1.0) b = py(['tremor', abs(p.arquivo), String(p.in), String(Math.max(0.5, p.dur - 0.1)), lutasC.filtroPlano({ zoom: p.zoom, fx: p.fx, fy: p.fy, velocidade: 1 })]).rms_px;
    return { p, r, b };
  });
  const altos = trem.filter(x => x.r > 1.0 && !(x.b !== null && x.r <= x.b * 1.05));
  ck('IG14', altos.length === 0, est.length ? `${est.length} plano(s) estabilizado(s): residual ${trem.map(x => `${x.r.toFixed(2)}${x.b !== null ? ` (bruto no mesmo enquadramento ${x.b.toFixed(2)})` : ''}`).join(', ')} px (≤ 1,0, ou não pior que o bruto no mesmo enquadramento)` + (altos.length ? ` — pior que o bruto: t=${altos.map(x => x.p.t).join(', ')}` : '')
    : `nenhum plano ficou estabilizado (tremor medido ≤ 0,7 px, plano < 1,5 s ou estabilização revertida por não reduzir o tremor: ${camera.filter(p => p.estabilizacao_revertida).length} revertido(s))`);

  // IG15
  const [vt, vb] = py(['voz', path.join(peca, 'trabalho', 'voz.wav'), path.join(peca, 'trabalho', 'voz-bruta.wav')]);
  ck('IG15', vt.snr_db >= 30 && vt.e250_350_pct <= vb.e250_350_pct && vt.pico < 0.99,
    `voz tratada: piso ${vt.piso_db} dB, fala ${vt.fala_db} dB, margem ${vt.snr_db} dB (≥ 30; bruto ${vb.snr_db}); 250–350 Hz ${vt.e250_350_pct} % (bruto ${vb.e250_350_pct} %, não pode subir); pico ${vt.pico} (< 0,99)`);

  // IG18 (2026-10-27, "ainda tem lugar": "essa parte do áudio ficou ruim e não deu para ouvir"): nenhuma palavra falada pode ficar mais
  // de 12 dB abaixo da mediana das palavras da peça, medido na voz tratada (o gate e o NR do perfil derrubavam a voz baixa 10 a 25 dB).
  // 12 dB vem do pior caso do bruto nas 5 peças do lote 1 (6 dB abaixo da mediana); acima disso o trecho some na sala/fone
  const ant18 = anteriores.IG18;
  const anterior = (txt) => res.push({ id: 'IG18', ok: true, anterior: true, txt: `anterior à regra (vigente desde ${ant18.vigente_desde}; peça verificada em ${ant18.peca_verificada_em}; registro/regras-anteriores.json): ${txt}` });
  if (!Array.isArray(plano.voz_palavras) || !plano.voz_palavras.length) {
    const txt = 'registro sem medida por palavra (refaça com compor.js ou --so-voz)';
    if (ant18 && ant18.sem_medida) anterior(txt); else ck('IG18', false, txt);
  } else {
    const rv = spawnSync('ffmpeg', ['-v', 'error', '-i', path.join(peca, 'trabalho', 'voz.wav'), '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], { maxBuffer: 1 << 28 });
    const x = new Float32Array(rv.stdout.buffer, rv.stdout.byteOffset, Math.floor(rv.stdout.length / 4));
    const nv = plano.voz_palavras.map(p => {
      const a = Math.max(0, Math.floor(p.t * 48000)), b = Math.min(x.length, Math.floor((p.t + p.dur) * 48000)); let s = 0; for (let i = a; i < b; i++) s += x[i] * x[i];
      return { ...p, db: 20 * Math.log10(Math.max(Math.sqrt(s / Math.max(1, b - a)), 1e-6)) };
    });
    const ord = nv.map(p => p.db).sort((a, b) => a - b), med = ord[Math.floor(ord.length / 2)];
    const baixas = nv.filter(p => p.db < med - 12);
    const registradas = new Set(((ant18 && ant18.palavras) || []).map(p => `${p.txt}@${Number(p.t).toFixed(2)}`));
    const cobertas = baixas.length && ant18 && baixas.every(p => registradas.has(`${p.txt}@${Number(p.t).toFixed(2)}`));
    (cobertas ? (ok, txt) => anterior(txt) : (ok, txt) => ck('IG18', ok, txt))(baixas.length === 0, baixas.length
      ? `${baixas.length} palavra(s) mais de 12 dB abaixo da mediana (${med.toFixed(1)} dB): ${baixas.map(p => `"${p.txt}" t=${p.t} ${p.db.toFixed(1)} dB`).join('; ')}`
      : `${nv.length} palavras; mediana ${med.toFixed(1)} dB, a mais baixa ${(Math.min(...nv.map(p => p.db)) - med).toFixed(1)} dB da mediana (limite −12)`);
  }

  // IG16
  const seq = []; camera.forEach(p => { const x = ok_.find(y => y.p === p); if (x) seq.push(x); });
  const de = []; for (let i = 1; i < seq.length; i++) { const a = seq[i - 1].m.lab, b = seq[i].m.lab; de.push({ t: seq[i].p.t, v: Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) }); }
  const dAlto = de.filter(x => x.v > 8);
  ck('IG16', seq.length >= 2 && dAlto.length === 0, seq.length < 2 ? 'menos de 2 planos de câmera medidos' : `ΔE entre planos consecutivos: ${de.map(x => x.v.toFixed(1)).join(', ')} (≤ 8)` + (dAlto.length ? ` — acima em t=${dAlto.map(x => x.t).join(', ')}` : ''));

  for (const r of res) console.log(`${r.anterior ? 'ANTERIOR' : r.ok ? 'OK ' : 'REPROVA'} ${r.id}  ${r.txt}`);
  const falhou = res.filter(r => !r.ok), ant = res.filter(r => r.anterior);
  console.log(falhou.length ? `\n${falhou.length} critério(s) reprovado(s)`
    : ant.length ? `\nfamília igreja: passou, com ${ant.length} critério(s) mais novo(s) que a peça (${ant.map(r => r.id).join(', ')}): ver registro/regras-anteriores.json antes de publicar`
    : '\nfamília igreja: todos os critérios passaram (IG1–IG18)');
  process.exit(falhou.length ? 1 : 0);
}
main();
