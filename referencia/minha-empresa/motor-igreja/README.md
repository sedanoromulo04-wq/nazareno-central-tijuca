# Motor `igreja` — Reels de culto gravado pela própria igreja

Estende `producao/video/lutas/compor.js` sem editá-lo. Especificação completa: `ESPEC.md`. Receitas de origem: `metodo/investigacoes/igreja-edicao/referencias/PADROES.md`.

## Uso — ordem fixa: analisar → compor → verificar

```
node producao/video/igreja/analisar.js clientes/igreja/material-recebido/culto-2026-10-25     # 1 vez por culto (~40 min p/ 37 takes; cache em cache/analise-*.json)
node producao/video/igreja/compor.js producao/reels/igreja/<peça>/montagem.json
node producao/video/igreja/verificar.js producao/reels/igreja/<peça>
node scripts/verificar-video.js producao/reels/igreja/<peça>/final/final.mp4 --max 90
```

`analisar.js` grava `<culto>/catalogo/tratamento.json` (perfil de imagem e áudio de cada take). **Sem esse arquivo o `compor.js` se recusa a rodar** e o `verificar.js` reprova no IG11. A especificação do tratamento está em `TRATAMENTO.md`; esta pasta tem `analisar.js/.py` (medição), `medidas.py` (régua única do analisar e do verificar), `antes-depois.js` + `folha.py` (prova), `modelos/` (YuNet + LICENCA.md) e `cache/` (fora do git: medidas cruas e `.trf` da estabilização).

**Plano por peça (sem código colado à mão)**: `producao/reels/igreja/<peça>/registro/plano-edicao.json` é a fonte; `python producao/video/igreja/cortar.py <peça>` grava `registro/corte.json` e a seção da fila (`--sem-fila` não toca no item) e `python producao/video/igreja/montar.py <peça>` grava o `montagem.json` (`--saida <arquivo>` grava noutro lugar). Sequência completa do bruto ao Reel: skill `.claude/skills/editar-reel-igreja/SKILL.md`.

Saída: `final/final.mp4` (1080x1920, 30 fps, H.264, AAC 48 kHz), `final/final.srt`, `registro/plano-cortes.json` (`"familia": "igreja"`, com o perfil de cada plano e bloco de voz), `registro/midia-usada.json`, `registro/antes-depois/` (`folha.jpg`, `voz-antes.wav`, `voz-depois.wav`, `medidas.json`: a prova que vai ao usuário junto da peça), `trabalho/*` (`video-limpo.mp4` = imagem tratada sem legenda, onde o verificador mede cor e exposição; `voz-bruta.wav` = referência do IG15).
Um render de 16 s leva alguns minutos (decodificação HEVC 1080p, estabilização em duas passadas, `nlmeans` nos planos de plateia escura, `afftdn`+`anlmdn` por bloco de voz).

## Tratamento (resumo; detalhe em `TRATAMENTO.md`)

