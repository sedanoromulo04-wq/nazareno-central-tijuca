# Padrões das 11 referências (26/10/2026)

Base: fichas em `fichas/` (uma por Reel) e `fichas/_RESUMO.md` (tabela). Medidas de código (cortes, plano, fala) são confiáveis. Fonte tipográfica, "autoral" das ilustrações e relação corte-batida são inferidas e ficam como hipótese. Amostra pequena (11 peças, 11 contas) e sem dado comparável de desempenho: só o DQc (299 mil curtidas) tem alcance claro.

## 1. Quatro famílias de peça

| Família | Referências | O que carrega o ritmo | Música | Cortes/min | Plano médio |
| --- | --- | --- | --- | --- | --- |
| **A. Corte de pregação tipográfico** | Dd_9u (Jonas Madureira, edição de página) | Texto gigante e legenda palavra a palavra sobre o pregador | Quase nenhuma | ~27 | ~2,1 s |
| **B. Pregação + ilustração por frase** | DQc (299 mil curtidas), DYnb | Uma imagem/ilustração nova a cada ideia da fala | Voz dominante, trilha discreta | 29 a 67 | 0,9 a 2 s |
| **C. Recap cinematográfico** | DSaFOR, DMy2, DTjcu, DURb, DbUP | A imagem: câmera lenta, whip pan, rajada de closes | Sempre presente, cortes perto da batida (indício fraco) | 34 a 79 | 0,7 a 1,7 s |
| **D. Adoração / manifesto curto** | DX-g, DTx1, DUipo | Closes de rosto e poucas palavras | Música (e canto) | 36 a 48 | 1,2 a 1,6 s |

Leitura: a família que mais alcançou (B) é a que mais custa; a mais barata e automatizável (A) depende só do corte da pregação e de tipografia. A família C vive de **bruto bonito** (câmera, luz, câmera lenta), que o celular do dia 25 só entrega em parte.

## 2. Regras que se repetem (11 de 11 ou quase)

1. **Final em preto, sem CTA na tela.** O pedido (comentar, compartilhar) vai na legenda do post. Alguns fecham em cartão mudo ou fade.
2. **Legenda curta:** palavra a palavra ou frases de 3 a 6 palavras; nunca bloco de 3 linhas. Fala em torno de 2 a 3,7 palavras/s.
3. **Uma palavra-chave por ideia ganha tratamento:** tamanho maior, cor de destaque, outra fonte (serifa itálica) ou versão gigante no clímax. O destaque tem sempre a mesma cor dentro de uma peça (vermelho, rosa, dourado).
4. **Palavra-síntese gigante no clímax**, às vezes atrás da pessoa (profundidade): Dd_9u, DMy2, DTjcu.
5. **Respiro deliberado:** cartão preto ou de texto de 1 a 4 s, ou um plano longo (4 a 23 s) perto do fim.
6. **Flashes brancos de 1 a 2 quadros** marcam virada de seção (até 8 por peça).
7. **Rajada de planos curtos** no clímax ou no fim, ou um único plano longo para respirar.
8. **Cor:** teal e laranja nos recaps; P&B só em trechos pontuais de 3 a 8 s para o momento de choro ou oração.
9. **Duração:** 14 a 80 s; a maioria entre 28 e 60 s.
10. **Marca discreta** (assinatura pequena no pé), sem moldura nem borda.

## 3. Receitas clonáveis por código

| Receita | Entrada | Parâmetros de partida (hipótese a testar) |
| --- | --- | --- |
| **R-A** corte de pregação tipográfico | Take do pregador + transcrição palavra a palavra | 30 a 60 s; legenda palavra a palavra, 1 a 3 palavras por tela, branca; palavra-chave em vermelho/cor do acento; 1 palavra-síntese gigante atrás do pregador no clímax; 2 flashes de 2 quadros em virada; final em preto 0,5 s sem CTA; áudio só voz, com trilha discreta a 15 a 24 dB abaixo |
| **R-B** pregação + ilustração | Idem + banco de ilustrações/overlays autorais | Troca de imagem por frase (≈1 a cada 1,5 a 2 s), ilustração dentro de caixa 5:4 centralizada ou tela cheia, pregador intercalado; **só viável com biblioteca de ilustrações própria** (ver plano) |
| **R-C** recap cinematográfico | 20 a 40 planos curtos do culto + 1 trecho de fala | 30 a 75 s; planos de 0,7 a 1,7 s com cortes na batida; abertura com whip pan/borrão; momentos de choro/oração 3 a 8 s em P&B (só com autorização); rajada final; 1 plano longo; legenda pequena nas frases-chave; música obrigatória e com direito |
| **R-D** manifesto/adoração curto | 3 a 6 closes + 1 frase | 14 a 48 s; 1 a 3 palavras; música; fim em cartão mudo |

## 4. O que NÃO dá para clonar sem decisão sua

- **Ilustração por frase (família B):** exige banco de ilustrações autorais (desenho próprio, ou IA com rótulo, ou banco licenciado). É o diferencial dos Reels de maior alcance e o item mais caro.
- **Música:** todas as referências do tipo C e D têm trilha. Sem música com direito, essas famílias saem fracas ou mudas (o Instagram rebaixa Reel mudo). Ver `direitos-e-etica.md`.
- **Momentos de choro/oração em close:** as referências usam; aqui exigem autorização individual (menores, LGPD).
- **Cinematografia:** câmera lenta, whip pan e luz de teal-laranja dependem do bruto (câmera, lente, luz do palco). Parte vem em pós, parte só filmando melhor.

## 5. Lacunas

- 3 curtidas em 3 peças (contagem oculta): sem comparar desempenho.
- BPM: 6 de 11 deram 63,2 (valor-padrão do estimador). Relação corte-batida não confirmada.
- Duas peças têm o conteúdo girado 90° dentro do quadro vertical (DYnb, DUipo); duas são 16:9 e uma é 4:3: referências postadas fora do padrão também performam, mas não servem de gabarito de enquadramento.
- Nomes de fonte inferidos pela aparência.
