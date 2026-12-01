# Referências de edição e carrossel (2026-12-01)

Duas referências enviadas pelo dono. Ambas são do perfil **Novos Começos Niterói** (colaboração com o pastor Felippe Valadão). Valem como **estilo**; não se copia texto, foto, nome nem imagem.

| Id | Tipo | Link |
| --- | --- | --- |
| REF-E | Carrossel | `instagram.com/p/De7MCO3Grhj/` |
| REF-F | Reel (edição) | `instagram.com/reel/DewJNWfMvVn/` |

## O que consegui ver e o que não

Sem login, o Instagram mostra de cada post só a **capa estática** e a legenda do post. Por isso:

| Referência | Vi | Não vi |
| --- | --- | --- |
| REF-E carrossel | O 1º slide e a legenda do post | Os demais slides (a ordem, o ritmo e o fecho) |
| REF-F reel | O quadro de capa e a legenda do post | **O vídeo**: movimento, cortes, ritmo, transições e efeitos animados |

Tudo abaixo vem de **uma imagem por referência**. Onde a pergunta exige movimento, escrevi "não observável". Para completar, o dono pode enviar o arquivo do vídeo (gravação de tela serve) e os slides do carrossel; a análise de quadros usa o `folha.py` do motor de referência.

## Os cinco pontos pedidos

### 1. Legenda

| Aspecto | REF-F (capa do reel) | Nosso padrão hoje (`LEGENDAS.md`) |
| --- | --- | --- |
| Hierarquia | **Três tamanhos em uma frase**: "Não transforme" pequeno em branco, "a tua dor" médio em vermelho, "no teu" pequeno em branco, "endereço" grande em vermelho | Duas camadas: branco grande para tudo, vermelho gigante só em palavras-chave |
| Tipografia | Grotesca condensada pesada, minúscula e maiúscula misturadas, entrelinha apertada | Archivo Black e Anton, vermelho em caixa alta |
| Cor | Branco e vermelho vivo sobre fundo azul-petróleo | Branco `#FFFFFF` e vermelho `#D7141A` |
| Posição | **Sobre o peito e o microfone**, no terço inferior, empilhada à esquerda do orador | Branco em y 1180; vermelho **acima da cabeça** |
| Organização | A frase inteira como **bloco de impacto** no quadro | Palavra a palavra |

Conflito a decidir: esta referência põe o texto **sobre o corpo**, e a nossa regra (decisão do dono de 27/10) é manter o vermelho **acima da cabeça**. Pode ser que a nova referência substitua a regra, ou que seja outro uso (capa). **P-33.**

Não observável: o ritmo de entrada das palavras, o tempo em tela, a animação.

### 2. Enquadramento

| Aspecto | REF-F | REF-E |
| --- | --- | --- |
| Formato | Vertical 9:16 | Capa quadrada recortada de uma capa vertical |
| Plano | **Médio**, da cintura para cima, orador no terço central-direito | Rosto do orador em **plano muito fechado**, no canto inferior direito, cortado pela borda |
| Cabeça | Topo da cabeça a ~20% do quadro; espaço aéreo moderado | Cabeça grande, corte generoso |
| Fundo | Muro de LED azul com ruído de pixel, tribuna de acrílico à frente | Cantora ao fundo, em segundo plano, desvanecida |
| Profundidade | Tele compacto, fundo desfocado, orador isolado | Duas camadas: cantora atrás (transparente), orador à frente |

Para nós: o plano médio da REF-F é o que um celular com apoio fixo consegue; o plano fechado da REF-E pede foto de boa qualidade e **autorização de imagem** (rosto identificável).

### 3. Efeito visual

| Efeito | Onde | Observação |
| --- | --- | --- |
| **Meio-tom (halftone)** em pontos | REF-E, sobre todo o fundo | Textura de pontos sobre a imagem, como impressão de revista |
| **Duotone azul-petróleo** | REF-E | A foto inteira vira tons de azul e ciano, com pele ainda quente |
| **Sobreposição com transparência** | REF-E | A cantora se dissolve na base em degradê |
| **Faixa de rótulo** | REF-E | "DOMINGO" em branco sobre barra azul `#1D62A5`; "SUNDAY SERVICE" em branco fino |
| **Granulação de LED** | REF-F | Textura do próprio muro de LED, não é efeito aplicado |
| Efeitos animados (zoom, flash, transição) | REF-F | **Não observável** |

### 4. Filtro e cor

| Aspecto | REF-F | REF-E |
| --- | --- | --- |
| Dominante | Azul-petróleo profundo (fundo ~`#003251`) | Teal e ciano (fundo de `#15506A` a `#3891A1`) |
| Pele | Quente e saturada (~`#C9A470`), em contraste com o fundo frio | Quente, com alto contraste local |
| Contraste | Médio-alto, pretos densos | Médio |
| Tendência | **Frio no fundo, quente na pele** (teal e laranja) | Idem |

O dominante azul é **o inverso** da nossa paleta de quente (petróleo, vinho, ouro). Pode servir de **paleta de campanha** (E) e de cor alternativa do grade de vídeo. Registro como hipótese a testar, não como regra.

### 5. Tratamento de imagem

| Aspecto | Observação |
| --- | --- |
| Nitidez | Alta no orador, fundo desfocado por óptica (não por pós) |
| Ruído | Baixo no orador; textura de LED no fundo |
| Estabilidade | Câmera estável, provavelmente com apoio ou estabilizador (**não observável em movimento**) |
| Retoque | Pele **sem aspecto plástico**; brilho de pele preservado |
| Áudio | Não observável |

Comparação com o motor de referência (`MOTOR-VIDEO.md`): o tratamento do motor mede neutro de cinza (|R−G| e |B−G| ≤ 4) e leva a pele a 123° de matiz. A REF-F tem **fundo azul forte** por ser um muro de LED, e isso **quebraria o critério de neutro** do verificador. A régua IG12 foi escrita para sala com parede branca ou teto: não serve a palco com LED colorido sem ajuste (**P-34**).

## O que isso muda no sistema

| Item | Proposta | Status |
| --- | --- | --- |
| Família de arte com **halftone e duotone** | Candidata **H** (halftone): duas camadas de foto com degradê, rótulo em barra | A testar com fotos próprias |
| Estilo de legenda de capa em **três tamanhos** | Variante `bloco-3-tamanhos` para a capa de Reel | A decidir (P-33) |
| Plano médio como padrão de pregação | Orientação em `captacao.md` | Registrado abaixo |
| Grade de cor "frio e quente" | Perfil de tratamento `teal-pele-quente` | Hipótese |
| Verificador de neutro | Excluir a área do fundo de LED, ou usar máscara | P-34 |

## Pendências

- **P-33:** o texto da REF-F, sobre o peito, substitui a regra do vermelho acima da cabeça, ou é um uso só de capa?
- **P-34:** o neutro e a pele do verificador falham em palco com LED colorido. Ajustar a régua ou usar máscara do fundo?
- **P-35:** enviar o vídeo da REF-F (ou gravação de tela) e os demais slides da REF-E para análise completa de movimento e ritmo.
