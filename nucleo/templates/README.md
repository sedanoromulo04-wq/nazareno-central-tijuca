# Templates (camada de núcleo)

Estruturas reutilizáveis de peça, com **slots**. Não citam igreja, culto nem cliente: o conteúdo e o estilo entram por `projeto/`. Cada template é um JSON que a central valida (esquema na Fase 1) e preenche por parâmetros.

| Template | Arquivo | Origem |
| --- | --- | --- |
| Reel de corte de fala com legenda corrida e frases de impacto | `reel-corte-fala-impacto.json` | Estrutura medida em uma referência de edição (D-019) |
| Carrossel de recap em 7 slides, formato 3:4 | `carrossel-recap-7.json` | Estrutura medida em uma referência de carrossel (D-019) |

## Regras

1. Template guarda **estrutura e proporções**, nunca texto, foto, nome ou marca de terceiros.
2. Os valores vêm de uma referência e valem como **ponto de partida**; cada projeto os ajusta em `projeto/estilo.json`.
3. Todo valor medido leva `fonte: "referencia"`; todo valor decidido pelo dono leva `fonte: "dono"`; o que é só proposta leva `fonte: "hipotese"`.
4. Template novo entra aqui só com a estrutura em uso real ou aprovada pelo dono (critério anti-framework, `docs/CAMADAS.md`).
