/**
 * trilha.js — trilha sintetizada da família `lutas`, para voz de manifesto (receita A).
 *
 * A casa não usa amostra de terceiros sem licença conferida (mesma regra de `aula-desenhada/audio.js`), então a música
 * nasce em código. Desenho para fala de afirmação, não de tensão:
 *   cama    acorde sustentado (Lá menor – Fá – Dó – Sol), três vozes levemente desafinadas, filtro que abre devagar
 *   piano   nota de arpejo em colcheias, timbre de corda percutida (harmônicos com decaimento), entra no 2º compasso
 *   pulso   bumbo macio nos tempos 1 e 3 a partir do 3º compasso (memória "música audível com pulso", 2026-10-19)
 *   chimbal ruído curto no contratempo, só na segunda metade, para a fala ganhar chão perto do fecho
 *   fecho   último compasso no acorde de Lá menor aberto, sem pulso
 *
 * gerarTrilha(destino, duracao, { bpm = 84, seed = 7 }) grava WAV estéreo 48 kHz 16 bits.
 */
'use strict';
const fs = require('fs');
const SR = 48000;

function prng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const midi = (n) => 440 * Math.pow(2, (n - 69) / 12);

function gravarWav(destino, L, R) {
  const n = L.length, buf = Buffer.alloc(44 + n * 4);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 4, 4); buf.write('WAVE', 8); buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24);
  buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(n * 4, 40);
  let pico = 0; for (let i = 0; i < n; i++) pico = Math.max(pico, Math.abs(L[i]), Math.abs(R[i]));
  const g = pico > 0 ? 0.89 / pico : 1;
  for (let i = 0; i < n; i++) {
    buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, L[i] * g)) * 32767), 44 + i * 4);
    buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, R[i] * g)) * 32767), 46 + i * 4);
  }
  fs.writeFileSync(destino, buf);
}

function gerarTrilha(destino, duracao, { bpm = 84, seed = 7 } = {}) {
  const rnd = prng(seed), beat = 60 / bpm, comp = 4 * beat;
  const n = Math.ceil(duracao * SR), L = new Float32Array(n), R = new Float32Array(n);
  // Am – F – C – G (raiz, terça, quinta), uma por compasso
  const acordes = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]];
  const nComp = Math.ceil(duracao / comp);
  const ultimo = nComp - 1;

  // cama: dente de serra suave (soma de 6 harmônicos) com filtro passa-baixa de um polo que abre ao longo da peça
  let lpL = 0, lpR = 0;
  for (let i = 0; i < n; i++) {
    const t = i / SR, c = Math.min(Math.floor(t / comp), ultimo);
    const ac = c === ultimo ? acordes[0] : acordes[c % 4];
    let sL = 0, sR = 0;
    for (const [k, nota] of ac.entries()) {
      const f = midi(nota - 12);
      for (let h = 1; h <= 6; h++) {
        sL += Math.sin(2 * Math.PI * f * h * 1.0015 * t + k) / (h * 1.6);
        sR += Math.sin(2 * Math.PI * f * h * 0.9985 * t + k * 1.7) / (h * 1.6);
      }
    }
    const abre = 0.035 + 0.06 * Math.min(1, t / duracao);
    const env = Math.min(1, t / 2.5) * 0.06;
    lpL += abre * (sL - lpL); lpR += abre * (sR - lpR);
    L[i] += lpL * env; R[i] += lpR * env;
  }

  // piano: colcheias sobre o acorde, a partir do 2º compasso
  const colcheia = beat / 2;
  for (let c = 1; c < nComp; c++) {
    const ac = c === ultimo ? acordes[0] : acordes[c % 4];
    const padrao = [0, 1, 2, 1, 2, 0, 1, 2];
    for (let k = 0; k < 8; k++) {
      if (c === ultimo && k > 0) break;
      const t0 = c * comp + k * colcheia; if (t0 >= duracao) break;
      const nota = ac[padrao[k]] + 12 + (k === 4 ? 12 : 0), f = midi(nota);
      const dur = c === ultimo ? 3.5 : 1.1, i0 = Math.floor(t0 * SR), i1 = Math.min(n, i0 + Math.floor(dur * SR));
      const vel = 0.10 + rnd() * 0.03, pan = 0.35 + rnd() * 0.3;
      for (let i = i0; i < i1; i++) {
        const t = (i - i0) / SR, env = Math.exp(-t * (c === ultimo ? 1.2 : 3.2)) * Math.min(1, t / 0.004);
        const s = (Math.sin(2 * Math.PI * f * t) + 0.45 * Math.sin(4 * Math.PI * f * t) * Math.exp(-t * 4) + 0.2 * Math.sin(6 * Math.PI * f * t) * Math.exp(-t * 7)) * env * vel;
        L[i] += s * (1 - pan); R[i] += s * pan;
      }
    }
  }

  // bumbo nos tempos 1 e 3 a partir do 3º compasso; chimbal no contratempo na segunda metade
  for (let c = 2; c < ultimo; c++) {
    for (let b = 0; b < 4; b++) {
      const t0 = c * comp + b * beat; if (t0 >= duracao) break;
      if (b === 0 || b === 2) {
        const i0 = Math.floor(t0 * SR), i1 = Math.min(n, i0 + Math.floor(0.45 * SR));
        for (let i = i0; i < i1; i++) {
          const t = (i - i0) / SR, f = 48 + 70 * Math.exp(-t * 22);
          const s = Math.sin(2 * Math.PI * f * t) * Math.exp(-t * 7) * 0.55;
          L[i] += s; R[i] += s;
        }
      }
      if (c >= nComp / 2) {
        const i0 = Math.floor((t0 + beat / 2) * SR), i1 = Math.min(n, i0 + Math.floor(0.06 * SR));
        let hp = 0, prev = 0;
        for (let i = i0; i < i1; i++) {
          const x = rnd() * 2 - 1; hp = 0.85 * (hp + x - prev); prev = x;
          const s = hp * Math.exp(-((i - i0) / SR) * 60) * 0.05;
          L[i] += s * 0.8; R[i] += s * 1.2;
        }
      }
    }
  }
  gravarWav(destino, L, R);
  return destino;
}

