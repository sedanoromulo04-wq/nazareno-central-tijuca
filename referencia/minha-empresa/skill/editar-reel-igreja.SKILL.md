---
name: editar-reel-igreja
description: Edita Reels de um culto gravado pela própria igreja (cliente igreja), do bruto baixado do Drive ao Reel verificado - triagem, catálogo visual com risco de imagem, transcrição, tratamento de imagem e áudio, escolha dos trechos por receita R-A a R-D, corte da fala, copy de tela pelo voz, montagem, render, verificadores, prova antes/depois e capa. Adaptador de produzir-midia; roda por código com plano-edicao.json por peça, para a edição andar sem ninguém colar script.
---

# editar-reel-igreja

Adaptador de `produzir-midia` para o cliente `igreja`. Manual da ferramenta: `producao/video/igreja/README.md` (campos do `montagem.json`, tratamento, critérios IG1–IG16). Este arquivo diz **a sequência, quem decide o quê e o que muda a decisão de edição**. Ponto de entrada continua sendo `orquestrar`: esta skill não cria item de fila nem aprova nada.

## Quando usar

- Existe um culto (ou parte dele) gravado pela igreja, no Drive, e o pedido é transformar em Reels de descoberta/convite (receitas R-A a R-D de `metodo/investigacoes/igreja-edicao/referencias/PADROES.md`).
- Itens de `fila/` do cliente `igreja` já existem em `pauta`/`roteiro` com objetivo, `receita` e `chave`.

Não usar para o cliente trazer vídeo já editado, nem para peça de outro cliente (a família `igreja` tem direito, ética e tratamento próprios).

## Quem decide o quê

| Decisão | Quem | Onde fica |
| --- | --- | --- |
| Quais trechos do culto viram peça, receita (R-A a R-D), blocos e ordem | orquestrador em **Opus**, lendo fichas, janelas retranscritas e as restrições | `registro/plano-edicao.json` → `corte` |
| Planos (rosto, zoom, b-roll de louvor, ilustração), flashes, P&B, trilha, nível da trilha | orquestrador | `plano-edicao.json` → `visual` |
| Texto de tela (palavras-chave, destaques) e legenda do post | subagente `voz`, em cima da fala aprovada; nunca reescreve a fala | seção `### Texto de tela` do item e `registro/texto-de-tela.json` |
| Hook da capa | `voz` propõe, humano aprova (ou delega, registrado como delegação) | item de fila, frontmatter `capa_hook` |
| Aprovação da peça | portão `qualidade`, às cegas | item de fila |
| Publicar | humano (`preparar-publicacao`, `publicar-instagram`) | fora desta skill |

Tarefa mecânica (baixar, medir, transcrever, cortar, montar, renderizar, verificar) é código; o modelo só decide corte e montagem. Coleta e catálogo podem rodar em Sonnet; escolha dos trechos e plano de edição são do orquestrador em Opus.

## Regras de direito e ética que mudam a decisão de edição

Fonte: `clientes/igreja/restricoes.md` (derivada de `metodo/investigacoes/igreja-edicao/direitos-e-etica.md`; ainda não ratificada pela igreja). Valem na hora de escolher trecho e plano, não só no portão:

- **Louvor de terceiros fica mudo.** A voz da peça é sempre a do pregador; o louvor entra como imagem (plano `b` do `plano-edicao.json`, que o `montar.py` gera sem áudio), com a trilha sintetizada por baixo. Nunca usar o áudio de música de gravadora ou ministério conhecido (Lei 9.610 art. 29; Instagram silencia).
- **Fiel em destaque (close, rosto identificável, choro, oração, imposição de mãos) só com autorização escrita da pessoa**, depois de ela ver o corte. Sem ela, o plano não entra (ou o item fica com `autorizacao_imagem: pendente` e não publica). Plateia em plano geral é permitida com aviso de culto (pendente de confirmar). Takes de risco `alto` no catálogo não entram sem esse aval.
- **Menor de idade nunca em close nem identificável** sem termo do responsável; de costas, mão ou fundo pequeno pode. Peça com menor identificável não se impulsiona.
- **A fala do pregador é intocável: corta-se, não se reescreve.** A coluna `correcoes` do plano mexe só na grafia da legenda (o som não muda) e cada correção leva `por` (motivo e a leitura do segundo modelo). Brincadeira, citação de amigos pelo nome e fala lateral não entram.
- **Palavra incerta fica fora.** Se Whisper small e medium discordam numa palavra, ou a palavra final não tem tempo confiável, o trecho vai em `excluido` com o motivo; não se adivinha de ouvido. Conferir palavra de peso doutrinária (ex.: "terrível amor") duas vezes antes de manter.
- **Claim proibido** (cura, milagre, número sem fonte da igreja) não entra em texto de tela, hook nem legenda. Citação bíblica com livro, capítulo e versículo conferidos.
- **Sem trilha de tensão nem câmera lenta dramática sobre dor real de pessoa identificável.** Trilha só sintetizada (`trilha.gerar` com `estilo: "adoracao"`), nunca música de terceiros.
- **Sem imagem de IA de rosto, voz ou cena de culto "real"**; ilustração desenhada por código é permitida (receita R-B), na pasta `ilustracoes/` da peça.
- Direito de áudio no item: `direito_audio: voz do culto + trilha sintetizada`.

