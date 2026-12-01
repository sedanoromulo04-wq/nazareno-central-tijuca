#!/usr/bin/env node
/**
 * verificar-video.js — portão determinístico de peça em vídeo.
 *
 * Confere o que é verificável por código, para que o subagente `qualidade`
 * gaste julgamento só no que exige julgamento (princípio 8 da constituição).
 *
 * Uso:
 *   node scripts/verificar-video.js <arquivo.mp4> [--max 45] [--min 10] [--prova]
 *
 * Aceita o arquivo na pasta `final/` de uma peça (producao/reels/<cliente>/<data>-<chave>/final/):
 * o plano vem de `registro/plano-cortes.json` e a prova vai para `verificacao/prova/`. Fora dessa
 * estrutura (vídeo de referência), vale o layout antigo, tudo ao lado do arquivo.
 *
 * O modelo é inferido: se existir `plano-cortes.json` (ver acima), vale
 * `cenas-e-canto` (metodo/modelos-reel.md); senão, `tela-e-rosto`. Quando o plano
 * declara a família (`"familia": "captação primeiro"` ou `"diagrama-minimo"`), só os
 * critérios de arquivo são medidos aqui e os do modelo ficam com o verificador da família
 * (`producao/video/scripts/corte-real-verificar.js` e `producao/diagrama-minimo/reel/verificar.js`).
 *
 * Saída: relatório por critério + código de saída 0 (passou) ou 1 (reprovou).
 *
 * LIMITE HONESTO do modelo `cenas-e-canto`: a detecção de cena por limiar acha
 * só parte das transições desenhadas (as suaves passam abaixo do limiar; foi
 * medido em 2026-09-18: 13 de 18 no primeiro Reel). Por isso a contagem de
 * cortes vem do PLANO que o compositor executou, e a detecção de cena entra só
 * como checagem cruzada: o vídeo renderizado precisa ter ao menos metade das
 * trocas que o plano declara. O plano prova o que se pretendeu; a checagem
 * cruzada prova que o arquivo não é só um plano bonito.
 */

