# Referências de edição e carrossel (2026-12-01)

Duas referências enviadas pelo dono, ambas do perfil **Novos Começos Niterói** (colaboração com o pastor Felippe Valadão). Valem como **estilo e método**; não se copia texto, foto, fala, nome nem marca.

| Id | Tipo | Link | Material analisado |
| --- | --- | --- | --- |
| REF-E | Carrossel, 7 slides | `instagram.com/p/De7MCO3Grhj/` | Os 7 slides (640×853) pela página de incorporação pública |
| REF-F | Reel, 77,6 s | `instagram.com/reel/DewJNWfMvVn/` | O vídeo inteiro (720×1280, ~24 qps, áudio AAC) pela página de incorporação pública |

Os arquivos baixados ficaram **fora do repositório** (pasta temporária da sessão): são de terceiros e serviram só para medir. Nenhuma conta foi usada; só as páginas públicas de incorporação.

Método: folha de contato a cada 2 s, detecção de cortes por mudança de cena, quadros em tamanho real nos pontos de interesse, estatística de cor por segundo (`signalstats`), loudness (`ebur128`) e nível RMS por janela de 100 ms.

---

## REF-F · Reel (edição)

### Estrutura

| Trecho | Tempo | O que acontece |
| --- | --- | --- |
| Abertura fria | 0 a 1,8 s | Pregador já falando, plano médio |
| Flash | 1,8 s | Clarão branco de 3 quadros |
| **Frase-gancho** | 1,8 a 5,4 s | A frase-tese da pregação montada em tipografia grande sobre a imagem |
| Flash | 5,4 s | Clarão de 2 quadros |
| Corpo | 5,4 a 27,6 s | A história, legenda corrida |
| Flash e **clímax 1** | 27,6 a 33,8 s | Corte para plano fechado; frase de impacto grande |
| Flash | 33,8 s | Perfil fechado, depois volta ao plano médio |
| Câmera 2 | a partir de ~55 s | Outro ângulo, câmera na mão, fundo azul mais escuro, mais movimento |
| Fecho | até 77,6 s | Pregador repete a frase-tese, que **já tinha aparecido como gancho** no início |

Leitura: a frase mais forte da pregação, dita perto do fim (~52 a 57 s), **abre** o vídeo como gancho, e o vídeo **fecha** nela. É o mesmo princípio da lição R1 do motor de referência ("abrir pela promessa").

### 1. Legenda: dois modos

| Modo | Uso | Tipografia | Cor | Posição | Tamanho |
| --- | --- | --- | --- | --- | --- |
| **Corrida** | Todo o vídeo | Sem serifa seminegrito, minúscula, pontuação mantida ("sair,", "tá queimada.") | Branco, sem caixa e sem contorno, sombra suave | **Centro do quadro**, na altura do peito (~47% da altura) | Pequena (~3% da altura); 2 a 4 palavras por vez |
| **Frase de impacto** | 2 vezes: o gancho e o clímax | Sem serifa negrito, **tamanhos misturados** na mesma frase; palavras de ligação pequenas ("no teu", "se"); a palavra principal enorme | Branco e **vermelho `#F31708`** | Centro, de 48% a 60% da altura, **por cima do corpo** | De médio a enorme |

Animação da frase de impacto: montada **palavra a palavra**; as palavras vermelhas entram com **desfoque**, e "reanimou" é revelada **letra a letra**. Depois de completa, fica parada até o corte.

Diferenças em relação ao nosso padrão (`docs/LEGENDAS.md`):

| Nosso padrão hoje | REF-F |
| --- | --- |
| Branco grande (112 px) o tempo todo | Branco **pequeno** o tempo todo |
| Vermelho gigante em várias palavras-chave por peça (8 a 12) | Vermelho só em **2 momentos** por vídeo |
| Vermelho **acima da cabeça** | Texto **sobre o peito**, na frente do corpo |
| Palavra a palavra | Corrida em grupos de 2 a 4 palavras; impacto montado palavra a palavra |

### 2. Enquadramento

| Plano | Quando | Observação |
| --- | --- | --- |
| Médio (cintura para cima), tribuna de acrílico à frente | Base do vídeo | Câmera fixa; cabeça a ~20% do topo |
| Fechado (peito para cima) | Clímax (27,6 s) | Aproximação forte |
| Perfil fechado | 33,8 s | Ângulo diferente, mesmo instante |
| Médio em movimento, outro ângulo | A partir de ~55 s | Segunda câmera na mão, com borrão de movimento |

São ~17 mudanças de plano em 77,6 s (uma a cada 4,5 s), entre cortes de câmera e aproximações. Há **duas câmeras**: uma fixa e outra móvel.

### 3. Efeito visual

| Efeito | Medida |
| --- | --- |
| **Flash branco** | 4 vezes (1,8, 5,4, 27,6 e 33,8 s), 2 a 3 quadros, luma máxima: marca as mudanças de seção |
| Tipografia cinética | Ver legenda |
| Desfoque na entrada da palavra | Nas palavras vermelhas |
| Revelação letra a letra | No clímax |
| Movimento de câmera | Só na segunda câmera (operador), não é efeito de pós |

O nosso motor de referência já tem flash de 2 quadros a 85%: **o recurso já existe**.

