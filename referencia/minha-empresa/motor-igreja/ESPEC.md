# Motor `igreja` — especificação (2026-10-26)

Família de Reel para cultos gravados pela própria igreja (cliente `igreja`). Estende o compositor `producao/video/lutas/compor.js` **sem editá-lo** (aquela pasta é de outra frente): `producao/video/igreja/compor.js` importa o que ele exporta (`validar`, `palavrasDaPeca`, `filtroPlano`, `filtroCor`) e as funções de `producao/video/scripts/corte-real-legenda.js`, e copia o que precisar mudar.

Base de decisão: `metodo/investigacoes/igreja-edicao/referencias/PADROES.md` (receitas R-A a R-D, medidas nas 11 referências).

## Entrada: `montagem.json` (superset do de `lutas`)

```jsonc
{
  "chave": "...", "cliente": "igreja", "data": "2026-10-25", "item": "fila/....md",
  "receitas": ["R-A"],                       // R-A tipográfico, R-B ilustração, R-C recap, R-D manifesto
  "fontes": { "apelido": { "arquivo": "clientes/igreja/material-recebido/culto-2026-10-25/media/IMG_5730.MOV" } },
  "voz": [ { "fonte": "...", "in": 12.3, "out": 20.1, "words": "...json do Whisper", "words_offset": 0 } ],
  "planos": [
    { "fonte": "...", "in": 3.0, "dur": 1.2, "zoom": 1.1, "fx": 0.5, "fy": 0.3, "velocidade": 1.0 },   // como lutas
    { "voz_sync": true, "dur": 4.0, "zoom": 1.15, "fy": 0.25 },   // NOVO: imagem do MESMO take e MESMO instante da voz (boca sincronizada)
    { "imagem": "producao/reels/igreja/<peça>/ilustracoes/03.png", "dur": 1.5, "caixa": true, "kenburns": 1.06 } // NOVO: ilustração
  ],
  "palavras_chave": ["lugar", "banquete"],    // NOVO: na legenda, essas palavras saem na cor de acento e 1,25x maiores
  "destaques": [ { "de": 31.2, "ate": 33.0, "texto": "AINDA TEM LUGAR", "cor": "&H002B2BE6" } ], // NOVO: palavra-síntese gigante
  "flashes": [ 8.4, 22.0 ],                   // NOVO: clarão branco de 2 quadros nesses instantes
  "pb": [ { "de": 40.0, "ate": 46.0 } ],      // NOVO: trecho em preto e branco
  "final_preto": 0.8,                         // NOVO: segundos de preto no fim (a trilha segue e some); padrão 0.8
  "cor": { ... }, "legenda": { "y": 1180, "corpo": 88, "acento": "&H0000C8FF" },
  "textos": [ ... ],                          // como lutas (gancho/tarja), opcional
  "trilha": { "gerar": { "estilo": "adoracao", "bpm": 72, "tom": "D", "seed": 3 } | { "arquivo": "x.wav" }, "lu_abaixo_da_voz": 12 }
}
```

### Regras de cada campo novo

