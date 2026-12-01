# Sistema de design no Artlist

Kit de estilo **Nazareno Tijuca** (id `1c8bd75f-9434-4661-b867-e2872278085f`), criado em 2026-12-01 na conta do dono. O repositório é a fonte da verdade; o kit é um espelho que aplica o estilo às gerações do Artlist.

## Conteúdo do kit

| Item | Tipo | Origem no repositório |
| --- | --- | --- |
| Paleta Nazareno Tijuca (10 cores) | paleta | `paletas.md` e `estilo.json` |
| Direção visual | texto | `familias.md`, `marca-e-foto.md` |
| Regras e proibições | texto | `marca-e-foto.md`, `restricoes.md` (RS-07) |
| Famílias de layout | texto | `familias.md` |
| Referência C: convite editorial (sem rostos) | imagem | `referencias/REF-C-c1-tema-1.jpg` |
| Fundo aprovado: petróleo com mão em sombra | imagem | rodada 1, item 1 |
| Fundo aprovado: noite com feixes de luz | imagem | rodada 1, item 3 |
| Fundo aprovado: âmbar com parede áspera | imagem | rodada 1, item 4 |

## Como usar

Em toda geração de fundo, passar o kit de estilo. A central lê o id em `projeto/capacidades.json`.

## Limite do kit

- Um kit mistura referências de imagem no pedido. Muitas referências podem estourar o limite do modelo; por isso o kit é curto de propósito.
- O logo **não está no kit** (P-19). Quando chegar o arquivo oficial, entra como item.
- O kit orienta o **fundo**. O texto das artes continua sendo composto por código.

## Sincronização

| Mudança no repositório | Ação no kit |
| --- | --- |
| Paleta nova | atualizar o item de paleta |
| Família nova (E, Q depois de testadas) | atualizar o texto "Famílias de layout" |
| Fundo aprovado novo | adicionar imagem |
| Regra de proibição nova | atualizar "Regras e proibições" e `prompts.md` |

## Fallback

Outro provedor não terá este kit. Por isso os prompts de `prompts.md` repetem as proibições por texto. Ver `docs/INTEGRACOES.md`, seção 2.0.1.