## Lições do portão (lote 1, 2026-10-27)

- **Abrir pela promessa, não pelo começo da história (R1).** A pregação conta em ordem ("Aniversário antigamente, gente...") e a tese vem no meio. O corte reordena: o bloco 1 é a frase que fecha uma pergunta ou uma tese em até ~3 s ("Eu quero te dizer que você pode ser escanteado por todos", "Que graça tem você cantar um parabéns sem ninguém?"); o contexto vem depois e o clímax fica no fim. Conferir no `corte.json` o texto dos 3 primeiros segundos antes de renderizar.
- **Sem palavra-síntese gigante por cima da legenda dinâmica (FC7, decisão do usuário).** `destaques[]` fica vazio até o usuário abrir exceção para a igreja (`metodo/decisoes.md`, 2026-10-27). A ênfase vai pelas `palavras_chave` em âmbar dentro da legenda. Se a exceção vier, o destaque entra **na palavra dita**, nunca antes nem depois, e `destaque_y` 1040 em plano fechado.
- **A primeira frase fecha até 3,0 s e já diz do que a peça trata.** `cortar.py` avisa ("AVISO R1") quando a primeira frase do bloco 1 termina depois de 3,0 s; o código mede só o tempo. O sentido é do orquestrador: "Você não nega que Deus existe" fecha em 2,5 s e mesmo assim reprovou, porque a virada ("agora não") só vem aos 7 s. Dividir um bloco na pausa natural (mesma tomada, som contínuo) e trocar vírgula por ponto é corte, não reescrita.
- **Hook de capa é aprovado pelo usuário, um por um (CP1).** Pedido genérico ("deixe tudo pronto") não aprova hook; registrar "delegação" no `capa_hook_aprovado_por` reprovou duas peças. O orquestrador gera as prévias (`capa.js propostas`) e para; `capa.js final` só depois da escolha dele.
- **Número dito pelo pregador vira número na tela.** Exagero de humor ("390 mil crianças") sem fonte fica fora do corte (U-2026-09-18-1).
- **Fundo musical ao vivo sob a fala** (teclado na ministração) não é ruído: o IG15 reprova e o redutor não resolve sem estragar a voz. Medir o tom do teclado nas pausas e gerar a trilha no mesmo tom (`trilha.gerar.tom`); a reprovação do IG15 vai para decisão humana, não para mais redução.

## Tempos medidos (para planejar a noite)

- `analisar.js` do culto inteiro: **~40 min** para 37 takes (decodifica ~40 min de HEVC 10 bits). Roda **uma vez por culto**; depois o cache em `producao/video/igreja/cache/` deixa refazer decisões em segundos.
- Render de uma peça de 15 a 50 s no `compor.js`: **15 a 40 min** (estabilização em duas passadas, `nlmeans`, filtros de voz por bloco). Rodar uma peça por vez e não editar o `montagem.json` enquanto o render lê.
- `cortar.py` e `montar.py`: segundos, sem Whisper e sem render.

## Procedimento

**Entrada**: pasta do Drive do culto, itens de fila do cliente `igreja` e `clientes/igreja/{restricoes,tom,idioleto,producao-video}.md`. Sem item de fila, parar e devolver ao orquestrador.

