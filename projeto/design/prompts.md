# Biblioteca de prompts

Para o GPT Image 2.6 (Artlist). Regras de uso:

1. **Sem texto na imagem.** A palavra "texto" nunca aparece como pedido; ao contrário, o prompt diz "sem letras, sem números, sem logos".
2. **Sem pessoas** nas placas. Silhuetas anônimas de mão só como sombra.
3. Sempre indicar o formato, o espaço reservado para o título e a paleta.
4. Prompt de refinamento é **mínimo**: nomeia só o que muda e manda manter o resto idêntico.
5. Nada de nome de pessoa, nome da igreja ou endereço no prompt (privacidade).

Os trechos entre `{ }` são parâmetros.

## P-01 · Placa de fundo escura com mão em sombra (famílias D e F)

```
Fundo para cartaz religioso, vertical {formato}. Parede texturizada em {cor_fundo}, iluminação lateral suave,
sombra projetada de uma mão aberta e erguida, desfocada, ocupando o terço superior. Degradê escuro para a base,
vinheta forte, granulação de filme visível, tom {adjetivo_emocao}. Parte central e inferior limpas e calmas para
receber um título. Sem letras, sem números, sem logotipos, sem rostos, sem marcas d'água.
```

## P-02 · Textura de parede com mão em relevo (família V)

```
Detalhe fotográfico de parede de gesso áspera em tom {cor}, luz rasante quente, sombra de mão em primeiro plano
no canto direito, profundidade rasa, granulação. Metade inferior escura e uniforme. Sem texto, sem rostos.
```

## P-03 · Ambiente de templo vazio (famílias V, C)

```
Interior de um salão de culto simples visto do fundo, cadeiras vazias em fileiras, luz fria azulada com um ponto
de luz quente ao fundo, foto de celular noturna, granulação, levemente subexposta, sem pessoas, sem letras,
sem símbolos legíveis.
```

## P-04 · Bloco de degradê com granulação (famílias F, K)

```
Fundo abstrato vertical, degradê suave de {cor_topo} para {cor_base}, granulação analógica visível,
vinheta nas bordas, nenhuma forma definida, nenhum texto.
```

## P-05 · Tratamento de foto existente (edição de imagem)

Usar a edição sobre a imagem enviada, não geração do zero:

```
Aplicar tratamento fotográfico: granulação de filme, vinheta escura nas bordas, contraste médio-alto e tom
{frio|quente}. Manter composição, pessoas, posições e todos os elementos idênticos. Não adicionar nem remover
nada. Não alterar rostos.
```

## P-06 · Refinamento mínimo

```
Mudar apenas {o_que_muda}. Manter todo o resto idêntico.
```

## P-07 · Exploração de estilo (permite texto, só para escolher)

```
Cartaz vertical {formato} para culto de {dia} às {hora}, estilo {familia: descrição curta de familias.md},
paleta {paleta}. Título grande "{titulo}". Tipografia {papel}. Foto de fundo: silhueta de mão erguida.
```

Aviso: a saída de P-07 serve para **escolher estilo**. O texto que o modelo escrever na imagem não é usado em produção; o template reescreve tudo por código (`docs/ARTES.md`, seção 6).

## Cotação e lote

- Cotar antes. Para exploração, pedir um **lote** de variações (a cotação do lote é única).
- Rodada ampla sugerida: **6 a 12 variações** por brief.
- Escolher o modelo, o tamanho e a qualidade pela configuração do modelo no momento (`get_model_config`): não fixar valores aqui.

## Cotação de referência (2026-12-01)

Uma placa (P-01) com GPT Image 2.6, qualidade média, 2K, foi cotada em **90 créditos** pelo Artlist. É um valor de um dia, não uma regra: recotar sempre antes de gerar. Nada foi gerado nessa consulta.