// ======================================================================================================
// Estilos das peças sem fala (cinema.js), um por referência do usuário. Mesma regra: tudo sintetizado aqui.
//   ambiente   R1  drone escuro, piano grave esparso, batimento de coração; sem pulso marcado (BPM ~60)
//   tensao     R2/R4  drone com tremolo, pulso em todo tempo, tique em semicolcheia, cluster que cresce (BPM 100)
//   phonk      R6  808 com glissando e saturação, cowbell em menor, palma em 2 e 4, chimbal com rufos (BPM 150)
//   marca      R5  preto quase mudo, pulso de tambor que cresce, trecho escuro só com drone e coração (BPM 90)
//   aftermovie R7  bumbo em todo tempo, chimbal aberto no contratempo, baixo e acordes maiores (BPM 120)
// A grade de batida é exata (t = inicio + n·60/bpm): planejar.py corta sobre ela sem precisar detectar batida.
// ======================================================================================================

function criarBus(duracao) { const n = Math.ceil(duracao * SR); return { n, L: new Float32Array(n), R: new Float32Array(n) }; }
function somar(bus, i0, amostras, pan = 0.5, ganho = 1) {
  for (let k = 0; k < amostras.length; k++) { const i = i0 + k; if (i < 0 || i >= bus.n) continue; bus.L[i] += amostras[k] * ganho * (1 - pan) * 2 * 0.5; bus.R[i] += amostras[k] * ganho * pan; }
}
const env = (t, a, d) => Math.min(1, t / Math.max(a, 1e-4)) * Math.exp(-t * d);
function bumbo(f0 = 52, f1 = 150, dec = 7, dur = 0.5) {
  const n = Math.floor(dur * SR), o = new Float32Array(n); let ph = 0;
  for (let k = 0; k < n; k++) { const t = k / SR; const f = f0 + (f1 - f0) * Math.exp(-t * 28); ph += 2 * Math.PI * f / SR; o[k] = Math.sin(ph) * env(t, 0.002, dec); }
  return o;
}
function oitooito(nota, dur, rnd, glide = 0) {
  const n = Math.floor(dur * SR), o = new Float32Array(n); let ph = 0;
  for (let k = 0; k < n; k++) { const t = k / SR; const f = midi(nota + glide * Math.min(1, t / 0.12)) * (1 + 0.5 * Math.exp(-t * 40)); ph += 2 * Math.PI * f / SR; o[k] = Math.tanh(2.2 * Math.sin(ph)) * env(t, 0.003, 2.2) * 0.8; }
  return o;
}
function ruido(dur, rnd, { dec = 30, hp = 0.85, tom = 0, f = 200 } = {}) {
  const n = Math.floor(dur * SR), o = new Float32Array(n); let h = 0, prev = 0;
  for (let k = 0; k < n; k++) { const t = k / SR, x = rnd() * 2 - 1; h = hp * (h + x - prev); prev = x; o[k] = (h + tom * Math.sin(2 * Math.PI * f * t)) * env(t, 0.001, dec); }
  return o;
}
function tom(f, dur, { forma = 'sine', dec = 3, amp = 0.3, a = 0.004 } = {}) {
  const n = Math.floor(dur * SR), o = new Float32Array(n);
  for (let k = 0; k < n; k++) {
    const t = k / SR, p = (f * t) % 1;
    const s = forma === 'quadrada' ? (p < 0.5 ? 1 : -1) * 0.6 : forma === 'serra' ? (2 * p - 1) * 0.6 : Math.sin(2 * Math.PI * p) + 0.3 * Math.sin(4 * Math.PI * f * t) * Math.exp(-t * 5);
    o[k] = s * env(t, a, dec) * amp;
  }
  return o;
}
function cama(bus, notas, t0, t1, amp, abre = 0.04, detune = 0.0018) {
  const i0 = Math.floor(t0 * SR), i1 = Math.min(bus.n, Math.floor(t1 * SR)); let lL = 0, lR = 0;
  for (let i = i0; i < i1; i++) {
    const t = i / SR, tl = t - t0; let sL = 0, sR = 0;
    for (const [k, nota] of notas.entries()) { const f = midi(nota); for (let h = 1; h <= 5; h++) { sL += Math.sin(2 * Math.PI * f * h * (1 + detune) * t + k) / (h * 1.7); sR += Math.sin(2 * Math.PI * f * h * (1 - detune) * t + k * 1.3) / (h * 1.7); } }
    lL += abre * (sL - lL); lR += abre * (sR - lR);
    const e = Math.min(1, tl / 1.2) * Math.min(1, (t1 - t) / 0.8) * amp;
    bus.L[i] += lL * e; bus.R[i] += lR * e;
  }
}
function reverb(bus, mix = 0.25) {
  const combos = [1557, 1617, 1491, 1422].map(x => Math.round(x * SR / 44100));
  for (const canal of [bus.L, bus.R]) {
    const seco = Float32Array.from(canal), mol = new Float32Array(canal.length);
    for (const [j, d] of combos.entries()) { const b = new Float32Array(d); let p = 0; for (let i = 0; i < canal.length; i++) { const y = b[p]; b[p] = seco[i] + y * (0.80 - j * 0.02); p = (p + 1) % d; mol[i] += y * 0.25; } }
    for (let i = 0; i < canal.length; i++) canal[i] = seco[i] * (1 - mix) + mol[i] * mix;
  }
}

