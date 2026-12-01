# Motor de vídeo: o que trazer do `minha-empresa`

Status: **plano de adaptação, sem código novo**. A cópia de referência está em `referencia/minha-empresa/` (proveniência em `PROVENIENCIA.md`). Princípio: primeiro entender, depois extrair para `nucleo/render/`, nunca copiar para rodar às cegas.

## 1. O que existe lá

Um motor completo para Reels de culto, em Node e Python, em seis blocos:

| Bloco | Arquivos | Função |
| --- | --- | --- |
| Tratamento | `analisar.js/.py`, `medidas.py`, `TRATAMENTO.md` | Mede cada take (cor, pele, exposição, ruído, tremor, voz) e decide o tratamento de imagem e áudio |
| Corte | `cortar.py`, `transcricao/*.py` | Transcreve com Whisper (tempo por palavra) e corta a fala a partir de um plano de edição |
| Montagem | `montar.py`, `compor.js` | Plano + corte + texto de tela viram `montagem.json`, que o compositor renderiza com ffmpeg |
| Legenda | trechos de `compor.js`, `recorte.py`, `ocupacao.py`, `fontes/` | Legenda branca com palavra-chave em vermelho gigante, posicionada pela máscara da pessoa |
| Verificação | `verificar.js`, `dependencias/verificar-video.js` | Critérios IG1 a IG18 e verificação de arquivo |
| Entrega | `antes-depois.js`, `folha.py`, `capa.js`, `trilha-adoracao.js`, `louvor*.{py,js}` | Prova antes/depois, capa, trilha sintetizada, análise de louvor |

Mais: a skill `editar-reel-igreja` (a sequência de 18 passos) e uma peça-modelo completa em `peca-modelo-hoje-nao-da/`.

## 2. O que casa com o nosso desenho

| Nosso princípio | O motor já faz |
| --- | --- |
| Peça é JSON de parâmetros, edita-se o campo e re-renderiza | `plano-edicao.json` é a fonte; `corte.json` e `montagem.json` são derivados |
| Quem gera não aprova; critério verificável | 18 critérios por código; portão às cegas |
| Edição barata | `compor.js --so-legenda` refaz **só legenda e arquivo final** sobre o vídeo já tratado; `--so-voz` refaz só a voz. É o caminho para a edição humana de legenda sem reprocessar tudo |
| Fala nunca reescrita | Correções valem só na grafia da legenda, com motivo registrado |
| Direito e ética no corte | Louvor de terceiros mudo; risco de imagem por take; palavra incerta fica fora |
| Publicação humana | A skill não publica nem aprova |

## 2.1 Efeito da decisão D-019

O dono escolheu como modelo a legenda "corrida e impacto" (`LEGENDAS.md`). O motor de referência só implementa o vermelho-gigante. Portanto:

- a etapa 3.2 passa a ser **escrever o módulo novo** de legenda corrida e de impacto, e não só tornar o antigo configurável;
- a posição do vermelho **acima da cabeça** (e a máscara de pessoa, P-32) **deixa de ser requisito** do modelo atual; o texto de impacto fica sobre o corpo;
- o módulo antigo continua útil como modelo de código para posição, zona segura e correção de métrica de fonte;
- os verificadores IG12 e IG13 precisam de recalibração para a imagem escura e fria do template (P-34).

## 3. O que choca e precisa de decisão

| Ponto | Problema | Direção |
| --- | --- | --- |
| **Dependência de outro motor** | `compor.js` importa `validar`, `palavrasDaPeca`, `filtroPlano` e `filtroCor` de `lutas/compor.js`, de outro cliente | Absorver o que for necessário no núcleo; **não** depender de `lutas` |
| **Estilo fixo no código** | Cores, fontes e corpos estão na constante `VG` | Ler de `projeto/estilo.json` (ver `LEGENDAS.md`, seção 4) |
| **Windows** | A capa e os destaques usam `C:\Windows\Fonts\seguibl.ttf` (Segoe UI Black); a legenda vermelho-gigante já usa fontes livres | Trocar a capa para Archivo Black (livre). Testar em Windows e fora dele |
| **Peso** | A máscara da pessoa usa PyTorch (DeepLabV3+); o tratamento usa OpenCV, SciPy e `nlmeans` | Avaliar alternativa leve (ver 5) |
| **Tempo** | `analisar` leva ~40 min por culto de 37 takes; render de uma peça de 15 a 50 s, de 15 a 40 min | Prévia instantânea não existe; é render com espera (P-05). Cache já atenua |
| **Acoplamento ao repositório** | Caminhos `clientes/igreja/...`, `fila/`, `producao/reels/igreja/` | Reescrever para `dados/` e `projeto/` |
| **Nomes de igreja no código** | "igreja", "culto", "pregador" nos arquivos | O núcleo usa termos genéricos; o vocabulário vem de `projeto/` |

