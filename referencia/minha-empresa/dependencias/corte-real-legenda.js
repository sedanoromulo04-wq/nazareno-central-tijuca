/**
 * corte-real-legenda.js — legenda dinâmica, sincronizada com a fala palavra a palavra.
 *
 * A legenda anterior desta esteira era um bloco de texto por cue de SRT: entrava inteira,
 * ficava parada alguns segundos e saía. Funciona, mas não acompanha a fala — e num Reel a
 * legenda parada é a diferença entre parecer vídeo editado e parecer vídeo legendado.
 *
 * Aqui a unidade é a **palavra**, com o tempo que o Whisper mede para cada uma
 * (`--word_timestamps`). As palavras são agrupadas em pedaços curtos, de duas ou três, e o
 * pedaço troca quando a fala troca. Dentro do pedaço, a palavra que está sendo dita naquele
 * instante fica no acento do cliente. É o que dá o efeito de a legenda "andar" com a voz.
 *
 * Por que pedaço curto e não a frase inteira: a frase inteira obriga o olho a varrer texto
 * que ainda não foi dito, e o que já foi dito continua ocupando a tela. Duas ou três palavras
 * cabem numa fixação do olho, então a leitura acompanha a fala em vez de competir com ela.
 *
 * Uso: node corte-real-legenda.js <arquivo.json do whisper> [--in S] [--out S]
 */

const fs = require('fs');

const W = 1080, H = 1920;

/**
 * Palavras com tempo, a partir do JSON do Whisper.
 *
 * O Whisper devolve `segments[].words[]` com `start`, `end` e `word` (com o espaço à
 * esquerda colado). Pontuação vem grudada na palavra, que é o que queremos: a legenda
 * mostra "energia," e não "energia" seguido de uma vírgula órfã.
 */
function lerWords(arquivo) {
  const d = JSON.parse(fs.readFileSync(arquivo, 'utf8'));
  const fora = [];
  for (const seg of d.segments || []) {
    for (const w of seg.words || []) {
      const txt = String(w.word || '').trim();
      if (!txt) continue;
      fora.push({ ini: Number(w.start), fim: Number(w.end), txt });
    }
  }
  return fora.sort((a, b) => a.ini - b.ini);
}

/**
 * Recorta as palavras de cada bloco e as desloca para a linha do tempo do Reel.
 *
 * Mesma lógica do recorte de cues, com uma diferença que importa: palavra cortada ao meio
 * pelo corte do bloco é **descartada**, não aparada. Meia palavra na tela é pior do que
 * palavra nenhuma, e o corte foi escolhido para cair na junta da frase de qualquer modo.
 */
function wordsDoReel(blocos, wordsPorFonte) {
  const fora = [];
  for (const [i, b] of blocos.entries()) {
    const words = wordsPorFonte[b.fonte];
    if (!words) continue;
    // Fronteira contígua (o bloco seguinte começa onde este termina, na mesma fonte) é só
    // reenquadramento: a fala segue, e a palavra que atravessa a fronteira pertence ao bloco
    // onde está o ponto médio dela. Descartá-la, como se descarta a de um corte de verdade,
    // fazia sumir da legenda "mágica" em o-inversor-decide, com a voz dizendo a palavra.
    const contiguo = (x, y) => x && y && x.fonte === y.fonte && Math.abs(x.out - y.in) < 0.05;
    const antContig = contiguo(blocos[i - 1], b), proxContig = contiguo(b, blocos[i + 1]);
    for (const w of words) {
      const mid = (w.ini + w.fim) / 2;
      const cruzaIni = w.ini < b.in - 0.02, cruzaFim = w.fim > b.out + 0.02;
      // O timestamp do Whisper erra até ~100 ms. Como o portão de corte já garante que a
      // fronteira cai numa pausa (corte-real-fala.js), palavra cujo ponto médio está dentro do
      // bloco e que passa da fronteira por menos de 0,12 s foi dita inteira: fica na legenda.
      // Sem isso, "isso," sumia da legenda de expansao-carro-eletrico com a voz dizendo.
      const dentroTol = mid >= b.in && mid <= b.out && w.ini >= b.in - 0.12 && w.fim <= b.out + 0.12;
      // `>` estrito: com o ponto médio exatamente na fronteira, `>=` aqui e `<=` abaixo punham a
      // mesma palavra nos dois blocos, e a legenda dizia "eu eu" (eike-fui-o-primeiro, 2026-09-29)
      if (cruzaIni && !(antContig && mid > b.in) && !dentroTol) continue;
      if (cruzaFim && !(proxContig && mid <= b.out) && !dentroTol) continue;
      if (w.fim < b.in - 0.02 || w.ini > b.out + 0.02) continue;
      fora.push({
        ini: Number((w.ini - b.in + b.tIni).toFixed(3)),
        fim: Number((w.fim - b.in + b.tIni).toFixed(3)),
        txt: w.txt,
        // de que bloco a palavra veio: o agrupamento nunca junta palavras de blocos
        // diferentes, porque entre eles pode haver um salto no tempo da fonte. Sem isso,
        // a última palavra de um bloco entra no mesmo pedaço da primeira do seguinte e a
        // legenda inventa uma frase que ninguém disse.
        bloco: i
      });
    }
  }
  return fora.sort((a, b) => a.ini - b.ini);
}