function gerarTrilhaEstilo(destino, duracao, { estilo = 'tensao', bpm, seed = 7, inicio = 0, escuro = null } = {}) {
  if (estilo === 'manifesto') return gerarTrilha(destino, duracao, { bpm: bpm || 84, seed });
  const rnd = prng(seed), B = criarBus(duracao);
  const beat = 60 / (bpm || { ambiente: 60, tensao: 100, phonk: 150, marca: 90, aftermovie: 120 }[estilo] || 100);
  const nBeats = Math.ceil((duracao - inicio) / beat);
  const at = (b) => Math.floor((inicio + b * beat) * SR);

  if (estilo === 'ambiente') {
    cama(B, [33, 40, 45], 0, duracao, 0.10, 0.02, 0.003);
    const notas = [45, 48, 52, 50, 45, 43];
    for (let t = 1.2, k = 0; t < duracao - 1; t += 2.2 + rnd() * 1.2, k++) somar(B, Math.floor(t * SR), tom(midi(notas[k % notas.length]), 3, { dec: 1.1, amp: 0.22 }), 0.4 + rnd() * 0.2);
    for (let t = 0.8; t < duracao - 0.5; t += 1.45) { somar(B, Math.floor(t * SR), bumbo(45, 70, 12, 0.3), 0.5, 0.35); somar(B, Math.floor((t + 0.22) * SR), bumbo(42, 60, 14, 0.3), 0.5, 0.22); }
    reverb(B, 0.35);
  }
  if (estilo === 'tensao') {
    const i1 = B.n;
    for (let i = 0; i < i1; i++) { const t = i / SR, trem = 0.6 + 0.4 * Math.sin(2 * Math.PI * 4 * t); const s = (Math.sin(2 * Math.PI * 55 * t) + 0.5 * Math.sin(2 * Math.PI * 82.4 * t)) * trem * 0.12 * Math.min(1, t / 0.6); B.L[i] += s; B.R[i] += s; }
    cama(B, [57, 58, 64], 0, duracao, 0.05 + 0.0, 0.015);
    for (let b = 0; b < nBeats; b++) somar(B, at(b), bumbo(48, 120, 9, 0.35), 0.5, 0.55);
    for (let b = 0; b < nBeats * 4; b++) somar(B, at(b / 4), ruido(0.04, rnd, { dec: 90 }), 0.3 + 0.4 * (b % 2), b % 4 === 2 ? 0.10 : 0.05);
    reverb(B, 0.18);
  }
  if (estilo === 'phonk') {
    const raizes = [38, 38, 41, 36];
    const sino = [74, 77, 74, 72, 69, 72, 74, 0, 77, 74, 72, 69, 72, 0, 74, 72];
    for (let b = 0; b < nBeats; b++) {
      const comp = Math.floor(b / 4), noComp = b % 4;
      if (noComp === 0 || (noComp === 2 && rnd() < 0.5)) somar(B, at(b), oitooito(raizes[comp % 4], beat * 1.8, rnd, noComp === 2 ? -2 : 0), 0.5, 0.9);
      if (noComp === 1 || noComp === 3) somar(B, at(b), ruido(0.18, rnd, { dec: 18, hp: 0.6, tom: 0.4, f: 190 }), 0.5, 0.55);
      for (let s = 0; s < 4; s++) { const rufo = noComp === 3 && comp % 2 === 1 && s >= 2; for (let r = 0; r < (rufo ? 3 : 1); r++) somar(B, at(b + s / 4 + r / 12), ruido(0.03, rnd, { dec: 120 }), 0.65, rufo ? 0.12 : 0.08); }
      for (let e = 0; e < 2; e++) { const nota = sino[(b * 2 + e) % sino.length]; if (nota) { const c = tom(midi(nota), 0.22, { forma: 'quadrada', dec: 14, amp: 0.10 }), c2 = tom(midi(nota + 7) * 1.0, 0.22, { forma: 'quadrada', dec: 16, amp: 0.06 }); somar(B, at(b + e / 2), c, 0.35); somar(B, at(b + e / 2), c2, 0.65); } }
    }
    for (let i = 0; i < B.n; i++) { B.L[i] = Math.tanh(B.L[i] * 1.6); B.R[i] = Math.tanh(B.R[i] * 1.6); }
  }
  if (estilo === 'marca') {
    const [e0, e1] = escuro || [duracao * 0.62, duracao * 0.85];
    for (let i = 0; i < B.n; i++) { const t = i / SR, s = Math.sin(2 * Math.PI * 41 * t) * 0.10 * Math.min(1, t / 1.5); B.L[i] += s; B.R[i] += s; }
    cama(B, [45, 52, 57, 60], inicio, e0, 0.06, 0.03);
    cama(B, [41, 48, 53, 57], e1, duracao, 0.07, 0.05);
    for (let b = 0; b < nBeats; b++) {
      const t = inicio + b * beat; if (t >= e0 && t < e1) continue;
      const cresce = Math.min(1, b / 16);
      somar(B, at(b), bumbo(60, 160, 8, 0.4), 0.5, 0.35 + 0.35 * cresce);
      if (b % 2 === 1) somar(B, at(b + 0.5), tom(midi(64 + (b % 8 > 3 ? 3 : 0)), 0.5, { dec: 5, amp: 0.12 }), 0.6);
    }
    for (let t = e0 + 0.3; t < e1; t += 1.2) { somar(B, Math.floor(t * SR), bumbo(44, 70, 12, 0.3), 0.5, 0.45); somar(B, Math.floor((t + 0.2) * SR), bumbo(42, 60, 14, 0.3), 0.5, 0.3); }
    reverb(B, 0.25);
  }
  if (estilo === 'aftermovie') {
    const acordes = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]];
    for (let b = 0; b < nBeats; b++) {
      const comp = Math.floor(b / 4), ac = acordes[comp % 4], intro = comp < 2;
      somar(B, at(b), bumbo(50, 140, 8, 0.4), 0.5, intro ? 0.25 : 0.75);
      if (!intro) somar(B, at(b + 0.5), ruido(0.12, rnd, { dec: 20 }), 0.6, 0.10);
      if (!intro && (b % 4 === 1 || b % 4 === 3)) somar(B, at(b), ruido(0.15, rnd, { dec: 22, hp: 0.6, tom: 0.3, f: 220 }), 0.5, 0.35);
      somar(B, at(b + 0.5), tom(midi(ac[0] - 24), 0.3, { forma: 'serra', dec: 8, amp: 0.22 }), 0.5);
      if (b % 2 === 0) for (const nt of ac) somar(B, at(b), tom(midi(nt), 0.6, { dec: 4, amp: 0.06 }), 0.3 + rnd() * 0.4);
    }
    reverb(B, 0.15);
  }
  gravarWav(destino, B.L, B.R);
  return destino;
}