## 4. Mapa de extração

| Arquivo de origem | Destino proposto | Camada |
| --- | --- | --- |
| `compor.js` (legenda `VG`, planos, cor, mix) | `nucleo/render/compor` (legenda configurável) | núcleo |
| `fontes/*` (OFL) e `larguras.json` | `nucleo/render/fontes/` | núcleo (licença OFL) |
| `recorte.py`, `ocupacao.py` | `nucleo/render/pessoa/` | núcleo (opcional, ver 5) |
| `analisar.*`, `medidas.py`, `TRATAMENTO.md` | `nucleo/render/tratamento/` | núcleo |
| `verificar.js` | `nucleo/portoes/` (critérios genéricos) e `projeto/` (os específicos) | núcleo e projeto |
| `cortar.py`, `montar.py` | `nucleo/render/plano` | núcleo |
| `transcricao/*` | `nucleo/render/transcricao/` | núcleo |
| `antes-depois.js`, `folha.py` | `nucleo/portoes/prova` | núcleo |
| `capa.js`, `capa-rostos.py` | Revisar na fase de artes | núcleo |
| `trilha-adoracao.js`, `louvor*` | `nucleo/render/audio` | **depois**; fora da primeira entrega |
| Regras de direito e risco, `clientes/igreja/*` | `projeto/restricoes.md` e `projeto/estilo.json` | projeto (já está lá em parte) |

## 5. Decisão aberta: máscara da pessoa

O vermelho "acima da cabeça" (decisão do dono) exige saber onde o topo da cabeça está.

| Opção | Custo | Qualidade |
| --- | --- | --- |
| Máscara por PyTorch (como lá) | Instalação pesada, render lento | Alta, cabelo passa por cima do texto |
| Detecção de rosto (YuNet, ~230 kB, OpenCV) e estimativa do topo da cabeça | Leve, já usada na capa | Média; **hipótese a testar** |
| Posição fixa no terço superior | Nenhum | Baixa; falha em plano fechado |

Recomendação: começar pela detecção de rosto, medir contra a máscara em 10 trechos reais, e só adotar a máscara se a diferença incomodar o dono.

## 6. Ordem proposta (substitui o escopo da Fase 3 do `ROTEIRO.md`)

| Etapa | O que | Prova de aceite |
| --- | --- | --- |
| 3.0 | Leitura e prova do motor original no computador do dono, com um take real | Uma peça renderizada igual à de referência, medidas dentro do critério |
| 3.1 | Esquema JSON da spec de vídeo, a partir do `plano-edicao.json` e do `montagem.json` | Validador rejeita spec inválida |
| 3.2 | Camada de legenda lendo `projeto/estilo.json` | Mesma legenda da referência a partir da configuração |
| 3.3 | Verificadores genéricos (duração, zona segura, SRT, loudness) | Peça-modelo passa; peça com defeito proposital reprova |
| 3.4 | Tratamento de imagem e voz | Antes e depois medidos |
| 3.5 | Modo "só legenda" (edição humana barata) | Trocar uma palavra e re-renderizar em segundos |

Cada etapa só começa com a anterior validada pelo dono.

## 7. Riscos

1. O estado de validação das peças é parcial (ver `LEGENDAS.md`): extrair um motor cujas saídas ainda não foram aprovadas por humano.
2. Peso e tempo podem não caber no "app local" que o dono imagina.
3. As regras de direito (louvor de terceiros, imagem de fiel) foram escritas por quem as levantou e **ainda não foram ratificadas pela igreja**.
4. Há trechos de código dependentes de ambiente do computador do dono (Windows, Python, caminho de instalação).
