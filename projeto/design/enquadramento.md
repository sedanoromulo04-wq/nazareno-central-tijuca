# Enquadramento de pessoas nas molduras do template (D-033)

Regra de casa: **pessoa bem enquadrada é verificada por código, não por olho** (princípio 8). O motor (`projeto/ferramentas/enquadrar.py`) escolhe sozinho foto, ângulo, zoom e posição de cada moldura; o portão (`conferir`) refaz as contas no slide pronto.

## De onde vêm os números
Medidos no slide 2 do carrossel de referência oficial (REF-H, `referencias.md`). A imagem é de terceiros e não fica no repositório.

| Moldura da referência | O que se vê | Número usado |
| --- | --- | --- |
| Grande (gente de costas, mãos erguidas) | mão erguida a ~10% do topo, cabeças a ~15% | de costas: topo da silhueta a 8% do topo |
| Média (pregador) | plano médio, rosto a ~27% do topo, rosto ~17% da altura | rosto a 34% do topo, 11% a 24% da altura |
| Pequena sobreposta (Kids) | plano próximo, rosto a ~46% do topo, ~30% da altura | rosto a 38% do topo, 16% a 34% da altura |

## Regras duras (o portão reprova)
1. Rosto nunca cortado pela borda da moldura (rosto principal com folga de 3%; rosto secundário relevante inteiro dentro ou inteiro fora).
2. Rosto nunca coberto por outra moldura desenhada por cima, etiqueta ("CULTO", "CULTO KIDS") ou texto sobre a foto.
3. Topo da pessoa (cabeça, mão erguida) não pode perder mais de 4% da silhueta.
4. Capa: rosto grande (mais de 9% da altura) nunca sob o título.

## Composição (o motor procura o melhor; não reprova)
Rosto na linha-alvo do papel da moldura, no centro ou num terço; tamanho do rosto na faixa do papel; pessoa ocupando bem a moldura sem cortar lados; sem ampliar a foto mais que ~1,7x. Pessoa de costas: o topo da silhueta faz o papel do rosto.

## O que o motor decide sozinho
- **Foto por moldura**: entre as fotos aprovadas na escolha crítica, a de melhor nota para aquela moldura, com peso contra repetição e bônus para as fotos pedidas pelo dono. Foto que não cabe sem cortar rosto fica de fora (hoje: 13 e 17).
- **Ângulo**: endireita foto torta pelas linhas quase verticais (parede, coluna, porta). Só gira se as linhas concordam e aparecem em mais de um ponto da foto; linha num canto só é perspectiva da lente.
- **Zoom e posição** do recorte.

## Ferramentas
- `detectar_pessoas.py`: rostos (YuNet) e silhueta de pessoa (U²-Net). Modelos baixados uma vez para `saidas/modelos/` (fora do git). Só caixa e máscara, nenhuma identificação.
- `enquadrar.py`: `endireitar`, `escolher`, `recortar_janela`, `conferir`.
- `arte_amostragem_enquadrada.py`: aplica tudo nos templates U1, U2, U3 e na capa; grava `conferencia-enquadramento.json`.
- `conferencia_visual.py`: desenha o que o portão conferiu (verde rosto, vermelho área coberta, amarelo linha-alvo).

Template novo: declarar as molduras na ordem de desenho e os textos por cima em `LAY`; o resto sai sozinho.
