# Legendas

> **Atualização (2026-12-01, D-019).** O dono decidiu que o **modelo atual** é o da nova referência de edição: legenda **corrida pequena** (branco, centro do quadro) mais **no máximo 2 frases de impacto** em branco e vermelho, com tamanhos misturados, sobre o corpo. A especificação está em `nucleo/templates/reel-corte-fala-impacto.json` e `projeto/estilo.json` (`legenda`). O modelo "branco grande com vermelho gigante acima da cabeça", descrito abaixo, passa a ser **modelo anterior**: mantido como alternativa de teste e como documentação do motor de referência, não como padrão.
>
> Consequência: o motor de referência (`referencia/minha-empresa/`) **não implementa o modelo atual**. Falta escrever o módulo de legenda corrida e de impacto (`docs/MOTOR-VIDEO.md`, etapa 3.2).

# Modelo anterior (vermelho gigante): o que estava validado

Fonte: motor `igreja` do `minha-empresa` (`referencia/minha-empresa/`). Este documento descreve o **estilo de legenda aprovado pelo dono**, o que foi **verificado por código** e o que **ainda não foi validado**. Camada: o mecanismo é de núcleo, o estilo é de projeto (`projeto/estilo.json`).

## 1. O que está validado e o que não está

| Afirmação | Situação |
| --- | --- |
| O estilo **branco grande com palavra-chave em vermelho gigante** é o padrão da igreja | **Decisão do dono** em 27/10/2026, a partir da referência `Dd_9u-KPEEY`: "a legenda ficou muito simples; a cor precisa ser branca e vermelha bem grande" |
| O vermelho fica **acima da cabeça** do pregador, nunca atravessando o corpo | **Decisão do dono** em 27/10/2026, depois de ver a palavra "BANQUETE" atravessar o pastor. Substitui a regra anterior de passar atrás |
| As 5 peças do lote 1 foram renderizadas com esse estilo | **Verificado** nos registros (`legenda.estilo: vermelho-gigante`, de 8 a 12 palavras vermelhas por peça) |
| Três peças passaram nos critérios IG1 a IG16 | **Verificado por código**: agora-nao, casa-vazia e hoje-nao-da. Duas reprovaram em um critério cada (IG12 de pele, no ainda-tem-lugar; IG15 de voz, no recap-25-10) |
| Os critérios IG17 (vermelho acima da cabeça) e IG18 (inteligibilidade) existem no verificador | **Verificado no código**, mas os registros salvos de verificação **não os mostram**: foram criados no mesmo dia, depois das peças |
| **Nenhuma peça foi aprovada por humano nem publicada** | **Fato** (revisão de 27/10): duas peças estão `travada`, duas em `roteiro`, uma em `produzida` |

Conclusão: o **estilo** é validado pelo dono; o **resultado final** ainda não. Quem validar aqui deve olhar as peças de verdade antes de chamá-las de "oficiais". Isso fica como pendência (P-29).

## 2. A especificação do estilo

Duas camadas, ambas mostrando a palavra **só no instante em que é dita**. É legenda, não tarja nem frase de efeito: texto que não foi dito não entra.

| Camada | Palavras | Fonte | Tamanho | Cor |
| --- | --- | --- | --- | --- |
| **Frente** | Todas as palavras, reveladas uma a uma, com entrada em escala | Archivo Black | 112 px, mínimo 72 px; largura máxima 980 px; posição vertical 1180 | Branco |
| **Fundo** (palavra-chave) | Só as `palavras_chave`, de 1 a 3 palavras por evento | Anton | Enche a largura (até 1000 px), altura máxima 620 px, esticado na vertical até 230% | Vermelho `#D7141A` |

Regras do vermelho:
- Duração de 0,6 a 2,4 s por evento, sem sobrepor o seguinte.
- **Posição pela máscara da pessoa:** a base fica 24 px acima do topo da pessoa (percentil 95 no tempo), o topo nunca abaixo de 120 px, altura mínima de 200 px em plano fechado. Quando o plano não tem câmera (ilustração ou animação), a palavra vai ao alto, acima da caixa da imagem.
- Zona segura de legenda: y entre 270 e 1250.
- Em cada pedaço de legenda, no máximo 3 palavras (SRT).

Armadilha técnica registrada: o renderizador de legenda (libass) dimensiona a fonte pela altura da métrica da fonte, não pelo corpo. Sem a correção de `fontes/larguras.json` (`_fator_ass`), o Anton saía com 58% do tamanho calculado.

## 3. Verificação por código (o que o motor confere)

| Critério | Confere |
| --- | --- |
| IG5 | Legenda e blocos vermelhos dentro da zona segura (y 270 a 1250) |
| IG8 | SRT com no máximo 3 palavras por pedaço |
| IG17 | Palavra vermelha sobre câmera fica **acima** da cabeça, nunca cruzando a pessoa |
| IG18 | Nenhuma palavra falada mais de 12 dB abaixo da mediana (legibilidade da voz) |
| Portão (à parte) | Cada palavra vermelha está dentro da fala, no SRT |

IG1 a IG4, IG6, IG7 e IG9 a IG16 tratam de duração, áudio, tratamento de imagem e voz (ver `referencia/minha-empresa/motor-igreja/README.md`).

## 4. O que é núcleo e o que é projeto

| Núcleo (qualquer projeto) | Projeto (`estilo.json`) |
| --- | --- |
| Legenda em duas camadas, palavra a palavra, por tempo de palavra | Ligar ou desligar o vermelho gigante |
| Cálculo de posição pela máscara da pessoa | Fontes (nome e arquivo) e corpos |
| Verificadores de zona segura, SRT e legibilidade | Cores e posição vertical padrão |
| Correção de métrica de fonte | Lista de `palavras_chave` por peça (decisão do redator) |

Hoje o motor tem o estilo **fixo no código** (`VG` em `compor.js`). Para virar núcleo ele precisa ler esses valores de `projeto/estilo.json`. Ver `docs/MOTOR-VIDEO.md`.

## 5. Fora do estilo validado

- O amarelo de acento e a palavra-síntese gigante (`destaques[]`) **saíram** da igreja por decisão do dono.
- A capa do Reel usa outro estilo (Segoe UI Black, uma palavra em âmbar) e **não** é a legenda; tem aprovação de hook humana (CP1).