1. **Baixar o culto do Drive (gdown).** `pip install --user gdown`; `python -m gdown --folder <url-da-pasta> -O clientes/igreja/material-recebido/culto-<AAAA-MM-DD>/media`. O padrão de script idempotente (registro por id, só vídeo, `ffprobe` para o índice) está em `clientes/rio-sol/material-recebido/videos-ceo/baixar-drive.py`; copiar o padrão, nunca editar o da Rio Sol. A lista de ids do culto de 25/10 está em `clientes/igreja/material-recebido/culto-2026-10-25/lista-drive.json`. `media/` fica fora do git.
2. **Triagem.** Duração, resolução, rotação, codec e hora de cada arquivo em `triagem.json`. O bruto é vertical 1080x1920 por rotação −90 nos metadados: respeitar a rotação, nunca recortar 9:16 do centro.
3. **Catálogo visual com risco de imagem.** `python metodo/investigacoes/igreja-edicao/midia/folhas.py <pasta media> <pasta catalogo/folhas>` gera a folha de contato por take; uma ficha por take em `catalogo/fichas/<take>.json` (momento do culto, linha do tempo, pessoas em destaque, menores visíveis, `risco_imagem` baixo/médio/alto, nota, melhor trecho, continuidade com o take anterior), feita **olhando a folha** (Sonnet pode catalogar). O risco da ficha é o que as regras acima consultam.
4. **Transcrição small.** `python metodo/investigacoes/igreja-edicao/midia/transcrever.py <pasta media> <pasta catalogo/transcricoes> small` (Whisper pt, palavra a palavra). Depois `python metodo/investigacoes/igreja-edicao/midia/indice.py clientes/igreja/material-recebido/culto-<data>` junta triagem, fichas e transcrição no `INDICE.md`.
5. **Tratamento (uma vez por culto).** `node producao/video/igreja/analisar.js clientes/igreja/material-recebido/culto-<data>` grava `catalogo/tratamento.json`. **Sem ele o `compor.js` se recusa a rodar** e o `verificar.js` reprova no IG11. Especificação: `producao/video/igreja/TRATAMENTO.md`. Rodar em segundo plano e seguir com os passos de leitura.
6. **Escolher os trechos por objetivo e receita (decisão do orquestrador, Opus).** Ler o `INDICE.md`, as fichas e a transcrição small; para cada item de fila (objetivo, `receita`, `chave`), escolher take, janela e blocos de voz: uma ideia inteira, sem fragmento fora de contexto, 15 a 60 s de voz. R-A tipográfico (corte de pregação, `voz_sync` em zooms 1,0/1,18/1,3), R-B pregação + ilustração (só com biblioteca em `ilustracoes/`), R-C recap (b-roll de louvor mudo sob a fala), R-D manifesto curto. Aplicar as regras de direito acima ainda aqui: take de risco alto, menor em close e louvor com áudio de terceiros ficam de fora do plano. Uma frase não sai em duas peças (anotar em `excluido`).
7. **Retranscrever as janelas escolhidas com o modelo medium.** Listar `{"take","in","out"}` num `janelas.json` (padrão: `clientes/igreja/material-recebido/culto-2026-10-25/catalogo/janelas.json`) e rodar `python metodo/investigacoes/igreja-edicao/midia/transcrever-janelas.py <janelas.json> <pasta media> clientes/igreja/material-recebido/culto-<data>/catalogo/janelas medium`. Saem `catalogo/janelas/<take>_<in>-<out>.json` com tempo de palavra no tempo do arquivo original (formato `segments/words`, `words_offset: 0`). Comparar com o small: onde divergem, a palavra é incerta (ver regras).
8. **Escrever `producao/reels/igreja/<AAAA-MM-DD>-<chave>/registro/plano-edicao.json`.** Campos de `corte` (blocos `[take, in, out, janela]`, `correcoes`, `excluido`, `decisao`) estão documentados no topo de `producao/video/igreja/cortar.py`; os de `visual` (receitas, trilha, `lu`, blocos com `rosto` e planos `v`/`i`/`b`, flashes, `pb`, `cor`, `legenda`, `destaque_y`) no de `producao/video/igreja/montar.py`. Os cinco planos de 25/10 (`producao/reels/igreja/2026-10-25-*/registro/plano-edicao.json`) são o modelo. O `rosto` (fração x/y no quadro) se lê na folha de contato do trecho. Em corte de pregação com plano fechado, `destaque_y` 1040 (o 860 cai no queixo).
9. **Cortar a fala.** `python producao/video/igreja/cortar.py <peça>` grava `registro/corte.json` (texto de cada bloco, com as correções) **e** a seção `## Fala aprovada (corte)` no item de fila indicado em `item`. Com `--sem-fila` não toca no item; `--saida <arquivo>` grava o `corte.json` noutro lugar. **Ler o texto de cada bloco impresso**: é o que vai para a legenda; frase quebrada ou palavra incerta volta ao passo 8.
10. **Copy de tela e legenda pelo `voz`.** Subagente `voz` recebe a fala aprovada (a seção do passo 9), `clientes/igreja/{idioleto,tom,restricoes}.md` e a receita; devolve a seção `### Texto de tela` do item (palavras-chave, destaques com bloco e palavra, 5 ideias de `capa_hook`) e a legenda do post (tese numa linha, um pedido, sem claim, fecho só na legenda, pedido nunca na tela). Quem escreveu a copy não aprova.
11. **`registro/texto-de-tela.json`.** Transcrever a seção do item para `{"origem", "palavras_chave": [...], "destaques": [{"texto","bloco","palavra","dur"}]}` (bloco contado a partir de 1, palavra tal como aparece no bloco; formato em qualquer `texto-de-tela.json` de 25/10). Destaque branco, palavra-síntese curta.
12. **Montar.** `python producao/video/igreja/montar.py <peça>` grava `montagem.json` a partir do plano + corte + texto de tela. Palavra de destaque, flash ou P&B que não existe no bloco aborta com o nome da palavra: corrigir o plano, não o código. Conferir a soma dos planos (o script ajusta o último plano ao total da voz).
13. **Render.** `node producao/video/igreja/compor.js producao/reels/igreja/<peça>/montagem.json` (15 a 40 min). Gera `final/final.mp4`, `final.srt`, `registro/plano-cortes.json`, `registro/midia-usada.json` e `registro/antes-depois/`.
14. **Verificar por código.** `node producao/video/igreja/verificar.js producao/reels/igreja/<peça>` (IG1–IG16) e `node scripts/verificar-video.js producao/reels/igreja/<peça>/final/final.mp4 --max 90` (a família `igreja` já está na tabela do verificador; peça acima de 45 s exige `--max 90`). Zero reprovação; reprovação volta ao passo 8 ou 12, não se contorna o verificador.
15. **Olhar.** Quadros de prova do `final.mp4` em pontos escolhidos (início, destaque, flash, troca de plano, P&B, último quadro preto), conferindo legenda e destaque no lugar (y entre 270 e 1250), cara fora do texto, louvor mudo, nenhum rosto de risco. Abrir `registro/antes-depois/folha.jpg` e ouvir/medir `voz-antes.wav` x `voz-depois.wav` (corte de final de palavra, estalo, trilha sem cobrir a fala). A folha e as medidas vão ao usuário junto da peça.
16. **Capa.** Skill `criar-capa` com o motor `producao/video/igreja/capa.js`: `node producao/video/igreja/capa.js fundos <pasta da peça>` e `capa.js propostas <pasta da peça> --item fila/<item>.md --em <s>` geram prévias dos hooks do item; o humano aprova o hook (`capa_hook` e `capa_hook_aprovado_por` no frontmatter, nunca por inferência); só então `capa.js final ... --item ... --em <s>`. O gerador nunca escreve no item; `scripts/verificar-capa.js` confere.
17. **Portão.** Despachar o subagente `qualidade` (às cegas, `revisar-peca`, portão do formato em `producao/portoes.md`) com `final.mp4`, legenda e capa. O portão não sabe quem escreveu nem quantas tentativas houve. Reprovação segue o ciclo da máquina de estados (`metodo/orquestracao.md`): 2ª reprovação = `travada`, só humano destrava.
18. **Entregar.** `preparar-publicacao` monta o pacote em `entregas/`. Devolver ao orquestrador: pasta da peça, saída dos dois verificadores, `registro/corte.json` (o que saiu e por quê), `midia-usada.json`, `antes-depois/`, capa, e **o que só o humano decide** (autorização de imagem de fiel, ratificação das restrições, publicar).

