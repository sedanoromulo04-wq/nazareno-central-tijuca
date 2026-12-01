# Tratamento de imagem e áudio — etapa obrigatória do motor `igreja`

Regra do usuário (2026-10-26): "o tratamento da qualidade visual e áudio tem que ser profissional e precisa entrar no processo". Por isso o tratamento não é ajuste opcional da montagem: é uma **etapa fixa entre o bruto e a composição**, com perfil medido por take, e o verificador reprova peça sem tratamento ou com medida fora da faixa.

Problemas medidos no bruto de 25/10 (catálogo visual, `clientes/igreja/material-recebido/culto-2026-10-25/catalogo/fichas/_LOTE1.md` e `_LOTE2.md`): luz de palco amarelo-esverdeada (pele amarelada), plateia escura com ruído, câmera na mão com varridas e tremor, parede branca estourando atrás do pregador, áudio de celular a vários metros (sala, reverberação, ruído de ventilação, plateia).

## Ordem do processo

```
bruto → analisar.js (perfil por take) → [revisão do perfil] → compor.js (aplica o perfil em cada plano e na voz) → verificar.js (IG1–IG16) → portão
```

### 1. `producao/video/igreja/analisar.js <pasta do culto>` → `<pasta do culto>/catalogo/tratamento.json`

Por take (todo `.MOV` do culto), medido por código, com amostragem de quadros (1 a cada 2 s):
- **Cor:** média de R, G, B nas áreas neutras (pixels de baixa saturação e luma média) → ganho de balanço de branco para levar o neutro a cinza; **pele**: se houver rosto detectado (OpenCV Haar/YuNet já disponível via cv2), o matiz médio da pele e o desvio do eixo de tom de pele (vectorscope ~123°) → correção limitada para não deixar a pele verde nem magenta.
- **Exposição:** luma média, percentis 1 e 99, % de pixels estourados (>250) e esmagados (<6).
- **Ruído de imagem:** desvio-padrão do resíduo em área plana escura → força do denoise (0 = nada, 1 = leve hqdn3d, 2 = nlmeans).
- **Tremor:** movimento global por fluxo óptico (cv2) → precisa estabilizar? (sim se a energia de alta frequência passar do limiar).
- **Áudio:** piso de ruído (percentil 10 do RMS em janelas de 50 ms), RMS de fala, SNR estimada, centróide espectral, energia em 200–400 Hz (embolado de sala), presença de sibilância.
- Grava também o **alvo do look** do culto (média dos takes bons) para casar os takes entre si (shot matching).

### 2. Aplicação em `compor.js`

**Imagem, por plano (antes de recorte/zoom):**
1. Estabilização em duas passadas (`vidstabdetect` → `vidstabtransform`, `smoothing` ~15, `zoom` automático mínimo para esconder borda) quando o perfil pede; cache por (take, in, dur) em `producao/video/igreja/cache/` (fora do git).
2. Balanço de branco e casamento com o alvo do culto (`colorbalance`/`colorchannelmixer` com os ganhos do perfil, ou `grayworld` quando a cena não tem neutro confiável), com proteção de pele.
3. Exposição: curva leve (`curves`/`eq`) levando a luma média à faixa do alvo e recuperando realce estourado da parede (compressão de realces).
4. Denoise conforme a força do perfil (`hqdn3d=2:1.5:3:3` leve; `nlmeans=s=2.5` só em plateia escura).
5. Look do cliente (`producao-video.md`): saturação contida, contraste leve, aquecimento leve; mesmo look em todos os takes.
6. Nitidez adaptativa (`cas=0.35`) **depois** do recorte/zoom e do scale, e `deband` antes do encode; grão fino opcional.

**Voz (cadeia de fala de púlpito, nesta ordem):** `highpass=80` → redução de ruído (`arnndn` com modelo rnnoise de voz se o arquivo do modelo estiver disponível em `producao/video/igreja/modelos/`, licença conferida; senão `afftdn` com `nf` do piso medido no perfil + `anlmdn` leve) → corte de embolado de sala (`equalizer` −3 a −4 dB em 250–350 Hz, Q ~1) → presença (`equalizer` +2,5 dB em 3–4 kHz) → `deesser` → compressor de fala (`acompressor` ratio 3, attack 5 ms) → `alimiter` −1,5 dBTP → `loudnorm` integrado. Os parâmetros variam por take pelo perfil; nenhum valor fixo para todos.