- **Imagem, por plano** (antes do recorte/zoom): `vidstabdetect`/`vidstabtransform` (smoothing 15, `optzoom=1`) se o tremor medido no trecho passa de 0,7 px e o plano tem >= 1,5 s, **e só se o resultado melhora** (depois de renderizar, o compor mede o plano estabilizado contra o bruto no mesmo enquadramento; se não reduz >= 10 %, o plano é refeito sem estabilização e o registro guarda `estabilizacao_revertida`); `hqdn3d`/`nlmeans` conforme a força do perfil (denoise antes da curva, que levanta o escuro); ganhos de neutro (`colorchannelmixer`, 0,80–1,25); magenta só nos vermelhos/amarelos (`selectivecolor`) para trazer a pele ao eixo de 123°; curva de exposição (`curves`, pé em 0,055, gama 0,85–1,45 levando a luma 60 % do caminho até o alvo do culto, ombro de realces); depois do zoom, `cas=0.35`; `deband` antes do encode. **Ganhos, magenta, gama e realce são calibrados no próprio plano** (`analisar.py --plano`: 5 quadros no recorte/zoom dele, neutro estrito = só parede/teto); o `tratamento.json` guarda a decisão do take e por janela de 8 s como reserva. O look do cliente (`cor`) entra depois, igual em todos os planos (grão <= 2; `quente` é ignorado, o neutro tem que sair cinza) e uma compensação mede o que o `eq` do look faz num cinza (o `eq` com saturation < 1 deixa o cinza com tinta de R−G ≈ −2 e B−G ≈ −3) e a anula.
- **Voz, por bloco**: `highpass=80` → `afftdn` (piso do take) + `anlmdn` → **expansor de pausas (`agate`, limiar 7,5 dB abaixo da fala do take, só onde o SNR do take >= 15 dB)** → −3,5 a −4 dB em 300 Hz → +1,5 a +2,5 dB em 3,5 kHz → `deesser` → `acompressor` (limiar relativo à fala do take, ratio 2,5) → `alimiter` → `loudnorm` linear em dois passos sobre a voz inteira. O expansor não está na lista do TRATAMENTO.md: o `afftdn` quase não mexe no piso medido (p10 do RMS em 50 ms é reverberação e pausa, não ruído estacionário) e o compressor com limiar fixo de −24 dB sobre uma fala já quente (−11 dBFS) comprimia 9 dB e derrubava o SNR de 17 para 10 dB; com o expansor e o compressor relativo o SNR do teste foi de 17 para 33 dB. Sem ouvir: confira o trecho `voz-depois.wav` por corte de final de palavra.
- **Aproximações e divergências do TRATAMENTO.md (registradas)**: (1) rosto por YuNet (o OpenCV 5 do pip não traz os Haar); (2) `rnnoise` NÃO usado: nenhum repositório com licença declarada (ver `modelos/LICENCA.md`); (3) sem área neutra confiável, o "grayworld" é *não corrigir o neutro* (ganhos 1,0); (4) cor, exposição e ΔE são medidos em `trabalho/video-limpo.mp4` (imagem tratada com look, P&B e flashes, sem legenda: o branco do texto não é da imagem); (5) o ΔE do IG16 é ΔE76 entre as médias de Lab de um quadro de cada plano de câmera; (6) **tremor** = movimento global acima de ~4 Hz (janela de 7 quadros, mediana do fluxo óptico LK em 180x320, piso de medida ~0,25 px); em enquadramento fechado o assunto em movimento entra na medida, por isso o **IG14 passa se o residual é <= 1,0 px OU não é pior que o do bruto no mesmo enquadramento**; (7) neutro do IG12 e da calibração por plano usa máscara estrita (|max−min| < 16 % do max); o perfil por take usa 30 % (reserva); (8) a pele dos takes mora em 135–146° (pele morena sob luz amarela): o perfil mira 124° e o IG12 aceita 111–135°; (9) o `analisar.js` de 37 takes leva ~40 min (decodifica 40 min de HEVC 10 bits); depois disso, refazer só as decisões leva segundos (cache em `cache/`).

## Campos do `montagem.json`

Os de `lutas` (`chave, cliente, data, item, receitas, fontes, voz[], planos[], correcoes[], cor, legenda, textos, trilha`) valem como lá, com estas diferenças e acréscimos:

