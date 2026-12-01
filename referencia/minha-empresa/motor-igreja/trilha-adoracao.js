/**
 * trilha-adoracao.js — trilha sintetizada da família `igreja`, estilo "adoracao" (fundo de ministração).
 *
 * Tudo nasce em código; não há amostra de terceiros, então não há direito de terceiros a conferir.
 * Desenho (ESPEC.md, item 8):
 *   pad       acorde sustentado: três vozes levemente desafinadas por nota, harmônicos suaves, passa-baixa que respira,
 *             ataque de 1,5 s e saída de 1,8 s sobre o acorde seguinte (sem corte)
 *   progressão I–V–vi–IV no tom pedido, um acorde a cada 2 compassos (8 tempos)
 *   piano     nota de tríade nos tempos fortes (1 e 3 de cada compasso), envelope percussivo com harmônicos que
 *             decaem mais rápido que a fundamental, par de cordas desafinado (batimento), martelo curto; humanizado
 *   sub       seno na tônica (uma oitava abaixo do pad), sem rufar, só dá chão
 *   reverb    Freeverb simplificado (8 combs com amortecimento + 4 allpass) sobre pad e piano
 *   sem bateria, sem chimbal, sem pulso de bumbo.
 *
 * gerarTrilhaAdoracao(destino, duracao, { bpm = 72, tom = 'D', seed = 3 }) grava WAV estéreo 48 kHz 16 bits.
 */
'use strict';
const fs = require('fs');
const SR = 48000;

const PC = { C: 0, 'C#': 1, Db: 1, D: 2, 'D#': 3, Eb: 3, E: 4, F: 5, 'F#': 6, Gb: 6, G: 7, 'G#': 8, Ab: 8, A: 9, 'A#': 10, Bb: 10, B: 11 };
const midi = (n) => 440 * Math.pow(2, (n - 69) / 12);

function prng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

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

const rms = (a) => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * a[i]; return Math.sqrt(s / Math.max(1, a.length)); };

// Freeverb simplificado. O ganho do sinal molhado é calibrado pelo RMS (não por constante) para o dosador `mix` ser previsível.
function reverb(L, R, mix) {
  const k = SR / 44100, N = L.length;
  const combs = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617].map(x => Math.round(x * k));
  const aps = [556, 441, 341, 225].map(x => Math.round(x * k));
  const fb = 0.87, damp = 0.28;
  const proc = (entrada, spread) => {
    const molhado = new Float32Array(N);
    for (const d0 of combs) {
      const d = d0 + spread, buf = new Float32Array(d); let p = 0, lp = 0;
      for (let i = 0; i < N; i++) {
        const y = buf[p]; lp = y * (1 - damp) + lp * damp; buf[p] = entrada[i] * 0.2 + lp * fb; p = (p + 1) % d; molhado[i] += y;
      }
    }
    for (const d0 of aps) {
      const d = d0 + spread, buf = new Float32Array(d); let p = 0;
      for (let i = 0; i < N; i++) { const b = buf[p], x = molhado[i]; molhado[i] = b - x; buf[p] = x + b * 0.5; p = (p + 1) % d; }
    }
    return molhado;
  };
  const mono = new Float32Array(N); for (let i = 0; i < N; i++) mono[i] = (L[i] + R[i]) * 0.5;
  const wL = proc(mono, 0), wR = proc(mono, Math.round(23 * k));
  const alvo = rms(mono) * 0.9, gl = rms(wL) > 0 ? alvo / rms(wL) : 0, gr = rms(wR) > 0 ? alvo / rms(wR) : 0;
  for (let i = 0; i < N; i++) { L[i] = L[i] * (1 - mix * 0.5) + wL[i] * gl * mix; R[i] = R[i] * (1 - mix * 0.5) + wR[i] * gr * mix; }
}

