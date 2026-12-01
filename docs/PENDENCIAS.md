# Pendências

Perguntas abertas. **B** = bloqueia uma fase; **O** = orienta, não bloqueia. Ao responder, a resposta vai para `DECISOES.md` e a linha sai daqui.

| Id | Pergunta | Tipo | Bloqueia | Recomendação atual |
| --- | --- | --- | --- | --- |
| P-01 | Onde o esqueleto vive: repositório-modelo próprio (`central-marketing-base`) ou extração deste após a igreja funcionar? | O | Fase 7 | Construir aqui e extrair na Fase 7, mantendo a fronteira por pasta desde já |
| P-02 | Quais outros projetos de marketing o dono tem em mente (tipo de negócio e canal)? Serve para validar os pontos de variação | O | Fase 7 | Citar 2 ou 3 casos reais |
| P-03 | O núcleo precisa de outro idioma além do português? | O | Fase 4 | Só português, até haver necessidade |
| P-04 | O corte é só ajustar início e fim, ou também dividir e reordenar? | B | Fase 3 | Ajustar e dividir; reordenar depois |
| P-05 | A prévia pode ser renderizada com espera de segundos ou precisa ser instantânea? | B | Fase 4 | Renderizada, em baixa resolução |
| P-06 | Para que serve a imagem gerada: capa, fundo, ilustração de parábola? | B | Fase 5 | Capa e ilustração; sem pessoa real |
| P-07 | O uso é só no computador ou também no celular? | B | Fase 4 | Computador. Celular só para aprovar, se necessário |
| P-08 | Testar o GPT Image 2.6 do Artlist em uma imagem real, conferir custo cotado e qualidade contra alternativas. O saldo de créditos é compartilhado com outros usos? | B | Fase 5 | Teste pequeno com cotação e aprovação; o "gpt 2.6" é do catálogo do Artlist, não confirmado na API direta da OpenAI |
| P-09 | ~~Acesso ao Drive~~ **Resolvido em 2026-12-01**: o conector lê as três pastas. Resta decidir como baixar o material pesado para o computador (Drive para computador, `rclone` ou download pelo conector) | O | Fase 2 | Drive para computador no computador do dono |
| P-10 | Onde estão as referências de design e de edição do pastor? | B | Fase 3 | Colocar em `projeto/referencias/` como índice e descrição, mídia no Drive |
| P-11 | Quem é o aprovador editorial? | B | Fase 1 | Nomear; hoje o campo está vazio |
| P-12 | Handle do Instagram da igreja e nome oficial a usar | O | Fase 5 | Informar |
| P-13 | Autorização de uso de imagem e nome: existe termo? Quem coleta? | B | Fase 2 | Definir procedimento junto à liderança |
| P-14 | Política para menores de idade em vídeo e foto | B | Fase 2 | Regra restritiva por padrão |
| P-15 | Música nos louvores: quem é titular dos direitos e a igreja tem licença? | B | Fase 6 | Verificar; até lá, cortes de louvor ficam em fase posterior |
| P-16 | Linguagem do servidor: Node ou Python? | O | Fase 4 | Escolher o que o dono já mantém no computador |
| P-17 | Meta numérica de peças por semana | O | Fase 3 | Definir com base real após o primeiro lote |
| P-18 | Confirmar com fonte primária: originalidade e inelegibilidade de agregadores (abril de 2026) e pesos dos sinais | O | Fase 5 | Tratar como hipótese em `canais/instagram/` |

## Pendência de outro repositório (registro)

O `PAINEL.md` do `minha-empresa` continua sem commit (o comando de commit foi bloqueado). Não é desta central; fica anotado para o dono.

## Pendências de design (2026-12-01)