// Efeitos de corte: impacto, whoosh, subida, flash, glitch, tique de projetor
function gerarSfx(destino, tipo, { seed = 3 } = {}) {
  const rnd = prng(seed), dur = { hit: 1.2, whoosh: 0.6, riser: 1.6, flash: 0.25, glitch: 0.3, tique: 0.08 }[tipo] || 0.5, B = criarBus(dur);
  if (tipo === 'hit') { somar(B, 0, bumbo(34, 90, 3.2, 1.2), 0.5, 1); somar(B, 0, ruido(0.12, rnd, { dec: 25, hp: 0.5 }), 0.5, 0.6); reverb(B, 0.3); }
  if (tipo === 'whoosh') { let lp = 0; for (let i = 0; i < B.n; i++) { const t = i / SR, x = rnd() * 2 - 1, a = 0.02 + 0.3 * Math.pow(t / dur, 2); lp += a * (x - lp); const e = Math.sin(Math.PI * Math.min(1, t / dur)) * Math.pow(t / dur, 1.5); B.L[i] += lp * e * (1 - t / dur); B.R[i] += lp * e * (t / dur); } }
  if (tipo === 'riser') { let lp = 0; for (let i = 0; i < B.n; i++) { const t = i / SR, x = rnd() * 2 - 1, a = 0.01 + 0.4 * Math.pow(t / dur, 3); lp += a * (x - lp); const s = lp * (t / dur) + 0.15 * Math.sin(2 * Math.PI * (200 + 900 * Math.pow(t / dur, 2)) * t) * (t / dur); B.L[i] += s; B.R[i] += s; } }
  if (tipo === 'flash') { somar(B, 0, ruido(0.25, rnd, { dec: 18, hp: 0.95 }), 0.5, 0.8); somar(B, 0, tom(2400, 0.1, { dec: 40, amp: 0.3 }), 0.5); }
  if (tipo === 'glitch') { for (let i = 0; i < B.n; i++) { const t = i / SR, q = Math.round(Math.sin(2 * Math.PI * 110 * t) * 4) / 4, x = (rnd() < 0.3 ? rnd() * 2 - 1 : 0); B.L[i] += (q * 0.4 + x * 0.3) * (Math.floor(t * 40) % 2 ? 1 : 0.2); B.R[i] += (q * 0.4 - x * 0.3) * (Math.floor(t * 37) % 2 ? 1 : 0.2); } }
  if (tipo === 'tique') somar(B, 0, ruido(0.08, rnd, { dec: 80, hp: 0.7 }), 0.5, 0.8);
  gravarWav(destino, B.L, B.R);
  return destino;
}

if (require.main === module) {
  const [dest, dur, bpm, estilo] = process.argv.slice(2);
  if (estilo) gerarTrilhaEstilo(dest || 'trilha.wav', Number(dur || 30), { estilo, bpm: Number(bpm) || undefined });
  else gerarTrilha(dest || 'trilha.wav', Number(dur || 30), { bpm: Number(bpm || 84) });
  console.log('trilha gravada:', dest || 'trilha.wav');
}
module.exports = { gerarTrilha, gerarTrilhaEstilo, gerarSfx };