1. **`voz_sync`**: o plano pega a imagem do take do bloco de voz que está tocando naquele ponto da linha do tempo, no instante exato (`in` do bloco + deslocamento dentro do bloco). Um plano `voz_sync` não pode atravessar fronteira de bloco de voz (validar e recusar). É o que permite corte de pregação com boca sincronizada sem o autor calcular tempo à mão.
2. **`imagem`**: PNG/JPG; `caixa: true` = imagem dentro de um retângulo 5:4 de cantos arredondados (raio 48 px, largura 960 px) centralizado em fundo preto (o padrão da referência DQc); sem `caixa` = tela cheia com recorte central. `kenburns` = zoom lento linear de 1 até o valor ao longo do plano.
3. **`palavras_chave`**: comparar sem acento e sem caixa; as demais palavras seguem o estilo da legenda dinâmica de `lutas`.
4. **`destaques`**: texto em caixa alta, fonte pesada (a mais pesada instalada: Segoe UI Black, Impact ou Bahnschrift Bold — conferir em `C:\Windows\Fonts`), largura ≤ 940 px (quebrar em 2 linhas se precisar), centro do quadro (y ≈ 860), entrada com escala 1,15→1 em 0,2 s e saída com fade de 0,15 s. Enquanto um destaque está na tela, a legenda dinâmica some (não disputa).
5. **`flashes`**: branco a 85 % de opacidade, 2 quadros (66 ms), entrada seca e saída em 1 quadro.
6. **`pb`**: `hue=s=0` só no intervalo (filtro com `enable='between(t,a,b)'`).
7. **`final_preto`**: depois do último bloco de voz, N segundos de preto absoluto; a trilha continua e faz fade-out nesse tempo. A duração final = voz + final_preto.
8. **Trilha `estilo: "adoracao"`**: escrever `producao/video/igreja/trilha-adoracao.js` (não alterar `lutas/trilha.js`). Sintetizada em código, sem amostra de terceiros: pad sustentado (ondas com detune leve, filtro passa-baixa, ataque lento 1,5 s), progressão I–V–vi–IV no tom pedido, um acorde a cada 2 compassos, piano simples (notas da tríade, envelope de piano) a cada tempo forte, sub-grave suave na tônica, reverb (eco múltiplo ou `aecho`) e sem bateria; `bpm` 64–80. Precisa soar como fundo de ministração, não como jogo de 8 bits. Saída WAV 48 kHz estéreo. Registrar no `plano-cortes.json` que é sintetizada (sem direito de terceiros).

## Saída

Igual a `lutas`: `<peça>/final/final.mp4` (1080x1920, 30 fps, H.264, AAC 48 kHz), `final/final.srt`, `registro/plano-cortes.json` com `"familia": "igreja"` e todos os campos novos registrados, `registro/midia-usada.json` (captação própria; ilustrações como `"tipo": "ilustração autoral"`).

## Verificador `producao/video/igreja/verificar.js` (critérios IG)

- IG1 duração entre 12 e 90 s
- IG2 voz + final_preto fecha com o arquivo (± 0,15 s); soma dos planos = duração da voz
- IG3 plano ≥ 0,4 s (R-C pode ter rajada até 0,4 s; abaixo disso só flash)
- IG4 todo plano de vídeo vem de `clientes/igreja/material-recebido/`; toda imagem vem de `producao/reels/igreja/<peça>/ilustracoes/`
- IG5 legenda e destaques na zona segura: y entre 270 e 1250
- IG6 trilha 6 a 16 LU abaixo da voz (corte de pregação pode ficar mais baixo que recap)
- IG7 final em −14 ± 1,5 LUFS e pico real ≤ −1 dBTP
- IG8 SRT existe e cada pedaço tem ≤ 3 palavras
- IG9 último 0,5 s do vídeo é preto (luma média < 20)
- IG10 rotação: primeiro quadro do final é 1080x1920 e não está deitado (largura < altura na fonte desrotacionada)

## Teste obrigatório antes de entregar o motor

Renderizar `producao/reels/igreja/_teste-motor/montagem.json` com 3 blocos de voz do take `IMG_5730.MOV` (escolher 3 trechos de 4 a 6 s com fala, pela transcrição `clientes/igreja/material-recebido/culto-2026-10-25/catalogo/transcricoes/IMG_5730.json`), um plano `voz_sync`, um plano de b-roll de `IMG_5712.MOV`, uma ilustração de teste (`caixa: true`), um destaque, um flash, um trecho `pb`, `final_preto` 0,8 e trilha `adoracao`. Rodar `node producao/video/igreja/verificar.js producao/reels/igreja/_teste-motor` e `node scripts/verificar-video.js producao/reels/igreja/_teste-motor/final/final.mp4`. Extrair 6 quadros de prova em `_teste-motor/prova/` (um em cada recurso novo) e olhar cada um.

## Tratamento de imagem e áudio (obrigatório)

Etapa fixa entre o bruto e a composição, com perfil medido por take e critérios IG11 a IG16 no verificador. Especificação: `TRATAMENTO.md`; uso: `README.md` (ordem analisar → compor → verificar).
