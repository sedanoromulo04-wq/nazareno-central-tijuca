# Produção de vídeo — igreja

Config de mídia deste cliente. Nada aqui atravessa para outro cliente.

## Motor

`producao/video/igreja/` (família `igreja`, especificação em `producao/video/igreja/ESPEC.md`): voz em blocos cortados da fala do culto, planos do próprio bruto (com boca sincronizada no pregador), legenda palavra a palavra com palavra-chave em destaque, palavra-síntese gigante, flash de virada, preto final, trilha sintetizada. Verificador: `producao/video/igreja/verificar.js` (IG1 a IG10) + `scripts/verificar-video.js`.

## Mídia

- Bruto: celular vertical (1080x1920 por rotação -90 nos metadados), HEVC 30 fps, áudio do microfone do celular (sala). Sem áudio de mesa por enquanto.
- Sem geração paga (HeyGen, Higgsfield, vídeo por IA) sem aprovação humana por peça.
- Trilha: sintetizada em código (sem direito de terceiros) até a igreja ter música própria licenciada.

## Identidade visual (HIPÓTESE da agência, a confirmar)

- Cor natural com leve aquecimento; P&B só em trecho curto de oração/silêncio, e só sem pessoa identificável em close sem autorização.
- Legenda **branca e vermelha, bem grande**, como na referência Dd_9u (decisão do usuário, 2026-10-27: "a legenda ficou muito simples"). O padrão do motor é o estilo `vermelho-gigante`:
  - **Branco:** Archivo Black, 112 px, palavra a palavra.
  - **Vermelho gigante:** palavra-chave em Anton, a maior que cabe em 1000 px, só no instante em que é dita, **acima da cabeça do pregador**. Nunca atravessa o corpo nem fica na frente (decisão do usuário, 2026-10-27: "a palavra BANQUETE parece que está atravessando o pastor. Não quero essa impressão…. Quero que esteja acima da sua cabeça"). O topo da cabeça é medido na máscara e conferido pelo IG17.
  - Nada de âmbar e nada de destaque separado da fala.
- Corte com ilustração: a cena **anima**, e a passagem do pregador para o desenho é uma **transição animada** (decisão do usuário, 2026-10-27: "eu quero transições para ANIMAÇÕES usando o repositório que você clonou"). A ilustração parada com zoom não serve mais. Na montagem, usar os planos `animacao` e `transicoes`.
- Final em preto, sem CTA na tela; o pedido vai na legenda do post.

## Tratamento profissional de imagem e áudio (obrigatório, 2026-10-26)

Regra do usuário: "o tratamento da qualidade visual e áudio tem que ser profissional e precisa entrar no processo". Toda peça passa por `producao/video/igreja/analisar.js` (perfil medido por take: cor, pele, exposição, ruído, tremor, piso de ruído e embolado da voz) antes de `compor.js`, que aplica estabilização, balanço de branco com casamento entre takes, exposição, denoise, nitidez adaptativa e a cadeia de voz de púlpito. O verificador reprova sem tratamento ou fora da faixa (IG11–IG16). Detalhe em `producao/video/igreja/TRATAMENTO.md`. A prova antes/depois (`registro/antes-depois/`) vai ao usuário junto da peça.