function gerarTrilhaAdoracao(destino, duracao, { bpm = 72, tom = 'D', seed = 3 } = {}) {
  if (bpm < 64 || bpm > 80) throw new Error(`adoracao: bpm ${bpm} fora de 64–80`);
  if (!(tom in PC)) throw new Error(`adoracao: tom "${tom}" desconhecido (use C, C#, Db, D, ... B)`);
  const rnd = prng(seed), beat = 60 / bpm, chordDur = 8 * beat;
  const n = Math.ceil(duracao * SR), padL = new Float32Array(n), padR = new Float32Array(n);
  const pnL = new Float32Array(n), pnR = new Float32Array(n), subB = new Float32Array(n);
  const tonica = 48 + PC[tom];                                  // oitava 3
  const prog = [[0, [0, 4, 7]], [7, [0, 4, 7]], [9, [0, 3, 7]], [5, [0, 4, 7]]];   // I V vi IV
  const nAc = Math.ceil(duracao / chordDur) + 1;
  const acordes = Array.from({ length: nAc }, (_, k) => {
    const [grau, tri] = prog[k % 4], raiz = tonica + grau;
    return { t0: k * chordDur, raiz, notas: tri.map(i => raiz + i) };
  });
  // voicing do pad: cada nota levada para a faixa 53–69 (voice leading natural, sem saltos)
  const naFaixa = (m, lo, hi) => { while (m < lo) m += 12; while (m > hi) m -= 12; return m; };

  // ---- pad ----
  const ATQ = 1.5, REL = 1.8, detunes = [-0.0030, 0.0003, 0.0034];  // ~ -5, +0.5, +6 cents
  for (const ac of acordes) {
    const i0 = Math.max(0, Math.floor(ac.t0 * SR)), i1 = Math.min(n, Math.floor((ac.t0 + chordDur + REL) * SR));
    if (i0 >= n) continue;
    const notas = ac.notas.map(m => naFaixa(m, 53, 69));
    notas.push(ac.raiz - 12 < 45 ? ac.raiz : ac.raiz - 12);                 // raiz grave dobrando
    for (const [kn, nota] of notas.entries()) {
      const f = midi(nota);
      for (const [kv, dt] of detunes.entries()) {
        const ph0 = rnd() * 6.283, pan = kv === 0 ? 0.35 : kv === 1 ? 0.5 : 0.65;
        const w = 2 * Math.PI * f * (1 + dt) / SR;
        for (let i = i0; i < i1; i++) {
          const t = i / SR - ac.t0;
          const e = t < 0 ? 0 : t < ATQ ? Math.pow(Math.sin(Math.PI / 2 * t / ATQ), 2)
            : t < chordDur ? 1 : Math.pow(Math.cos(Math.PI / 2 * (t - chordDur) / REL), 2);
          if (e <= 0) continue;
          const ph = ph0 + w * i;
          let s = 0; for (let h = 1; h <= 6; h++) s += Math.sin(ph * h) / Math.pow(h, 1.5);
          s *= e * (kn === notas.length - 1 ? 0.3 : 1) / 3;
          padL[i] += s * (1 - pan) * 2; padR[i] += s * pan * 2;
        }
      }
    }
  }
  // passa-baixa de 2 polos que respira (corta o brilho de dente de serra; abre e fecha devagar)
  { let aL1 = 0, aL2 = 0, aR1 = 0, aR2 = 0;
    for (let i = 0; i < n; i++) {
      const t = i / SR, fc = 850 + 250 * Math.sin(2 * Math.PI * t / (chordDur * 1.0) - 1.2), a = 1 - Math.exp(-2 * Math.PI * fc / SR);
      aL1 += a * (padL[i] - aL1); aL2 += a * (aL1 - aL2); padL[i] = aL2;
      aR1 += a * (padR[i] - aR1); aR2 += a * (aR1 - aR2); padR[i] = aR2;
    } }

  // ---- piano: tempos fortes (1 e 3 de cada compasso), notas da tríade ----
  // desenho por acorde (8 tempos): 1 raiz+oitava grave · 3 terça · 5 quinta · 7 terça alta (mais leve)
  const nota = (ac, grau, oitava) => naFaixa(ac.notas[grau], oitava, oitava + 11);
  for (const ac of acordes) {
    const alvo = [
      { b: 0, ms: [nota(ac, 0, 60), ac.raiz - 12 + (ac.raiz - 12 < 43 ? 12 : 0)], v: 1.0 },
      { b: 2, ms: [nota(ac, 1, 64)], v: 0.78 },
      { b: 4, ms: [nota(ac, 2, 62), nota(ac, 0, 55)], v: 0.92 },
      { b: 6, ms: [nota(ac, 1, 69)], v: 0.62 },
    ];
    for (const ev of alvo) {
      for (const [kk, m] of ev.ms.entries()) {
        const t0 = ac.t0 + ev.b * beat + (rnd() - 0.5) * 0.024 + kk * 0.008;
        if (t0 >= duracao) continue;
        const f = midi(m), vel = ev.v * (0.9 + rnd() * 0.2) * (kk ? 0.7 : 1), pan = Math.max(0.2, Math.min(0.8, 0.5 + (m - 62) / 60));
        const dec = 1.15 + (m - 55) * 0.018, dur = 3.6, i0 = Math.floor(t0 * SR), i1 = Math.min(n, i0 + Math.floor(dur * SR));
        const B = 0.00035, cordas = [1.0000, 1.0004];
        for (const cf of cordas) {
          for (let h = 1; h <= 9; h++) {
            const fh = f * cf * h * Math.sqrt(1 + B * h * h); if (fh > 9000) break;
            const amp = vel * 0.17 / Math.pow(h, 1.15), dh = dec * (1 + 0.55 * (h - 1)), w = 2 * Math.PI * fh / SR;
            for (let i = i0; i < i1; i++) {
              const t = (i - i0) / SR, e = Math.exp(-t * dh) * Math.min(1, t / 0.003);
              if (e < 1e-4) break;
              const s = Math.sin(w * (i - i0)) * e * amp;
              pnL[i] += s * (1 - pan) * 2; pnR[i] += s * pan * 2;
            }
          }
        }
        // martelo: estalo curto e escuro
        let lp = 0;
        for (let i = i0; i < Math.min(n, i0 + Math.floor(0.012 * SR)); i++) {
          const t = (i - i0) / SR; lp += 0.25 * ((rnd() * 2 - 1) - lp);
          const s = lp * Math.exp(-t * 300) * vel * 0.05; pnL[i] += s; pnR[i] += s;
        }
      }
    }
  }

  // ---- sub-grave na tônica: uma oitava abaixo do pad, entra devagar, ondula pouco ----
  { const f = midi(tonica - 12);                                // tônica uma oitava abaixo do pad (C2 = 65 Hz no mínimo)
    const w = 2 * Math.PI * f / SR;
    for (let i = 0; i < n; i++) {
      const t = i / SR, e = Math.min(1, t / 3.0) * (0.85 + 0.15 * Math.sin(2 * Math.PI * t / (chordDur * 2)));
      subB[i] = (Math.sin(w * i) + 0.25 * Math.sin(2 * w * i)) * e * 0.045;
    } }

  // ---- mistura: pad + piano na reverb, sub seco ----
  const L = new Float32Array(n), R = new Float32Array(n);
  for (let i = 0; i < n; i++) { L[i] = padL[i] * 0.22 + pnL[i]; R[i] = padR[i] * 0.22 + pnR[i]; }
  reverb(L, R, 0.42);
  // brilho extra do conjunto contido (passa-baixa de 1 polo a ~6,5 kHz) e sub por cima
  { const a = 1 - Math.exp(-2 * Math.PI * 6500 / SR); let l = 0, r = 0;
    for (let i = 0; i < n; i++) { l += a * (L[i] - l); r += a * (R[i] - r); L[i] = l + subB[i]; R[i] = r + subB[i]; } }
  // entrada suave e saída de 2 s
  const fi = Math.floor(0.8 * SR), fo = Math.min(n, Math.floor(2.0 * SR));
  for (let i = 0; i < Math.min(fi, n); i++) { const g = i / fi; L[i] *= g; R[i] *= g; }
  for (let i = 0; i < fo; i++) { const g = i / fo, j = n - fo + i; if (j >= 0) { L[j] *= 1 - g; R[j] *= 1 - g; } }
  gravarWav(destino, L, R);
  return destino;
}

if (require.main === module) {
  const [dest, dur, bpm, tom, seed] = process.argv.slice(2);
  gerarTrilhaAdoracao(dest || 'trilha-adoracao.wav', Number(dur || 30), { bpm: Number(bpm || 72), tom: tom || 'D', seed: Number(seed || 3) });
  console.log('trilha gravada:', dest || 'trilha-adoracao.wav');
}
module.exports = { gerarTrilhaAdoracao };