| Campo | O que faz |
| --- | --- |
| `voz[].words` | Whisper em **qualquer** dos dois formatos: `{segments:[{words:[{word,start,end}]}]}` (API) ou `{segmentos:[{palavras:[{p,ini,fim}]}]}` (local, `catalogo/transcricoes/`). |
| `planos[]` | Exatamente um entre `fonte` (b-roll: `in, dur, zoom, fx, fy, velocidade`), `voz_sync: true` ou `imagem`. Plano >= 0,4 s. |
| `planos[].voz_sync` | Imagem do mesmo take e do mesmo instante da voz que toca ali (boca sincronizada). Não atravessa fronteira de bloco de voz, não aceita `velocidade`. |
| `planos[].imagem` | PNG/JPG em `producao/reels/igreja/<peça>/ilustracoes/`. `caixa: true` = retângulo 960x768 (5:4), cantos de 48 px, centralizado em fundo preto; sem `caixa` = tela cheia com recorte central. `kenburns` (1 a 1,3) = zoom linear lento. |
| `palavras_chave` | Na legenda saem na cor de acento e 1,25x (comparação sem acento e sem caixa). |
| `destaques[]` | `{de, ate, texto, cor}`: palavra-síntese em caixa alta, Segoe UI Black, <= 940 px (uma linha a 170 px se couber, senão duas linhas e o corpo cai até 96 px; texto que não cabe é recusado), centro y = 860, entrada 1,15 -> 1 em 0,2 s, saída com fade de 0,15 s. A legenda some enquanto ele está na tela. `cor` em ASS (`&H00BBGGRR`). |
| `destaque_y`, `destaques[].y` | Centro vertical do destaque (padrão 860). Em corte de pregação com plano fechado (zoom 1,18–1,3) o 860 cai no queixo do pregador: usar 1040 (2026-10-27). O lote de 25/10 usa destaque branco (`cor: "&H00FFFFFF"`) e contorno 6 px; o vermelho de contorno grosso parecia modelo pronto. |
| `flashes[]` | Instantes (s) de clarão branco a 85 %, 2 quadros, entrada e saída secas. |
| `pb[]` | `{de, ate}`: preto e branco (`hue=s=0`) só no intervalo. |
| `final_preto` | Segundos de preto absoluto depois da voz (padrão 0,8). A trilha segue e faz fade-out nesse tempo; duração final = voz + `final_preto`. |
| `trilha.gerar` | `{estilo: "adoracao", bpm: 64–80, tom: "D", seed}`; também aceita `manifesto` e os estilos de `lutas/trilha.js`. `trilha.arquivo` usa WAV do cliente. `lu_abaixo_da_voz` padrão 12. |

`legenda`: `y` padrão 1180, `corpo` 88, `acento` `&H0000C8FF`. Legenda larga demais (> 960 px) é dividida em dois pedaços; palavra sozinha encolhe o corpo.

## Trilha `adoracao` (`trilha-adoracao.js`)

Sintetizada em código, sem amostra de terceiros (registrado no `plano-cortes.json`: `sintetizada: true`, `direitos_de_terceiros: nenhum`). Pad de ondas desafinadas com passa-baixa que respira, progressão I-V-vi-IV (um acorde a cada 2 compassos), piano nos tempos fortes (1 e 3), sub-grave na tônica, reverb tipo Freeverb; sem bateria. Saída WAV 48 kHz estéreo.

## Critérios IG (`verificar.js`)

IG11 tratamento aplicado (perfil por plano e bloco de voz) · IG12 neutro a ≤ 4 de cinza e pele em 123° ± 12° · IG13 luma média 70–150, estourado ≤ 2 %, esmagado ≤ 6 % · IG14 tremor residual (> ~4 Hz) dos planos estabilizados ≤ 1,0 px · IG15 voz com margem piso/fala ≥ 30 dB, 250–350 Hz não maior que o bruto, sem clipping · IG16 ΔE entre planos de câmera ≤ 8. Os IG1 a IG10:

IG1 duração 12–90 s · IG2 voz + final_preto = arquivo (± 0,15 s) e soma dos planos = voz · IG3 plano >= 0,4 s · IG4 vídeo só de `clientes/igreja/material-recebido/`, imagem só de `producao/reels/igreja/<peça>/ilustracoes/` · IG5 legenda e destaques com y entre 270 e 1250 · IG6 trilha 6 a 16 LU abaixo da voz · IG7 −14 ± 1,5 LUFS e pico real <= −1 dBTP · IG8 SRT com <= 3 palavras por pedaço · IG9 último 0,5 s com luma média < 20 · IG10 primeiro quadro 1080x1920 e fonte desrotacionada em pé.

