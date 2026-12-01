#!/usr/bin/env node
/**
 * antes-depois.js — prova do tratamento (TRATAMENTO.md, "O que continua humano"). Roda no fim do compor.js.
 * Uso: node producao/video/igreja/antes-depois.js <peça>
 *   → <peça>/registro/antes-depois/folha.jpg        até 6 pares de quadros, ANTES (esquerda) | DEPOIS (direita)
 *     <peça>/registro/antes-depois/voz-antes.wav    10 s da voz bruta, no mesmo volume da tratada
 *     <peça>/registro/antes-depois/voz-depois.wav   os mesmos 10 s tratados
 *     <peça>/registro/antes-depois/medidas.json     SNR, piso, energia 250-350 Hz, luma, neutro, pele, ruído: antes e depois
 * "Antes" = o que o motor entregava sem a etapa: mesmo trecho do bruto, mesmo recorte/zoom, só o look antigo (filtroPlano + filtroCor).
 * "Depois" = quadro de trabalho/video-limpo.mp4 (imagem tratada, sem legenda).
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync, spawnSync } = require('child_process');
const lutas = require('../lutas/compor');

const RAIZ = path.resolve(__dirname, '..', '..', '..');
const abs = (p) => path.isAbsolute(p) ? p : path.join(RAIZ, p);
const py = (args) => JSON.parse(execFileSync('python', ['-X', 'utf8', path.join(__dirname, 'medidas.py'), ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26 }));
const media = (xs) => { xs = xs.filter(x => x !== null && x !== undefined && !Number.isNaN(x)); return xs.length ? Number((xs.reduce((a, b) => a + b, 0) / xs.length).toFixed(2)) : null; };

function main() {
  const peca = abs(process.argv[2] || '');
  const m = JSON.parse(fs.readFileSync(path.join(peca, 'montagem.json'), 'utf8'));
  const pc = JSON.parse(fs.readFileSync(path.join(peca, 'registro', 'plano-cortes.json'), 'utf8'));
  const dir = path.join(peca, 'registro', 'antes-depois'), tmp = path.join(dir, '_quadros');
  fs.mkdirSync(tmp, { recursive: true });
  const ff = (args, cwd) => execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args], { cwd, stdio: ['ignore', 'pipe', 'pipe'] });

  // ---- pares de quadros
  const proibido = [...(pc.pb || []).map(x => [x.de - 0.25, x.ate + 0.25]), ...(pc.flashes || []).map(f => [f - 0.1, f + 0.15])];
  const livre = (t) => !proibido.some(([a, b]) => t >= a && t <= b);
  const cand = pc.planos.filter(p => p.tipo !== 'imagem' && p.tipo !== 'animacao');
  const passo = Math.max(1, cand.length / 6), esc = [];
  for (let k = 0; k < Math.min(6, cand.length); k++) esc.push(cand[Math.floor(k * passo)]);
  const arqs = [], antesPng = [], depoisPng = [], nomes = [];
  const corBase = (m.cor || {}), cor = lutas.filtroCor(corBase).split(','), ig = cor.findIndex(x => x.startsWith('noise'));
  if (ig >= 0) cor.splice(ig, 0, 'format=yuv420p');
  esc.forEach((p, k) => {
    const fr = [0.5, 0.3, 0.7, 0.15].find(f => livre(p.t + p.dur * f)) ?? 0.5, tp = p.t + p.dur * fr, ts = p.in + p.dur * fr * (p.velocidade || 1);
    const a = path.join(tmp, `antes-${k + 1}.png`), d = path.join(tmp, `depois-${k + 1}.png`);
    const emPb = (pc.pb || []).some(x => tp >= x.de && tp <= x.ate);
    const vf = [lutas.filtroPlano({ zoom: p.zoom, fx: p.fx, fy: p.fy, velocidade: 1 }), cor.join(','), emPb ? 'hue=s=0' : null].filter(Boolean).join(',');
    ff(['-ss', String(Math.max(0, ts - 0.2)), '-i', abs(p.arquivo), '-an', '-vf', vf, '-frames:v', '6', '-update', '1', a]);
    ff(['-ss', tp.toFixed(3), '-i', path.join(peca, 'trabalho', 'video-limpo.mp4'), '-an', '-frames:v', '1', '-update', '1', d]);
    antesPng.push(a); depoisPng.push(d); arqs.push(a, d); nomes.push({ plano: pc.planos.indexOf(p), perfil: p.perfil, t: Number(tp.toFixed(2)) });
  });
  execFileSync('python', ['-X', 'utf8', path.join(__dirname, 'folha.py'), path.join(dir, 'folha.jpg'), ...arqs], { stdio: 'ignore' });

  // ---- voz: 10 s antes/depois (a bruta já vem no mesmo volume: loudnorm linear nos dois)
  const t10 = Math.min(10, pc.voz_duracao);
  ff(['-i', path.join(peca, 'trabalho', 'voz-bruta.wav'), '-t', String(t10), '-ar', '48000', path.join(dir, 'voz-antes.wav')]);
  ff(['-i', path.join(peca, 'trabalho', 'voz.wav'), '-t', String(t10), '-ar', '48000', path.join(dir, 'voz-depois.wav')]);
  const [va, vd] = py(['voz', path.join(dir, 'voz-antes.wav'), path.join(dir, 'voz-depois.wav')]);
  const [vta, vtd] = py(['voz', path.join(peca, 'trabalho', 'voz-bruta.wav'), path.join(peca, 'trabalho', 'voz.wav')]);

  // ---- imagem: medidas dos mesmos quadros
  const ia = py(['imagem', ...antesPng]), id = py(['imagem', ...depoisPng]);
  const resumo = (xs) => ({
    luma_media: media(xs.map(x => x.luma)), estourado_pct: media(xs.map(x => x.estourado * 100)), esmagado_pct: media(xs.map(x => x.esmagado * 100)),
    neutro_R_menos_G: media(xs.map(x => x.neutro_rg)), neutro_B_menos_G: media(xs.map(x => x.neutro_bg)),
    pele_angulo: media(xs.map(x => x.pele_angulo)), ruido_area_escura_sigma: media(xs.map(x => x.ruido))
  });
  const sel = (o) => ({ piso_db: o.piso_db, fala_db: o.fala_db, snr_db: o.snr_db, e250_350_pct: o.e250_350_pct, e200_400_pct: o.e200_400_pct, centroide_hz: o.centroide_hz, pico: o.pico });
  const med = {
    gerado_por: 'producao/video/igreja/antes-depois.js', peca: pc.chave,
    como_ler: 'ANTES = mesmo trecho do bruto com o look antigo (sem tratamento); DEPOIS = imagem tratada (trabalho/video-limpo.mp4). Voz: bruta e tratada no mesmo volume (loudnorm linear).',
    voz_10s: { antes: sel(va), depois: sel(vd), delta_snr_db: Number((vd.snr_db - va.snr_db).toFixed(1)), delta_e250_350_pct: Number((vd.e250_350_pct - va.e250_350_pct).toFixed(2)) },
    voz_peca_inteira: { antes: sel(vta), depois: sel(vtd), delta_snr_db: Number((vtd.snr_db - vta.snr_db).toFixed(1)), delta_e250_350_pct: Number((vtd.e250_350_pct - vta.e250_350_pct).toFixed(2)) },
    imagem: { quadros: nomes, antes: resumo(ia), depois: resumo(id), por_quadro: nomes.map((n, i) => ({ ...n, antes: resumo([ia[i]]), depois: resumo([id[i]]) })) },
    medidas: 'SNR = RMS das janelas de 50 ms do quartil mais alto menos o piso (percentil 10); e250_350_pct = parcela da energia 100-8000 Hz da fala em 250-350 Hz; ângulo da pele no vectorscope (eixo da pele = 123°); neutro = média RGB das áreas de baixa saturação'
  };
  fs.writeFileSync(path.join(dir, 'medidas.json'), JSON.stringify(med, null, 1));
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`antes-depois: ${path.relative(RAIZ, path.join(dir, 'folha.jpg'))} (${esc.length} pares) · voz SNR ${va.snr_db} -> ${vd.snr_db} dB · 250-350 Hz ${va.e250_350_pct} -> ${vd.e250_350_pct} %`);
}
main();
