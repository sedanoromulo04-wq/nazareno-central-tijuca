#!/usr/bin/env node
/**
 * analisar.js — etapa 1 do tratamento (TRATAMENTO.md): perfil de imagem e áudio de cada take do culto.
 * Uso: node producao/video/igreja/analisar.js <pasta do culto> [--so IMG_5730,IMG_5712]
 *   → <pasta do culto>/catalogo/tratamento.json
 * A medição roda em Python (OpenCV, numpy, scipy) em medidas.py/analisar.py; este arquivo só chama e confere o resultado.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const RAIZ = path.resolve(__dirname, '..', '..', '..');
const abs = (p) => path.isAbsolute(p) ? p : path.join(RAIZ, p);

const pasta = process.argv[2];
if (!pasta) { console.error('uso: node producao/video/igreja/analisar.js <pasta do culto> [--so IMG_5730,IMG_5712]'); process.exit(2); }
const dir = abs(pasta);
const r = spawnSync('python', ['-X', 'utf8', path.join(__dirname, 'analisar.py'), dir, ...process.argv.slice(3)], { stdio: 'inherit', env: { ...process.env, PYTHONPATH: __dirname } });
if (r.status !== 0) { console.error('analisar.py falhou'); process.exit(r.status || 1); }
const arq = path.join(dir, 'catalogo', 'tratamento.json');
const j = JSON.parse(fs.readFileSync(arq, 'utf8'));
const ids = Object.keys(j.takes), sem = ids.filter(i => !j.takes[i].imagem || !j.takes[i].audio);
console.log(`${ids.length} takes no perfil; sem imagem ou áudio medido: ${sem.length ? sem.join(', ') : 'nenhum'}`);
const est = ids.filter(i => j.takes[i].imagem && j.takes[i].imagem.tremor.estabilizar).length;
const dn = [0, 1, 2].map(f => ids.filter(i => j.takes[i].imagem && j.takes[i].imagem.ruido.forca === f).length);
console.log(`estabilizar: ${est}; denoise 0/1/2: ${dn.join('/')}; alvo de luma ${j.alvo.luma_media}`);