/**
 * Agrupa palavras em pedaços curtos.
 *
 * Quebra quando o pedaço atinge o limite de palavras ou de caracteres, quando a palavra
 * anterior termina em pontuação forte (a frase fechou) ou quando há uma pausa de fala maior
 * que `pausa` (o silêncio é fronteira natural, e emendar por cima dele faz a legenda
 * atrasar em relação à voz).
 */
function agrupar(words, { maxPalavras = 3, maxChars = 22, pausa = 0.45 } = {}) {
  const grupos = [];
  let atual = [];
  const fechar = () => { if (atual.length) { grupos.push(atual); atual = []; } };

  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const anterior = atual[atual.length - 1];
    if (anterior) {
      const chars = atual.reduce((n, x) => n + x.txt.length + 1, 0) + w.txt.length;
      const pontuou = /[.,!?;:]$/.test(anterior.txt);
      const silencio = w.ini - anterior.fim > pausa;
      const trocouBloco = anterior.bloco !== undefined && w.bloco !== undefined && w.bloco !== anterior.bloco;
      if (atual.length >= maxPalavras || chars > maxChars || pontuou || silencio || trocouBloco) fechar();
    }
    atual.push(w);
  }
  fechar();

  const saida = grupos.map(palavras => ({
    ini: palavras[0].ini,
    fim: palavras[palavras.length - 1].fim,
    palavras
  }));
  // O Whisper às vezes devolve palavra com início igual ao fim. Pedaço de duração zero o ASS
  // pula, mas o SRT guardava, e o R2 era medido num cue que ninguém lê: em eike-daqui-a-20-anos
  // o "né?" final tinha 0 s, e a última legenda visível terminava em vírgula (2026-09-29).
  // Piso de 0,3 s, sem invadir o pedaço seguinte.
  saida.forEach((g, i) => {
    const teto = saida[i + 1] ? saida[i + 1].ini : Infinity;
    if (g.fim < g.ini + PISO_PEDACO) g.fim = Number(Math.min(g.ini + PISO_PEDACO, teto).toFixed(3));
  });
  return saida;
}

const PISO_PEDACO = 0.3;

/**
 * Corrige o texto de palavras soltas antes de virar legenda.
 *
 * A legenda dinâmica vem da transcrição automática, e a transcrição erra: neste material
 * aparecem "aquela valor" por "aquele valor" e "concessionares" por "concessionária". O
 * tempo medido continua certo — o que está errado é só a grafia —, então a correção troca
 * o texto e não toca no relógio.
 *
 * `de` casa a palavra sem acento e sem pontuação. Com `t`, a troca vale só para a palavra
 * que começa a até 1,2 s dali, que é como corrigir uma ocorrência sem mexer nas outras.
 * Sem `t`, vale para todas.
 *
 * Isto corrige transcrição. Não serve para mudar o que a pessoa disse: o áudio continua
 * sendo o que é, e legenda que discorda da fala é pior do que legenda com erro.
 */
function corrigir(words, correcoes = []) {
  if (!correcoes.length) return words;
  const norm = (s) => String(s).toLowerCase().normalize('NFD')
    .replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');
  // `para` vazio remove a palavra: é o que resolve o caso em que a transcrição parte uma
  // palavra em duas ("elétrons domésticos" por "eletrodomésticos"). A primeira recebe a
  // grafia certa e a segunda sai, sem mexer no relógio das vizinhas.
  return words.map(w => {
    for (const c of correcoes) {
      if (norm(w.txt) !== norm(c.de)) continue;
      // janela estreita: 1,2 s pegava a palavra vizinha. Numa fala corrida cabem três
      // palavras nesse intervalo, e corrigir "a" para "as" acertava também o "a" anterior.
      if (c.t !== undefined && Math.abs(w.ini - c.t) > 0.3) continue;
      if (c.para === '') return null;
      // preserva a pontuação que estava colada na palavra original
      const pont = (w.txt.match(/[.,!?;:]+$/) || [''])[0];
      return { ...w, txt: c.para + (c.para.match(/[.,!?;:]$/) ? '' : pont) };
    }
    return w;
  }).filter(Boolean);
}