### 4. Filtro e cor

| Medida (média do vídeo) | Valor | Leitura |
| --- | --- | --- |
| Luma média | 68 (de 0 a 255) | Imagem **escura** |
| Preto mínimo | ~12 | Pretos **levantados**, efeito "filme" |
| Saturação média | 21 | **Baixa**; cor contida |
| Fundo | Azul-petróleo (`#003251` aprox.) | O muro de LED domina o quadro |
| Pele | Quente (~`#C9A470`) | Contraste frio/quente |

Atenção: o nosso verificador de referência exige luma média **de 70 a 150** (IG13). A REF-F, com 68, **seria reprovada**. A régua foi escrita para outro tipo de imagem e precisa ser recalibrada se este for o alvo (P-34).

### 5. Tratamento de imagem e som

| Aspecto | Observação |
| --- | --- |
| Nitidez | Alta, com pouca profundidade de campo (câmera de cinema ou lente boa) |
| Textura | Granulação grossa no fundo (o LED e provavelmente grão aplicado; não dá para separar) |
| Estabilidade | Câmera 1 estável no tripé; câmera 2 deliberadamente móvel |
| **Loudness** | **−14,2 LUFS** integrado: o mesmo alvo do nosso motor |
| **Faixa dinâmica** | **2,0 LU**: compressão muito forte; a fala fica sempre no mesmo volume |
| Fundo sonoro | Nunca cai abaixo de −40 dB por 0,3 s: há um **fundo contínuo** sob a voz (trilha ou ambiência do culto; não dá para afirmar qual) |

---

## REF-E · Carrossel (7 slides, formato 3:4)

Formato medido: **640×853, proporção 3:4** (não 4:5).

| # | Função | Composição | Recursos |
| --- | --- | --- | --- |
| 1 | **Capa** | Pregador na tribuna em primeiro plano; cantora desvanecida atrás | Duotone azul-petróleo, **meio-tom** no fundo, rótulo "DOMINGO" em barra azul, logo pequeno |
| 2 | Momento | Mãos partilhando algo, em cor quente, com uma **foto em P&B encaixada** (homem em adoração) | Mistura cor e P&B em camadas |
| 3 | **Tese** | "DIVERSÃO DISTRAI" no alto e "ALEGRIA SUSTENTA" embaixo, em amarelo `#F3E188`, sobre foto quente de criança correndo | Contraste de duas frases; texto largo em caixa alta |
| 4 | **Mensagem** | Fundo de papel **creme** `#E8E2D4` com 5 faixas panorâmicas empilhadas, como tiras de filme; a frase se distribui entre as faixas | Editorial, muito espaço |
| 5 | Chamado | Foto dividida: banda em cor em cima, cantora ajoelhada em **P&B** embaixo; texto espaçado em caixa alta | Corte cor e P&B |
| 6 | Adoração | Três recortes de rosto em caixas de cantos arredondados com fundo **lilás** `#8273C4`, sobre grande foto em P&B com confete | Camadas e cor de acento |
| 7 | **Convite** | Multidão com confete; no canto, nome do próximo culto e horário em amarelo | Chamada para o próximo culto |

Leitura: é um **recap do culto em forma de história** (capa → momentos → tese → mensagem → chamado → adoração → convite). É o equivalente em carrossel da receita R-C (recap) do motor de vídeo.

Sistema visual do carrossel: **alternância cor e P&B**, meio-tom, amarelo como cor de texto, papel creme, acento lilás, fotografia boa em todos os slides.

---

## O que isso muda no nosso sistema

| Item | Proposta | Status |
| --- | --- | --- |
| Estrutura de Reel de pregação | Abertura com a **frase-tese** (gancho), corpo, clímax, fecho na mesma frase; flash nas mudanças de seção | Já coerente com o motor (R1 e flashes) |
| Legenda | Novo modo **"corrida + impacto"**: corrida pequena no centro, frase de impacto em branco e vermelho com tamanhos misturados, só 2 vezes por vídeo | **Decisão do dono (P-33)**; conflita com o vermelho acima da cabeça |
| Cor do vídeo | Perfil "fundo frio, pele quente, pretos levantados, saturação baixa" | Hipótese; exige recalibrar IG13 (P-34) |
| Som | −14 LUFS com compressão forte (faixa ~2 LU) e fundo contínuo | O alvo de loudness já bate; a compressão é mais forte que a nossa |
| Câmeras | Duas: fixa (plano médio) e móvel | Depende de equipe e material (`captacao.md`) |
| Carrossel de recap | Família nova **R (recap em história)**, 7 slides, em 3:4 | A testar com fotos próprias |
| Formato de carrossel | 3:4 (1080×1440) | Hipótese; confirmar na documentação oficial (P-24) |
| Efeitos de arte | Meio-tom, duotone, faixas de filme, encaixe cor e P&B | Entram como recursos das famílias H e R |

## Pendências

- **P-33:** a legenda passa a ser "corrida pequena + 2 frases de impacto sobre o corpo" (REF-F), ou continua o vermelho gigante acima da cabeça em várias palavras? Também é possível ter os dois como estilos e testar.
- **P-34:** recalibrar o IG13 (luma) e o IG12 (neutro) se o alvo for a imagem escura e fria da REF-F.