Rodando "de um dia para o outro": passos 1 a 5 em lote com o culto inteiro (o 5 é o mais longo); depois, por peça, 8 → 9 → 12 → 13 → 14 em sequência, um render por vez. Parar e devolver no primeiro bloqueio real (palavra incerta que muda o sentido, risco de imagem sem autorização, verificador reprovando), com a causa, não um status parcial.

## Arquivos

| Arquivo | Papel |
| --- | --- |
| `producao/reels/igreja/<peça>/registro/plano-edicao.json` | decisão de corte e de montagem da peça (única fonte; `corte.json` e `montagem.json` são derivados) |
| `producao/video/igreja/cortar.py` | plano → `registro/corte.json` + seção da fila |
| `producao/video/igreja/montar.py` | plano + corte + texto de tela → `montagem.json` |
| `producao/video/igreja/{analisar.js,compor.js,verificar.js,antes-depois.js,capa.js}` | tratamento, render, verificação, prova e capa |

## O que esta skill não faz

Não publica, não aprova, não escreve a copy (é do `voz`) nem o hook da capa sem aprovação humana. Não reescreve fala do pregador, não usa áudio de louvor de terceiros, não gera rosto, voz nem cena de culto por IA, não gasta crédito de geração (custo zero; `midia-usada.json` registra a procedência). Não edita `compor.js`, `verificar.js` nem os motores de outros clientes. Não substitui o catálogo de risco de imagem: take sem ficha não entra em peça.