**Bloco de voz suave (2026-10-27).** O gate e o NR do perfil são calibrados na fala normal do take. Se a fala de um bloco (percentil 90 do RMS em janelas de 100 ms, no bruto) fica **4 dB ou mais abaixo** da `fala_db` do take, o bloco é marcado `suave` no registro e passa por uma cadeia própria: NR no máximo 8 dB, **nivelamento** (`dynaudnorm f=200 g=5 p=0.9 m=10 s=4`) **antes** do gate, e um gate só de pausas (limiar 0,03, 17 dB abaixo do gate do perfil). Caso de origem: "Jesus vira pra mim, pra você, e te fala assim: ainda tem lugar" (ainda-tem-lugar, bloco 6, 6,7 dB abaixo): "vira" caiu 17 dB, "te" 26 dB e "assim" 24 dB no tratamento antigo, e o usuário não conseguiu ouvir. Com a cadeia nova a pior palavra do bloco fica 5 dB abaixo da mediana, melhor que no bruto (6 dB). Fala baixa de propósito (citação, oração, tom de voz de personagem) é conteúdo; não é ruído.

**Gate por bloco e nivelamento por palavra (2026-10-27).** Além do bloco inteiro baixo, o `compor.js` mede o que o gate faz com cada palavra (tempos de `palavrasDaPeca`) e escolhe, por bloco, o limiar do gate: tenta 0, −3, −6 e −9 dB em relação ao do perfil e fica com o primeiro em que nenhuma palavra de fala perde mais de 6 dB além da perda típica do bloco (registro: `gate_desloc_db`, `dano_max_gate_db`). Baixar o limiar em todos os blocos foi testado e descartado: o piso de ruído das pausas sobe e o IG15 reprova (hoje-nao-da, bloco 1: margem de 30 para 24 dB). Se, mesmo com o melhor gate, alguma palavra de fala fica mais de 12 dB (limite do IG18) abaixo da mediana das palavras do bloco, o bloco passa à cadeia suave (`motivo_suave`: "palavras baixas dentro do bloco"). Palavra que já vem 20 dB abaixo da fala do bloco no bruto (silêncio, palavra fantasma da transcrição) não conta como fala para proteger. Modo `compor.js <montagem> --so-voz` refaz voz, mixagem e final sobre o `video-limpo.mp4` existente, sem re-tratar a imagem.

**O que o IG18 também denuncia (defeito de corte, não de tratamento):** palavra marcada num trecho em que o bruto está em silêncio. Casos de 2026-10-27: "Foi" em ainda-tem-lugar (0,65 s de ar morto, corrigido), "Agora não." no começo do bloco 3 de agora-nao (1,7 s de silêncio) e "gente." em casa-vazia. A causa é o Whisper pôr o início da palavra cedo demais depois de uma pausa; a saída é aparar a entrada do bloco no início real da fala e acertar plano, flash e P&B.

### 3. Critérios novos no verificador (somam aos IG1–IG10)

- **IG11 tratamento aplicado:** `plano-cortes.json` registra, para cada plano e bloco de voz, o perfil usado (id do take em `tratamento.json`); sem perfil, reprova.
- **IG12 cor neutra:** em quadros de prova do final, o neutro medido fica a ≤ 4 unidades (escala 0–255) de cinza em R−G e B−G; pele, quando detectada, dentro de ±12° do eixo de tom de pele.
- **IG13 exposição:** luma média do vídeo entre 70 e 150; estourado (>250) ≤ 2 % e esmagado (<6) ≤ 6 % por quadro de prova (preto final e cartelas excluídos).
- **IG14 estabilidade:** movimento residual de alta frequência nos planos estabilizados ≤ limiar (medido como no analisar.js).
- **IG15 voz limpa:** na voz tratada, piso de ruído ≥ 30 dB abaixo do RMS de fala; energia relativa em 250–350 Hz não maior que a do bruto; sem clipping.
- **IG16 consistência entre takes:** diferença de cor média entre planos consecutivos (fora de P&B e ilustração) ≤ limiar (ΔE simples em Lab ≤ 8).
- **IG17 vermelho acima da cabeça:** palavra vermelha sobre câmera nunca atravessa o pregador; base do bloco acima do topo da pessoa medido na máscara (plano fechado: altura mínima encostada no alto).
- **IG18 inteligibilidade:** nenhuma palavra falada (≥ 120 ms) mais de 12 dB abaixo da mediana das palavras da peça, medido na voz tratada (`trabalho/voz.wav`) com os tempos de `voz_palavras` do registro. Os 12 dB vêm do pior caso do bruto nas 5 peças do lote 1 (6 dB abaixo da mediana): é limite de agência, a confirmar no ouvido do usuário.

## O que continua humano

Ouvido e olho final. O verificador garante faixa medida; a decisão "está profissional" é conferida na prova (folha de contato antes/depois e trecho de voz antes/depois em `registro/antes-depois/`), que vai ao usuário junto da peça.