const { execFileSync, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const LIMIARES = { claro: 140, escuro: 95, amostragem: 4, cena: 0.06 };

const ffprobe = (arquivo) => JSON.parse(execFileSync('ffprobe', [
  '-v', 'error',
  '-show_entries', 'format=duration,size',
  '-show_entries', 'stream=codec_type,width,height,duration',
  '-of', 'json', arquivo
], { encoding: 'utf8' }));

function saidaFfmpeg(args) {
  try {
    return execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', ...args],
      { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  } catch (e) { return e.stdout || ''; }
}

function luminanciaPorQuadro(arquivo) {
  const linhas = saidaFfmpeg(['-i', arquivo, '-vf', `fps=${LIMIARES.amostragem},signalstats,metadata=print:file=-`,
    '-an', '-f', 'null', '-']).replace(/\r/g, '').split('\n');
  const quadros = [];
  let t = null;
  for (const l of linhas) {
    const mt = l.match(/pts_time:([0-9.]+)/);
    if (mt) { t = parseFloat(mt[1]); continue; }
    const my = l.match(/lavfi\.signalstats\.YAVG=([0-9.]+)/);
    if (my && t !== null) { quadros.push({ t, y: parseFloat(my[1]) }); t = null; }
  }
  return quadros;
}

function blocos(quadros) {
  const passo = 1 / LIMIARES.amostragem;
  const cl = quadros.map(q => ({ t: q.t, k: q.y > LIMIARES.claro ? 'T' : (q.y < LIMIARES.escuro ? 'R' : '?') }));
  const bruto = [];
  let atual = null;
  for (const c of cl) {
    if (!atual || atual.k !== c.k) { if (atual) bruto.push(atual); atual = { k: c.k, ini: c.t, fim: c.t }; }
    else atual.fim = c.t;
  }
  if (atual) bruto.push(atual);
  return bruto.filter(b => !(b.k === '?' && (b.fim - b.ini) < 0.6))
    .map(b => ({ ...b, dur: +(b.fim - b.ini + passo).toFixed(2) }));
}

/** Cortes que a detecção de cena enxerga, sem contar eventos a menos de 0,5 s um do outro. */
function cortesDetectados(arquivo) {
  const linhas = saidaFfmpeg(['-i', arquivo, '-vf', `select='gt(scene,${LIMIARES.cena})',metadata=print:file=-`,
    '-an', '-f', 'null', '-']).replace(/\r/g, '').split('\n');
  const ts = linhas.map(l => (l.match(/pts_time:([0-9.]+)/) || [])[1]).filter(Boolean).map(parseFloat);
  const unicos = [];
  for (const t of ts) if (!unicos.length || t - unicos[unicos.length - 1] > 0.5) unicos.push(t);
  return unicos;
}

/** Volume integrado (LUFS) e pico do arquivo, pelo resumo do ebur128. */
function loudness(arquivo) {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-loglevel', 'info', '-i', arquivo, '-vn',
    '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  const s = r.stderr || '';
  const seg = s.slice(Math.max(0, s.lastIndexOf('Integrated loudness')));
  const I = seg.match(/I:\s+(-?[\d.]+) LUFS/), P = seg.match(/Peak:\s+(-?[\d.]+) dBFS/);
  return { I: I ? parseFloat(I[1]) : null, pico: P ? parseFloat(P[1]) : null };
}

/** Pasta da peça, se o arquivo está em <peça>/final/; senão null. */
function raizPeca(arquivo) {
  const dir = path.dirname(path.resolve(arquivo));
  return path.basename(dir) === 'final' ? path.dirname(dir) : null;
}

function extrairProva(arquivo) {
  const raiz = raizPeca(arquivo);
  const destino = raiz ? path.join(raiz, 'verificacao', 'prova') : path.join(path.dirname(arquivo), 'prova');
  fs.mkdirSync(destino, { recursive: true });
  // Resolução alta de propósito. Com miniaturas de 200 px o portão às cegas não conseguiu ler a
  // legenda e reprovou por "legenda ausente" um vídeo que a tinha em todos os quadros (2026-09-18).
  // O defeito era do material de prova, não da peça.
  for (const f of fs.readdirSync(destino)) if (/^(panorama|abertura)/.test(f)) fs.unlinkSync(path.join(destino, f));
  saidaFfmpeg(['-ss', '0', '-t', '3', '-i', arquivo, '-vf', 'fps=4,scale=360:-1,tile=4x3:padding=4:color=white',
    '-frames:v', '1', path.join(destino, 'abertura-3s.png'), '-y']);
  // uma folha a cada 8 quadros, um quadro a cada 1,5 s
  saidaFfmpeg(['-i', arquivo, '-vf', 'fps=1/1.5,scale=300:-1,tile=4x2:padding=6:color=white',
    '-f', 'image2', path.join(destino, 'panorama-%d.png'), '-y']);
  return destino;
}

function valor(args, nome, padrao) {
  const i = args.indexOf(nome);
  return i >= 0 && args[i + 1] ? parseFloat(args[i + 1]) : padrao;
}

function main() {
  const args = process.argv.slice(2);
  const arquivo = args.find(a => !a.startsWith('--') && !/^\d+(\.\d+)?$/.test(a));
  if (!arquivo) {
    console.error('uso: node scripts/verificar-video.js <arquivo.mp4> [--max 45] [--min 10] [--prova]');
    process.exit(2);
  }
  const max = valor(args, '--max', 45);
  const min = valor(args, '--min', 10);

  const falhas = [], avisos = [], ok = [];

  if (!fs.existsSync(arquivo)) {
    console.error(`REPROVADO — arquivo não existe: ${arquivo}`);
    process.exit(1);
  }
  const tamanho = fs.statSync(arquivo).size;
  if (tamanho < 1024) falhas.push(`arquivo vazio ou truncado (${tamanho} bytes)`);
  else ok.push(`arquivo presente (${(tamanho / 1048576).toFixed(1)} MB)`);

  const info = ffprobe(arquivo);
  const video = (info.streams || []).find(s => s.codec_type === 'video');
  const audio = (info.streams || []).find(s => s.codec_type === 'audio');
  const duracao = parseFloat(info.format.duration);

  if (!video) falhas.push('sem faixa de vídeo');
  else if (video.width !== 1080 || video.height !== 1920)
    falhas.push(`dimensão ${video.width}×${video.height} — Reel exige 1080×1920`);
  else ok.push('dimensão 1080×1920');

  if (!audio) falhas.push('sem faixa de áudio — peça falada sem áudio é falha de montagem');
  else {
    ok.push('faixa de áudio presente');
    const dv = parseFloat(video && video.duration), da = parseFloat(audio.duration);
    if (dv && da && Math.abs(dv - da) > 0.35)
      falhas.push(`áudio (${da.toFixed(2)}s) e vídeo (${dv.toFixed(2)}s) com ${Math.abs(dv - da).toFixed(2)}s de diferença — fala fora de sincronia`);
    else if (dv && da) ok.push(`áudio e vídeo do mesmo tamanho (dif. ${Math.abs(dv - da).toFixed(2)}s)`);
  }

  if (duracao > max) falhas.push(`duração ${duracao.toFixed(1)}s passa do limite de ${max}s`);
  else if (duracao < min) falhas.push(`duração ${duracao.toFixed(1)}s abaixo do mínimo de ${min}s`);
  else ok.push(`duração ${duracao.toFixed(1)}s dentro de ${min}–${max}s`);

  const srt = arquivo.replace(/\.[^.]+$/, '.srt');
  if (!fs.existsSync(srt)) falhas.push(`SRT ausente: esperado em ${path.basename(srt)}`);
  else if (fs.statSync(srt).size < 20) falhas.push('SRT presente mas vazio');
  else ok.push('SRT presente');

  const raiz = raizPeca(arquivo);
  const planoArq = raiz ? path.join(raiz, 'registro', 'plano-cortes.json') : path.join(path.dirname(arquivo), 'plano-cortes.json');

  // O modelo era inferido só pela presença do plano, porque só havia dois. Desde 2026-09-19
  // existe a família `captação primeiro` (metodo/modelos-reel.md), cujos critérios são outros:
  // lá o corte cai na junta da frase e não há grade de batida, banco nem transição gráfica, de
  // modo que os limiares de `cenas-e-canto` (16 cortes/min, 5 transições, 8 clipes) reprovariam
  // uma peça correta. O plano agora declara a família, e quem a mede é
  // `producao/video/scripts/corte-real-verificar.js`. Aqui ficam só os critérios de arquivo.
  let familia = null;
  if (fs.existsSync(planoArq)) {
    try { familia = JSON.parse(fs.readFileSync(planoArq, 'utf8')).familia || null; } catch (e) { familia = null; }
  }
  // Desde 2026-09-29 vale o mesmo para `diagrama-minimo` (producao/diagrama-minimo/MODELO.md §10): rosto do
  // cliente com diagrama em traço fino sobre fundo liso, 3 a 5 cortes por peça, sem banco nem transição gráfica.
  // Medido no espécime (reel/README-gravacao-propria.md, passo 7): os limiares de `cenas-e-canto` reprovavam
  // um Reel correto em 4 critérios. Quem mede o modelo é `producao/diagrama-minimo/reel/verificar.js`.
  const FAMILIAS_PROPRIAS = {
    'captação primeiro': 'producao/video/scripts/corte-real-verificar.js',
    'diagrama-minimo': 'producao/diagrama-minimo/reel/verificar.js',
    // 2026-10-18: aula-desenhada (corte de aula + desenho à mão sincronizado); critérios AD01–AD15 no verificador do motor
    'aula-desenhada': 'producao/video/aula-desenhada/verificar.js',
    // 2026-10-19: documentario-emocional (rosto ou narração + recortes de cenas reais); DR1–DR12 e DV no verificador do motor
    'documentario-emocional': 'producao/video/documentario/verificar.js',
    // 2026-10-24: lutas (aula de arte marcial gravada pelo cliente; voz em blocos sobre planos em tela cheia); LT1–LT8
    'lutas': 'producao/video/lutas/verificar.js',
    // 2026-10-26: igreja (culto gravado pela igreja; voz em blocos, voz_sync, destaque, ilustração); IG1–IG10
    'igreja': 'producao/video/igreja/verificar.js',
    // 2026-10-29 (revisão B, Q5): formatos com motor e verificador próprios que caíam em `tela-e-rosto` por falta do plano
    'tela-dividida': 'producao/video/tela-dividida/verificar.js',
    'painel-rosto': 'producao/video/painel-rosto/verificar.js',
    // sem verificador de modelo ainda: aqui só os critérios de arquivo, com aviso de que o modelo não foi medido
    'animacao': null,
    'avatar-podcast': null,
  };
  // 2026-10-29 (revisão B, Q5): o modelo não é mais adivinhado. Sem plano-cortes.json, ou com plano sem "familia" e sem
  // "cortes", a peça é RECUSADA com "modelo não declarado" (antes caía em `tela-e-rosto`, modelo substituído, e reprovava
  // animação e avatar-podcast em 4 a 5 critérios que não se aplicam). `--modelo tela-e-rosto|cenas-e-canto` declara na mão.
  const MODELOS_PROPRIOS = ['cenas-e-canto', 'tela-e-rosto'];
  const declarado = args.includes('--modelo') ? args[args.indexOf('--modelo') + 1] : null;
  let planoLido = null;
  if (fs.existsSync(planoArq)) { try { planoLido = JSON.parse(fs.readFileSync(planoArq, 'utf8')); } catch (e) { planoLido = null; } }
  const modelo = declarado
    || (familia && (familia in FAMILIAS_PROPRIAS || MODELOS_PROPRIOS.includes(familia)) ? familia : null)
    || (planoLido && Array.isArray(planoLido.cortes) && !familia ? 'cenas-e-canto' : null);
  if (!modelo) {
    console.log(`RECUSADO ${path.basename(arquivo)}: modelo não declarado. ` +
      (familia ? `A família "${familia}" de ${path.relative(process.cwd(), planoArq)} não é conhecida aqui.` : `Falta ${path.relative(process.cwd(), planoArq)} com "familia".`) +
      ` Grave a família no registro da peça (famílias: ${[...Object.keys(FAMILIAS_PROPRIAS), ...MODELOS_PROPRIOS].join(', ')}) ou passe --modelo.`);
    process.exit(2);
  }
  if (declarado && !(declarado in FAMILIAS_PROPRIAS) && !MODELOS_PROPRIOS.includes(declarado)) {
    console.log(`RECUSADO: --modelo ${declarado} não existe (${[...Object.keys(FAMILIAS_PROPRIAS), ...MODELOS_PROPRIOS].join(', ')})`);
    process.exit(2);
  }
  ok.push(`modelo verificado: ${modelo}`);
  if (FAMILIAS_PROPRIAS[modelo]) {
    avisos.push(`família \`${modelo}\`: os critérios do modelo são medidos por ` +
      `${FAMILIAS_PROPRIAS[modelo]}, que precisa rodar também`);
  } else if (modelo in FAMILIAS_PROPRIAS) {
    avisos.push(`família \`${modelo}\`: ainda sem verificador de modelo; aqui só os critérios de arquivo (o modelo NÃO foi medido)`);
  }

  if (modelo === 'cenas-e-canto') {
    const plano = JSON.parse(fs.readFileSync(planoArq, 'utf8'));
    const tempos = [0, ...plano.cortes.map(c => c.t), duracao];
    const lacunas = tempos.slice(1).map((t, i) => t - tempos[i]);
    const maior = Math.max(...lacunas);
    const porMin = plano.cortes.length / (duracao / 60);

    if (porMin < 16) falhas.push(`${plano.cortes.length} cortes (${porMin.toFixed(0)}/min): o modelo exige ao menos 16 por minuto`);
    else ok.push(`${plano.cortes.length} cortes no plano (${porMin.toFixed(0)}/min)`);

    if (maior > 4.5) falhas.push(`${maior.toFixed(1)}s seguidos sem troca de cena (máx 4,5s)`);
    else ok.push(`maior intervalo sem troca: ${maior.toFixed(1)}s`);

    const nomes = new Set(plano.cortes.map(c => c.transicao));
    if (nomes.size < 5) falhas.push(`só ${nomes.size} tipos de transição no plano; o modelo pede variedade (mín 5)`);
    else ok.push(`${nomes.size} tipos de transição diferentes`);

    const clipes = new Set(plano.cortes.map(c => c.clip));
    if (clipes.size < 8) avisos.push(`só ${clipes.size} clipes de banco diferentes no vídeo; repetição pode ficar visível`);
    else ok.push(`${clipes.size} clipes de banco diferentes`);

    const vistos = cortesDetectados(arquivo).length;
    if (vistos < plano.cortes.length * 0.5)
      falhas.push(`detecção de cena viu ${vistos} trocas contra ${plano.cortes.length} do plano: o arquivo não tem o que o plano declara`);
    else ok.push(`checagem cruzada: detecção de cena viu ${vistos} de ${plano.cortes.length} trocas planejadas (as suaves passam abaixo do limiar)`);
    // ---- som (medido por código; "empolgante" continua sendo julgamento de ouvido) ----
    if (!plano.audio) {
      avisos.push('plano sem bloco de áudio: som não verificado');
    } else {
      const a = plano.audio;
      const naBatida = a.cortes ? a.cortes_na_batida / a.cortes : 0;
      if (naBatida < 0.8) falhas.push(`só ${(100 * naBatida).toFixed(0)}% dos cortes caem na batida (mín 80%): a troca de cena não bate com o som`);
      else ok.push(`${(100 * naBatida).toFixed(0)}% dos cortes caem na batida (${a.bpm} BPM)`);

      // Efeitos de transição desligados por decisão do cliente (2026-09-18). Só se exige quando ligados.
      if (a.efeitos_ativos === false) ok.push('efeitos nas transições desligados (decisão do cliente); só voz e música');
      else if (a.efeitos < a.cortes * 0.8) falhas.push(`${a.efeitos} efeitos sonoros para ${a.cortes} cortes: trocas sem som`);
      else ok.push(`${a.efeitos} efeitos sonoros para ${a.cortes} cortes`);

      if (a.margem_voz_musica_lu === null) avisos.push('margem entre voz e música não foi medida');
      else if (a.margem_voz_musica_lu < 8) falhas.push(`a música está só ${a.margem_voz_musica_lu} LU abaixo da voz (mín 8): a fala pode ficar encoberta`);
      else ok.push(`música ${a.margem_voz_musica_lu} LU abaixo da voz sob fala`);
    }
    const vol = loudness(arquivo);
    if (vol.I === null) avisos.push('não foi possível medir o volume final');
    else {
      if (vol.I < -16 || vol.I > -12) falhas.push(`volume final ${vol.I} LUFS fora de −16 a −12 (alvo −14, padrão de Reels)`);
      else ok.push(`volume final ${vol.I} LUFS`);
      if (vol.pico !== null && vol.pico > -1.0) falhas.push(`pico de ${vol.pico} dBFS passa de −1,0: risco de distorção`);
      else if (vol.pico !== null) ok.push(`pico ${vol.pico} dBFS, sem clipping`);
    }
  } else if (modelo in FAMILIAS_PROPRIAS) {
    // A alternância de `captação primeiro` é de papel (M/P, D/A, N/G), não de luminância: os dois
    // papéis vêm da mesma captação, no mesmo lugar e com a mesma luz. Medir claro contra
    // escuro aqui só produz um aviso que não quer dizer nada. Quem mede é o verificador
    // da família, sobre o plano de blocos. Em `diagrama-minimo`, a troca rosto ↔ tela de
    // diagrama cai na pausa da fala (R17/R18) e o tempo de rosto (R15/R16) é medido por pixel
    // pelo verificador do modelo; aqui fica só o que é de arquivo: volume e pico.
    const vol = loudness(arquivo);
    if (vol.I !== null) {
      if (vol.I < -16 || vol.I > -12) falhas.push(`volume final ${vol.I} LUFS fora de −16 a −12 (alvo −14, padrão de Reels)`);
      else ok.push(`volume final ${vol.I} LUFS`);
      if (vol.pico !== null && vol.pico > -1.0) falhas.push(`pico de ${vol.pico} dBFS passa de −1,0: risco de distorção`);
      else if (vol.pico !== null) ok.push(`pico ${vol.pico} dBFS, sem clipping`);
    }
  } else {
    const quadros = luminanciaPorQuadro(arquivo);
    if (quadros.length === 0) {
      avisos.push('não foi possível medir luminância — alternância não verificada');
    } else {
      const bs = blocos(quadros);
      const rec = bs.filter(b => b.k !== '?');
      const tempoT = rec.filter(b => b.k === 'T').reduce((s, b) => s + b.dur, 0);
      const tempoR = rec.filter(b => b.k === 'R').reduce((s, b) => s + b.dur, 0);
      const total = tempoT + tempoR;
      const trocas = Math.max(0, rec.length - 1);
      const indef = bs.filter(b => b.k === '?').reduce((s, b) => s + b.dur, 0);
      if (total < duracao * 0.6) {
        avisos.push(`só ${(100 * total / duracao).toFixed(0)}% do vídeo caiu numa das duas faixas de luminância — alternância não confiável`);
      } else {
        const propT = 100 * tempoT / total;
        if (trocas < 4) falhas.push(`só ${trocas} trocas de layout — o modelo tela-e-rosto exige alternância`);
        else ok.push(`${trocas} trocas de layout (${(trocas / (duracao / 60)).toFixed(0)}/min)`);
        if (propT < 50 || propT > 85) falhas.push(`proporção T ${propT.toFixed(0)}% fora da faixa 50–85% do modelo`);
        else ok.push(`proporção T/R ${propT.toFixed(0)}%/${(100 - propT).toFixed(0)}%`);
        const longos = rec.filter(b => b.dur > 10);
        if (longos.length) falhas.push(`bloco sem corte por ${longos[0].dur}s (máx 10s) em t=${longos[0].ini}s`);
        else ok.push('nenhum bloco passa de 10s sem troca');
        if (rec[0] && rec[0].k !== 'T') falhas.push('o Reel não abre em bloco T');
        else ok.push('abre em T');
        if (indef > duracao * 0.25) avisos.push(`${indef.toFixed(1)}s em luminância intermediária`);
      }
    }
  }

  if (args.includes('--prova')) {
    try { ok.push(`quadros de prova em ${path.relative(process.cwd(), extrairProva(arquivo))}`); }
    catch (e) { avisos.push(`falhou ao extrair quadros de prova: ${e.message.split('\n')[0]}`); }
  }

  console.log(`\nverificar-video — ${path.basename(arquivo)}\n`);
  for (const o of ok) console.log(`  ok      ${o}`);
  for (const a of avisos) console.log(`  aviso   ${a}`);
  for (const f of falhas) console.log(`  FALHA   ${f}`);

  if (falhas.length) {
    console.log(`\nREPROVADO — ${falhas.length} critério(s). A peça não avança para o portão.\n`);
    process.exit(1);
  }
  console.log(`\nOK — ${ok.length} critérios verificados por código.` +
    (avisos.length ? ` ${avisos.length} aviso(s) para o humano ler.` : '') + '\n');
  process.exit(0);
}

main();