| Id | Pergunta | Tipo | Bloqueia | Recomendação atual |
| --- | --- | --- | --- | --- |
| P-19 | Logo vetorial (claro e escuro), fontes usadas nas referências e arquivos originais em alta resolução | B | Fase 5 (artes) | Enviar ao Drive; sem o logo oficial não se produz arte final |
| P-20 | O endereço lido nas referências está correto e é o oficial para divulgação? | B | Fase 5 | Confirmar com o dono |
| P-21 | Quem pode autorizar o uso de foto de pregadores (v3, c3, k2, k3)? | B | Fase 2 | Mesmo procedimento de P-13 |
| P-22 | Texto escrito na camiseta de uma foto de mãos em oração (c2, c4, k1) é mensagem de terceiros? | O | Fase 5 | Conferir; se for, não reutilizar sem permissão |
| P-23 | Itens das artes que se repetem toda semana (nome do culto, horário, endereço) estão fixos, ou o dono quer mudar por temporada? | O | Fase 5 | Fixos em `projeto/`; tema da semana é campo |
| P-24 | Margens e áreas seguras reais do perfil no Instagram (grade do perfil, recortes) | O | Fase 5 | Verificar na documentação oficial; hoje é hipótese |
| P-25 | O perfil de referência @nazareno_central é a INCC (Campinas), não a Tijuca. A Tijuca tem conta própria? Qual o handle? Há autorização para usar o selo e a identidade da denominação? | B | Fase 5 | Informar o handle da Tijuca e confirmar o direito de uso do selo |
| P-26 | Desempenho real: o dono pode enviar capturas de insights da própria conta (alcance, envios, tempo de exibição) e dos posts da referência que mais lhe interessam? | O | Fase 5 | Enviar capturas; sem login nem leitura em massa |
| P-27 | Qual é o "Flow MCP"? Não existe no catálogo de conectores desta sessão (a busca só trouxe "Wispr Flow", ditado, e "Webflow", sites). É o Google Flow, ou outro? Há um endereço de servidor MCP ou o conector precisa ser ligado nas configurações do claude.ai? | B | Fallback de imagem | Informar qual produto e como conectá-lo; até lá o fallback fica declarado e inativo |
| P-28 | Enviar ao kit do Artlist também as grades de referência (com rostos de pregadores e a moldura magenta)? | O | Fase 5 | Não, até haver autorização de imagem (P-21); alternativa: recortar só os layouts sem rosto |
| P-29 | Ver os 5 Reels do lote 1 do `minha-empresa` e dizer se a legenda vermelho-gigante está **realmente** aprovada (as peças estão na máquina do dono, fora do git) | B | Fase 3 | Rodar a prova 3.0 no computador do dono com um take real |
| P-30 | As decisões abertas da revisão de 27/10: hook de capa, IG12 (mão no rosto), IG15 (teclado ao vivo), destravar `agora-nao` e `casa-vazia` | O | Fase 3 | Decidir no contexto desta central, já que o projeto da igreja migra para cá |
| P-31 | O motor trouxe as regras de direito e ética da igreja (louvor mudo, imagem de fiel). Elas foram ratificadas pela liderança? | B | Fase 2 | Levar `projeto/restricoes.md` à liderança |
| P-32 | Máscara da pessoa deixou de ser requisito com D-019 (o texto de impacto fica sobre o corpo). Ainda há uso para ela na capa e na posição da corrida? | O | Fase 3 | Provavelmente não; reavaliar depois do primeiro render |
| P-34 | A REF-F tem luma média 68 (o IG13 exige 70 a 150) e fundo de LED azul (o IG12 exige neutro). Recalibrar as réguas se esse for o alvo de imagem? | O | Fase 3 | Decidir o alvo de cor primeiro; depois recalibrar |
| P-36 | Confirmar com o dono os valores do template de reel (acento `#F31708`, no máximo 2 frases de impacto, corrida a 47% da altura) e escolher as fontes (a da referência não foi identificada) | B | Fase 3 | Ver o primeiro render e ajustar |
| P-37 | Qual acento de cor para o carrossel de recap (a referência usa amarelo e lilás)? | O | Fase 5 | Um acento só, da paleta da casa |
| P-38 | Completar o índice das 25 subpastas sem contagem: script local no computador do dono (recomendado), vários agentes pelo conector (caro) ou só por demanda? | B | Fase 2 | Script local; enquanto isso, só por demanda |
| P-39 | Confirmar datas e tipos: "Culto quinta - 07/06" (07/06 é domingo; arquivos de 04/06), "Imago Dei" (é o mesmo evento de 19/07?), os pares de 08/11, 09/08 e 28/06, "Culto jovem 27/7" | O | Fase 2 | Dono confirma a lista |
| P-40 | O que são as pastas FOTOS e VÍDEOS (28/11): seleção escolhida pelo dono ou despejo de material? Os UUID são de mensageiro ou rede social? | O | Fase 2 | Dono explica; depois, triagem visual |
| P-41 | Quem é a pessoa responsável por enviar material e por registrar autorização de imagem? Várias contas enviam | B | Fase 2 | Nomear uma pessoa |