## Diferenças em relação à especificação e armadilhas

- **Fonte**: Segoe UI Black (`seguibl.ttf`), a mais pesada instalada; a largura do destaque é calculada por tabela medida nessa fonte (sem renderizar).
- **Flash**: 2 quadros a 85 %, sem rampa (a "saída em 1 quadro" foi lida como corte seco).
- **`scripts/verificar-video.js` não conhece a família `igreja`**: sem a linha `'igreja': 'producao/video/igreja/verificar.js',` na tabela `FAMILIAS_PROPRIAS` (logo abaixo da de `lutas`, ~linha 200), ele cai no modelo `cenas-e-canto` e reprova por "só 1 tipo de transição". Também exige `--max 90` para peças acima de 45 s.
- **Tarja vermelha de 8 px na borda direita**: `lutas/compor.js` `filtroCor` põe `colorbalance` (saída RGB planar) antes de `noise`, e o ffmpeg 8.1 estraga os últimos 8 px de largura. O compositor `igreja` insere `format=yuv420p` antes do `noise`. Se `lutas` ainda usa a cadeia original, as peças dele têm a mesma tarja.
- Caminho com apóstrofo ("Sant'A"): `concat` e `subtitles` rodam dentro de `trabalho/` com nome relativo.
- Loudness: normalização em dois passos (linear, alvo −14 LUFS, TP −2) para dar folga ao AAC.
- **Ilustração**: o motor não gera arte. `_teste-motor/ilustracoes/01.png` é um placeholder sintético.

## Capa

`capa.js` (com o ajudante `capa-rostos.py`, YuNet) gera a capa 1080x1920 do Reel: um quadro real de `trabalho/video-limpo.mp4` (imagem já tratada, sem legenda) com o hook em Segoe UI Black, branco, uma palavra em âmbar (#FFC83D), posto abaixo ou acima da cabeça (a região livre maior, sempre dentro da zona segura x 90–990, y 480–1440); só escurece uma faixa suave atrás do texto, em passos, até o contraste medido passar de 4,8:1. Três modos, da raiz do projeto: `node producao/video/igreja/capa.js fundos <peça>` grava `capa/fundos.jpg` (12 quadros candidatos com o rosto marcado e o instante de cada um; "olhos abertos" é heurística, confira a olho; ~1 min); `... propostas <peça> --item fila/<item>.md --em <s>` grava uma prévia por linha `capa_hook` do `### Texto de tela` do item (`capa/propostas/opcao-N.png`, marcadas "PRÉVIA · não aprovada", e `grade.png`) mais `capa/hooks.json` com a régua de código de cada uma (a palavra de destaque da prévia é a primeira do hook que o item lista em `palavras_chave`); `... final <peça> --item fila/<item>.md --em <s> [--destaque <palavra>]` **recusa sem `capa_hook` e `capa_hook_aprovado_por` no frontmatter do item** (aprovação é humana, o gerador nunca escreve no item), recusa hook que não passa na régua, que não cabe em 3 linhas de ≥ 110 px ou que cobre o rosto, e grava `capa/capa.png`, `capa/grade.png` e `capa/registro.json`. Depois: `node scripts/verificar-capa.js producao/reels/igreja/<peça>/capa/capa.png --item fila/<item>.md`. Cuidados: escreva `capa_hook` no item sem aspas externas e registre `capa_destaque` (o verificador compara os dois com o registro; sem `capa_destaque` ele reprova com a mensagem "outro hook"); aspas do hook viram aspas duplas curvas só na imagem; a origem do fundo vai no registro como "captação própria do cliente (culto <data>)". Sem rosto detectado no quadro escolhido, o texto vai para o terço central.