const hms = (t) => {
  const s = Math.max(0, t);
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
  return `${h}:${String(m).padStart(2, '0')}:${x.toFixed(2).padStart(5, '0')}`;
};

const esc = (s) => String(s).replace(/[{}\\]/g, '').replace(/\n/g, ' ');

/**
 * Escreve o ASS da legenda dinâmica.
 *
 * Um evento por palavra: o pedaço inteiro fica na tela e a palavra corrente recebe o acento.
 * Assim o espectador lê o pedaço de uma vez e ainda vê a fala avançar dentro dele.
 *
 * O pedaço nasce com um pulo de escala de 110 ms — curto de propósito. Animação longa em
 * legenda de Reel chama atenção para si e atrasa a leitura.
 */
function fazerAssDinamica(grupos, destino, {
  y = 1160, corpo = 104, acento = '&H003C6BFF', claro = '&H00FFFFFF', fonte = 'Segoe UI Black'
} = {}) {
  const estilo = `Style: D,${fonte},${corpo},${claro},&H000000FF,&H00000000,&HB4000000,` +
    `-1,0,0,0,100,100,0,0,1,9,4,2,0,0,0,1`;

  const linhas = [];
  for (const g of grupos) {
    for (let i = 0; i < g.palavras.length; i++) {
      const p = g.palavras[i];
      // a última palavra do pedaço segura até o fim do pedaço, para não piscar antes da troca
      const fim = i === g.palavras.length - 1 ? g.fim : g.palavras[i + 1].ini;
      if (fim <= p.ini + 0.01) continue;
      const texto = g.palavras.map((q, j) =>
        j === i ? `{\\c${acento}}${esc(q.txt)}{\\c${claro}}` : esc(q.txt)).join(' ');
      // só o primeiro evento do pedaço anima: os seguintes são a mesma caixa, com outra palavra acesa
      const entrada = i === 0 ? `\\fscx88\\fscy88\\t(0,110,\\fscx100\\fscy100)` : '';
      linhas.push(`Dialogue: 0,${hms(p.ini)},${hms(fim)},D,,0,0,0,,{\\pos(${W / 2},${y})${entrada}}${texto}`);
    }
  }

  fs.writeFileSync(destino,
    `[Script Info]\nScriptType: v4.00+\nPlayResX: ${W}\nPlayResY: ${H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n` +
    `[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n${estilo}\n\n` +
    `[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n${linhas.join('\n')}\n`,
    'utf8');
  return linhas.length;
}

/** SRT de entrega, a partir dos mesmos grupos: uma linha por pedaço, sem marcação de estilo. */
function escreverSrt(grupos, destino) {
  const hmsSrt = (t) => {
    const s = Math.max(0, t);
    const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
    const x = s % 60, ms = Math.round((x % 1) * 1000);
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(Math.floor(x)).padStart(2, '0')},${String(ms).padStart(3, '0')}`;
  };
  fs.writeFileSync(destino, grupos.map((g, i) =>
    `${i + 1}\n${hmsSrt(g.ini)} --> ${hmsSrt(g.fim)}\n${g.palavras.map(p => p.txt).join(' ')}\n`
  ).join('\n'), 'utf8');
}

/** Texto corrido do que é falado, para conferir contra o roteiro sem abrir o vídeo. */
const textoCorrido = (grupos) => grupos.map(g => g.palavras.map(p => p.txt).join(' ')).join(' ');

module.exports = { lerWords, wordsDoReel, agrupar, corrigir, fazerAssDinamica, escreverSrt, textoCorrido };

if (require.main === module) {
  const arq = process.argv[2];
  if (!arq) { console.error('uso: corte-real-legenda.js <arquivo.json do whisper> [--in S] [--out S]'); process.exit(2); }
  const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? Number(process.argv[i + 1]) : d; };
  const ini = arg('in', 0), fim = arg('out', Infinity);
  const words = lerWords(arq).filter(w => w.ini >= ini && w.fim <= fim);
  const grupos = agrupar(words);
  console.log(`${words.length} palavras, ${grupos.length} pedaços\n`);
  for (const g of grupos.slice(0, 30)) {
    console.log(`  ${g.ini.toFixed(2).padStart(6)} → ${g.fim.toFixed(2).padStart(6)}  ${g.palavras.map(p => p.txt).join(' ')}`);
  }
  if (grupos.length > 30) console.log(`  ... e mais ${grupos.length - 30}`);
}
