# Decisões

Registro datado. Uma decisão por bloco; não se edita o passado, acrescenta-se uma nova que o revoga.

Formato: **D-NNN · data · decisão** → motivo → alternativa descartada → consequência.

---

### D-001 · 2026-11-26 · Projeto da igreja em repositório próprio
Motivo: o `minha-empresa` mistura projetos, skills e ferramentas, o que contamina o contexto de cada um.
Descartado: continuar a igreja dentro do `minha-empresa`.
Consequência: o `minha-empresa` segue ativo para os demais projetos; a igreja não depende dele.

### D-002 · 2026-11-26 · Forma de app local
Motivo: o usuário tem computador próprio; ffmpeg nativo; elimina dependências frágeis da Central anterior (Notion, artifact do claude.ai, tarefa agendada no Windows).
Descartado: PWA em nuvem e ffmpeg no navegador.
Consequência: acesso por celular fica em aberto (`PENDENCIAS.md`, P-07).

### D-003 · 2026-11-26 · Peso no Drive, só índice e decisão no git
Motivo: repositório leve; respeita direito de imagem; evita vazamento.
Consequência: `.gitignore` bloqueia mídia; índice em `dados/indice/`.

### D-004 · 2026-11-26 · Publicação é ato humano
Motivo: segurança editorial e de imagem; confiança da liderança.
Consequência: nenhum componente publica sozinho.

### D-005 · 2026-11-26 · Edição por parâmetros, não por linha do tempo
Motivo: cobre o requisito de edição humana com custo muito menor.
Consequência: a peça é uma spec JSON; cada edição é uma nova versão.

### D-006 · 2026-11-26 · Estados enxutos
Estados: `pauta`, `produzida`, `aprovada`, `publicada`, mais `reprovada`, `travada` e `arquivada`.
Motivo: etapa sem decisão não merece estado.
Descartado: estado `roteiro` separado.

### D-007 · 2026-11-26 · Esqueleto em três camadas
Núcleo, Canal, Projeto; a camada de baixo nunca cita a de cima.
Motivo: impedir que regra de um projeto vire regra de todos.
Consequência: `CAMADAS.md` é lei de fronteira.

### D-008 · 2026-11-26 · Critério anti-framework
Só vira configuração o que já variou entre dois projetos reais (igreja e Rio Sol).
Consequência: a lista de pontos de variação é curta de propósito.

### D-009 · 2026-11-26 · Esqueleto distribuído como repositório-modelo
Motivo: isola contexto por projeto.
Custo: melhorias do núcleo não propagam sozinhas.
Consequência: `nucleo/VERSAO`; script de atualização só após o segundo projeto. Local do repositório-modelo em aberto (P-01).

### D-010 · 2026-11-26 · Id do modelo de imagem é configuração
Motivo: "gpt 2.6" não foi confirmado na API da OpenAI; ids mudam e há relato de aposentadoria.
Consequência: `capacidades.json` guarda o id; confirmar antes da Fase 5.

### D-011 · 2026-11-26 · Fase 0 só com documentos
Motivo: lema "organização antes de ação".
Consequência: nenhum código antes de o dono validar os documentos (`ROTEIRO.md`).

### D-012 · 2026-12-01 · Artlist (MCP) como provedor de geração de imagem
Motivo: o catálogo do Artlist inclui GPT Image 2.6 e outros modelos de imagem; há cotação prévia de custo, confirmação para gerações caras, edição de imagem anterior e kits de estilo. A conexão foi feita na sessão.
Descartado (por ora): API da OpenAI direta, que fica como adaptador de reserva.
Consequência: o núcleo expõe uma interface de provedor de imagem; Artlist é o primeiro adaptador. Revisa D-010: o nome do modelo continua configuração, agora com provedor definido. Só imagem entra; vídeo, música, voz e 3D do mesmo serviço ficam fora da base.
Pendente: teste do modelo em imagem real e conferência do custo (P-08).

### D-013 · 2026-12-01 · Sistema de design: explorar com IA, congelar em template, texto por código
Motivo: modelo de imagem pode errar texto pequeno (horário, endereço, versículo); informação factual não pode depender de sorte. O dono quer variações em volume, no estilo das 20 referências do pastor.
Decisão: cinco famílias de layout (D, V, C, K, F) extraídas das referências; matriz família × paleta × formato × copy; o modelo gera placas de fundo e variações de exploração, o código compõe e confere o texto.
Descartado: gerar a arte final inteira no modelo de imagem, com o texto dentro.
Consequência: método no núcleo (`docs/ARTES.md`), identidade no projeto (`projeto/design/`). Tema "Quinta da Vitória" encerrado: as referências valem pelo estilo.

### D-014 · 2026-12-01 · Perfil @nazareno_central como referência principal de estilo
Motivo: o dono declarou o perfil como referência. A leitura pública (12 posts, sem login) confirmou que os layouts do pastor derivam dele e acrescentou dois padrões (campanha e oração em texto).
Decisão: tratar como referência de **estilo**, nunca de conteúdo; acrescentar as famílias candidatas E e Q; adotar o ritmo da grade e a estrutura de perfil; criar guia de captação para reduzir a distância de qualidade de foto.
Limite: nenhuma leitura em massa nem login; sem métricas, sem legendas, sem conclusões de desempenho.

### D-015 · 2026-12-01 · Referências curadas do dono ficam no repositório; kit de estilo no Artlist
Motivo: o dono pediu que os arquivos enviados fiquem salvos no workspace e virem sistema de design no Artlist.
Decisão: as 4 imagens enviadas ficam em `projeto/design/referencias/`, com **exceção explícita** no `.gitignore` (poucas, curadas, repositório privado). Isso **não revoga** a regra de que mídia pesada fica no Drive: vale só para essa pasta. No Artlist foi criado o kit **Nazareno Tijuca** (paleta, três textos de diretriz, uma referência sem rostos e três fundos aprovados). O repositório é a fonte da verdade; o kit é espelho.
Cuidado: as grades de referência trazem pregadores com rosto visível e a moldura magenta; por isso não foram enviadas ao kit, para não transmitir rostos nem texto de campanha ao gerador.

### D-016 · 2026-12-01 · Flow como fallback do Artlist
Motivo: o dono pediu o Flow como fallback.
Decisão: configurado em `capacidades.json` como **declarado e não conectado**. O fallback é por gatilho, explícito, com a mesma cotação e a mesma aprovação (`INTEGRACOES.md`, 2.0.1).
Pendente: identificar e conectar o conector (P-27). Não foi encontrado no catálogo desta sessão.

### D-017 · 2026-12-01 · Motor de vídeo de referência trazido do minha-empresa
Motivo: o dono pediu o modelo oficial de edição de vídeo com as legendas validadas.
Fato: o motor da igreja está na branch `claude/notebook-2026-10-31` do `minha-empresa`, não na `master`. O **estilo** de legenda (branca com palavra-chave em vermelho gigante, acima da cabeça) é decisão do dono de 27/10/2026. As 5 peças do lote 1 **não foram aprovadas por humano**: duas `travada`, duas reprovadas em um critério, uma `produzida`.
Decisão: copiar como **referência de leitura** em `referencia/minha-empresa/`, documentar (`LEGENDAS.md`, `MOTOR-VIDEO.md`) e só então extrair para `nucleo/render/` em etapas validadas. O motor original não roda daqui.
Descartado: copiar o motor inteiro para o núcleo e rodar, por causa do acoplamento a `lutas`, do estilo fixo no código, de dependências do Windows e do peso.

### D-018 · 2026-12-01 · Análise completa das referências de edição e carrossel
Motivo: o dono pediu a análise de legenda, enquadramento, efeito visual, filtro e tratamento, feita por mim com as ferramentas disponíveis.
Feito: o vídeo inteiro da REF-F e os 7 slides da REF-E foram obtidos pela página pública de incorporação do Instagram, sem login, medidos (cortes, cor, loudness) e analisados quadro a quadro. Os arquivos ficaram fora do repositório por serem de terceiros. Resultado em `projeto/design/referencias-edicao.md`. Resolve a P-35.
Achados principais: abertura pela frase-tese, 4 flashes nas mudanças de seção, legenda em dois modos (corrida pequena e 2 frases de impacto em branco e vermelho sobre o corpo), duas câmeras, imagem escura e fria com pele quente, −14,2 LUFS com faixa de 2 LU; carrossel de recap em 3:4 com 7 slides.

### D-019 · 2026-12-01 · Modelo de edição atual e templates de reel e carrossel salvos
Pedido do dono: "o modelo é esse novo; o do vídeo e o do carrossel são templates para deixar salvos".
Decisão: o modelo de legenda atual é o da nova referência (corrida pequena + no máximo 2 frases de impacto em branco e vermelho, sobre o corpo). O vermelho gigante acima da cabeça vira **modelo anterior**, mantido como alternativa. A estrutura do Reel e a do carrossel de 7 slides ficam salvas como templates em `nucleo/templates/` (estrutura, sem conteúdo de terceiros), com os valores da igreja em `projeto/templates/` e `projeto/estilo.json`.
Resolve: P-33. Reduz o peso de P-32 (máscara de pessoa deixa de ser requisito).
Cuidado: os valores vêm de **uma** referência, medidos e marcados com `fonte: "referencia"`; são ponto de partida, não regra.

### D-020 · 2026-12-01 · Fontes de material bruto registradas; central só lê o Drive
Motivo: o dono apontou três pastas do Drive como acervo e pediu o mapa de onde achar imagens e vídeos.
Decisão: três fontes (`cultos-2026`, `videos-avulsos`, `fotos-avulsas`) registradas em `dados/indice/fontes.json`; o repositório guarda só o índice; a central só lê; identificação por id do Drive; normalização por mapa e não por renomeação.
Limite: o conector devolve muito texto por arquivo, então só 4 de 29 pastas do acervo dos cultos foram medidas; o resto exige o indexador local da Fase 2 (P-38).
Resolve: P-09 (acesso ao Drive).

### D-021 · 2026-12-01 · Índice completo do Drive por Apps Script na conta do dono
Pedido do dono: seguir "pelo caminho mais fácil e econômico".
Decisão: em vez de paginar 25 pastas pelo conector (caro) ou configurar `rclone` (instalação e OAuth), usar um script de Google Apps Script que roda na conta do dono, sem instalar nada, e entrega um resumo pequeno e uma lista completa. É somente leitura do acervo; cria só dois arquivos novos no Drive do dono.
Consequência: o indexador da Fase 2 passa a ser o `rclone` ou este script, o que for mais simples na época; o formato de saída é o mesmo.

### D-022 · 2026-12-01 · Nenhuma arte sai sem confronto com o modelo de referência e declaração de imagem
Pedido do dono: os modelos devem ser confrontados com o nosso modelo de referência, e deve-se verificar se a arte usa imagens, sempre antes do output.
Fato que motivou: o lote 1 foi entregue sem o confronto. Comparado com as referências, faltavam selo e endereço em todas as peças; a família V estava sem foto, alinhada à esquerda e em outra fonte; a família C não existia; o carrossel não usava foto.
Decisão: (1) toda spec declara `imagem` (uso, origem, pessoas, autorização); (2) `nucleo/render/confrontar.py` lê `projeto/design/confronto.json` e reprova arte sem selo, endereço, slots da família ou declaração de imagem, e avisa quando há foto com autorização pendente; (3) antes de entregar, gera-se folha referência × saída e a divergência é registrada.
Provisório: selo recortado da referência (P-19) e endereço lido nas referências (P-20); fotos próprias da referência C (mão, plateia de costas), sem rosto, só para uso interno até P-21/P-13.
Divergências conhecidas e aceitas: fonte serifada (Playfair/Archivo Narrow bloqueadas), horário gigante da família F sólido em vez de vazado, carrossel sem fotos.
Custo do Drive: o conector devolve o arquivo em base64 no contexto; foto do acervo só entra por indexador local (P-38).

### D-023 · 2026-12-03 · Quinta da Vitória: 17 variações com fotos reais, como prova interna para os pastores
Pedido do dono: usar as 16 fotos do culto de quinta (REF-G) para criar diversas variações da arte de quinta, para enviar à aprovação dos pastores.
Decisão: famílias V (8), C (4), D (2) e F (3), em feed 4:5; stories 9:16 de V1, V3, D1 e F1. Texto por código, sem imagem gerada por IA, custo zero. Gerador: `projeto/ferramentas/arte_quinta_vitoria.py`; specs em `projeto/pecas/qv-*.json`; saída em `saidas/quinta-vitoria/` (fora do git).
Fotos de menor ficam de fora (RS-03): 01, 06 e 08. Fundo das famílias D e F escurecido e desfocado para o título não brigar com rosto e mão.
Divergência aceita: `confrontar.py` reprova 13 das 17 artes por "pessoa identificável"; a marca `prova_interna` (faixa vermelha) vale para a aprovação pelos pastores, **não para publicar**. Só V3, D1 e F1 (foto de costas, sem rosto) passam no confronto.
Pendente: autorização de imagem (P-21/P-13) antes de publicar qualquer arte com rosto; versículo da arte não incluído (exige conferência na Bíblia).

### D-024 · 2026-12-03 · Quinta da Vitória em carrossel de 2 slides, a partir do padrão de um post de referência
Pedido do dono: as variações precisam partir dos dois posts sequenciais do link enviado (carrossel de 2 slides do perfil de referência).
Decisão: 6 carrosséis (capa + colagem), 4:5, paletas petróleo, vinho, violeta e ouro, com fotos REF-G. Parte-se do **padrão** (REF-H em `projeto/design/referencias.md`), nunca do conteúdo: texto, selo, endereço e fotos são nossos. Fontes novas, ambas OFL e guardadas em `referencia/minha-empresa/motor-igreja/fontes/`: Gloock (título) e Outfit (apoio e horário). Texto por código, sem imagem gerada por IA, custo zero.
Regra de capa: só foto **sem rosto sob o título** (costas ou palco); os rostos ficam na colagem do slide 2. Fotos de menores (01, 06, 08) fora (RS-03).
Provisório: o `confrontar.py` não conhece a família "F+K" de carrossel; a conferência foi visual. Autorização de imagem (P-21/P-13) segue pendente: 5 dos 6 carrosséis levam a faixa de prova interna.

### D-025 · 2026-12-03 · Culto Kids com as crianças, a pedido do social media
Pedido do dono (social media): fazer a arte do Culto Kids com as 2 fotos enviadas, com crianças, por ele ter a autorização.
Decisão: 4 artes de feed (KK1 e KK2 em V, KK3 e KK4 em C), 2 carrosséis no padrão da REF-H (KC1 e KC2) e 1 story do KK1. Texto por código, sem IA. As fotos das crianças ficam **só em `saidas/culto-kids-referencia/` (fora do git)**; o repositório guarda código e specs. O gerador corrige a rotação do iPhone (EXIF) uma vez, ao salvar as fotos.
Autorização: declarada pelo social media; as specs registram "termo dos responsáveis a anexar" (RS-03). Sem faixa de prova interna por esse motivo, mas o termo ainda precisa existir antes de publicar.
Assunção a confirmar: Culto Kids na **quinta, 19h30**, junto do culto (`DIA`/`HORA` em `arte_kids.py`). Nome "Culto Kids" também a confirmar.
Capa de carrossel com rosto: título desce (topo 650, escala 0,8) e o "19H30" gigante é dispensado, para não cobrir o rosto.

### D-026 · 2026-12-03 · Culto Kids vira o slide 2 do carrossel oficial; paleta sempre azul
Pedido do dono: (1) o Culto Kids deve ser um card com foto na **segunda imagem do carrossel oficial** (o da Quinta da Vitória); (2) a paleta de referência, medida no print do perfil, vale como **regra**: sempre esse tom de azul, com variação de outras cores.
Decisão: 6 carrosséis `kv1` a `kv6`. Slide 1 = capa Quinta da Vitória (foto sem rosto sob o título, duotone azul, "da" e subtítulo na cor de acento). Slide 2 = card Culto Kids com as fotos das crianças, em 3 layouts (A colagem, B foto grande, C título no topo). Regra de paleta gravada em `projeto/design/paletas.md`. Gerador: `projeto/ferramentas/arte_carrossel_kids.py`; fotos das crianças continuam fora do git.
Consequência: a colagem de louvor deixa de ser o slide 2; as artes avulsas KK1 a KK4 e os carrosséis em vinho, violeta, ouro, vermelho e amarelo ficam superados.
Assunção a confirmar: Culto Kids na quinta, 19h30, junto do culto. Termo dos responsáveis a anexar (RS-03). Autorização de imagem das fotos de culto na capa segue pendente (P-21/P-13): capas com rosto levam a faixa de prova interna.

### D-027 · 2026-12-03 · Correção de D-026: culto normal e Culto Kids UNIDOS no mesmo carrossel e no mesmo card
Pedido do dono: o D-026 não foi entendido; "é para unir o culto normal com o kids no mesmo carrossel".
Leitura anterior (errada): slide 2 só com o Kids. Leitura certa, igual ao slide 2 do post de referência: **o card do slide 2 mistura fotos do culto dos adultos e das crianças** e a capa já avisa do Kids.
Decisão: carrosséis `ku1` a `ku6`. Capa: Quinta da Vitória + pílula "E também Culto Kids". Slide 2, três layouts: U1 (fotos do culto grande e média, criança pequena sobreposta, texto "E também para as crianças, Culto Kids"), U2 (culto em cima, Kids embaixo, título "Culto Kids" à direita) e U3 (duas altas lado a lado, com etiquetas "Culto" e "Culto Kids", título "Culto + Kids"). Paleta sempre azul (D-026 segue valendo). Os `kv1` a `kv6` ficam superados.
Faixa de prova interna em todos os slides 2, porque cada card mistura fotos de adultos (autorização P-21/P-13 pendente) e de crianças (autorização declarada, termo a anexar). Dia e horário do Kids seguem como assunção (quinta, 19h30).

### D-028 · 2026-12-03 · Capa do carrossel unido replica tom, fonte e letra da capa de referência
Pedido do dono: "utilizar mesmo tom de cor, fonte e letra" da capa do post de referência (Culto da Família).
Decisão: a capa `ku1` a `ku6` passa a seguir a referência: título em serifa de alto contraste **Prata** (QUINTA / "da" miúdo / VITÓRIA, creme #EDECE1), "quinta-feira" e endereço em **Poppins**, horário "19H30" gigante em Poppins Light, escuro, translúcido e cortado nas bordas; fundo duotone quase preto-azulado (#02040F) com feixe de luz petróleo à esquerda e cunha clara à direita embaixo. Pílula "E também Culto Kids" mantém a cor de acento. Fontes OFL (Prata, Poppins) em `referencia/minha-empresa/motor-igreja/fontes/`; Gloock e Outfit ficam superadas para este carrossel. Texto por código, sem IA. É aproximação visual do padrão (cor, fonte, hierarquia), não cópia do conteúdo.
Pendências iguais às de D-027: autorização de imagem (P-21/P-13), termo dos responsáveis (RS-03), dia e horário do Kids.

### D-029 · 2026-12-03 · Fotos com tratamento, enquadramento e escolha crítica; amostragem de 10 carrosséis
Pedido do dono: as imagens precisam de tratamento, enquadramento, escolha crítica e 10 variações com imagens diferentes, como amostragem para aprovação.
Escolha crítica: das 16 fotos de culto, 10 entram (03, 04, 05, 07, 09, 10, 13, 14, 15, 16); saem 01, 06 e 08 (menores, RS-03), 12 (tom de dor, não combina com celebração) e 02 e 11 (cartaz com texto atrás do rosto, sem recorte possível). Crianças: as duas fotos do Culto Kids, em recortes diferentes.
Enquadramento: recorte por foto (`CAIXA`) que tira cartaz cortado, teto, parede vazia e sobra; foco por moldura de cada layout. Tratamento (`projeto/ferramentas/tratar_foto.py`): níveis, abre sombras, roxo e azul-royal de palco puxados para o azul da marca, pele preservada, curva em S, vinheta, nitidez. Código determinístico, sem IA generativa, custo zero.
Capa: foto aparece (duotone 0,7, sombra suave atrás do título) em vez de ficar escura demais; "19H30" mostra parte do "1".
Entrega: `projeto/ferramentas/arte_amostragem_unido.py` gera `uv01` a `uv10` (capa + card único) em `saidas/amostragem-10/`; specs em `projeto/pecas/uv*.json`; fotos de pessoas e imagens geradas ficam fora do git. Os `ku1` a `ku6` ficam superados.
Pendências iguais às de D-027 (P-21/P-13, RS-03, dia e hora do Kids). Todas as 10 levam faixa de prova interna.

### D-030 · 2026-12-03 · Fotos 01, 02 e 03 enviadas pelo dono entram; segunda amostragem de 10 carrosséis (uw01 a uw10)
Pedido do dono: "use essas imagens" (menina ajoelhada de costas, mulher de vinho em adoração, mulher de punho erguido).
Mudança em relação ao D-029: a 01 entra (a criança está de costas, sem rosto visível; termo dos responsáveis ainda a anexar, RS-03) e a 02 entra. A 02 e a 03 têm cartaz com texto atrás da pessoa: retoque por código (`abafar` em `tratar_foto.py`) borra e escurece só a região do cartaz. O tratamento de cor passou a baixar também vermelho berrante (cadeiras, luz), mantendo pele e roupa.
Entrega: `uw01` a `uw10` em `saidas/amostragem-10b/`, cada uma com pelo menos uma das três fotos (01 e 03 também em capa). Script `arte_amostragem_unido.py` (lista `VARS_B`). As `uv01` a `uv10` ficam como primeira amostragem. Descartadas continuam: 06 e 08 (menores com rosto), 12 (tom de dor), 11 (cartaz atrás do rosto).
Pendências iguais às de D-027 e D-029; todas as 10 levam faixa de prova interna.

### D-031 · 2026-12-03 · Fotos podem usar a cor original; amostragem uc01 a uc10
Pedido do dono: "as imagens, você pode utilizar a cor original".
Decisão: o tratamento de foto ganha o modo `original=True` em `tratar_foto.py` (padrão do script de amostragem): mantém a cor da foto e só aplica níveis, sombras abertas, contraste leve, vinheta e nitidez, sem tom azul e sem corte de saturação. Na capa o duotone cai a zero (foto em cor, escurecida só o bastante para o título ler: teto de luminância 0,27 e sombra suave atrás do texto). Fundo do card, feixe e cunha de luz, texto, pílula e tipografia seguem na paleta azul (D-026 vale para o design, não para a foto). Recorte, retoque do cartaz e escolha das fotos iguais a D-030.
Entrega: `uc01` a `uc10` em `saidas/amostragem-10c/` (`COR=marca` no ambiente regenera a versão azul `uw`). A `uw01` a `uw10` e a `uv01` a `uv10` ficam como versões anteriores.
Pendências iguais às de D-030 (P-21/P-13, RS-03 inclusive da menina de costas, dia e hora do Kids).

### D-032 · 2026-12-03 · Capa na linha da referência oficial, cartão em cor original; menina ajoelhada passa para o Kids
Pedido do dono: (1) "a primeira imagem é a de referência da Nazareno oficial": a capa (slide 1) volta a seguir a capa de referência, com foto em tom azul escuro (duotone 0,9, luz à esquerda e à direita, título em Prata, horário gigante); a cor original (D-031) vale para as fotos do **card**. (2) A menina ajoelhada (REF-G 01) é do Kids: sai das capas e dos quadros do culto e entra só no quadro do Kids, no lugar das outras fotos de criança em 4 das 10 opções.
Entrega: `ud01` a `ud10` em `saidas/amostragem-10d/` (`VARS_B` em `arte_amostragem_unido.py`; `COR=marca` ainda gera a versão toda azul). `uc` e `uw` ficam como versões anteriores.
Dúvida registrada: o dono falou em "a primeira imagem" sem anexar arquivo; a leitura adotada foi "a capa é a da referência oficial". Pendências iguais às de D-031 (P-21/P-13, RS-03 incluindo a menina, dia e hora do Kids).

### D-033 · 2026-12-03 · Enquadramento automático de pessoas nas molduras, com portão
Pedido do dono: certificar o enquadramento das pessoas no quadro do template, relacionar com as referências e ter autonomia para ajustar fotos e ângulos dentro do template.
Decisão: motor de enquadramento por código (`projeto/ferramentas/enquadrar.py`) sobre um mapa de pessoas de cada foto (rostos YuNet + silhueta U²-Net, `detectar_pessoas.py`). Para cada moldura, o motor escolhe sozinho a foto, o ângulo (endireita só com linhas concordantes em mais de um ponto), o zoom e a posição. Regras e números medidos no slide 2 da referência oficial, em `projeto/design/enquadramento.md`. Portão `conferir`: rosto cortado, rosto coberto por moldura/etiqueta/texto, topo da pessoa cortado, rosto grande sob o título da capa. Se dá para verificar por código, não passa pelo modelo (princípio 8).
Resultado: `ue01` a `ue10` em `saidas/amostragem-10e/`, 10 de 10 aprovadas no portão; relatório `conferencia-enquadramento.json` e imagens de conferência. O motor deixou de fora as fotos 13 e 17, que cortariam rosto em qualquer moldura; capa ficou entre 10, 14, 15 e 16 (as únicas sem rosto grande sob o título). Foto 04 endireitada 2,5°.
Camada: o motor é genérico e candidato a `nucleo/render/`; fica em `projeto/ferramentas/` até variar em outro projeto (regra 2). Modelos fora do git. Pendências iguais às de D-032.

### D-034 · 2026-12-03 · Capa única: a foto de capa da opção 1 vale para todas
Pedido do dono: "todas as fotos de capa serão a da opção 1".
Decisão: `CAPA_FIXA = 15` em `arte_amostragem_enquadrada.py` (a mulher de costas apontando, no recorte escolhido pelo motor em D-033). Muda só a cor de acento entre as opções. Os cards ficam travados exatamente como apresentados em D-033 (`PLANO_APRESENTADO`); `principal(travar=False)` devolve a escolha ao motor. Portão de enquadramento: 10 de 10 aprovadas. Capa sem rosto, por isso sem faixa de prova interna no slide 1; os cards seguem com a faixa (P-21/P-13, RS-03).

### D-035 · 2026-12-03 · Central de conteúdo publicada para a liderança ver e dar parecer
Pedido do dono: mandar um link ao pastor para ele ver todas as publicações, "como se fosse uma central de conteúdo", conforme o plano do projeto.
Decisão: página hospedada e só de leitura das peças `ue01` a `ue10` (capa + card culto e Kids), com a fila por estado (10 em `produzida`, nenhuma `aprovada` ou `publicada`), as pendências abertas, o portão automático de cada peça e a galeria em tela cheia. A liderança marca "Aprovo" ou "Pedir ajuste" por opção, com comentário, e confirma o horário do Kids. Cada parecer é gravado no banco da página por pessoa (`pareceres/<id>`); quando a página não consegue gravar, o botão "Copiar meu parecer" gera o texto para colar na conversa.
Limites: isto é uma vista de aprovação, não a central local do roteiro (`docs/ARQUITETURA.md`), que segue como fonte do estado. O parecer da página não altera o estado da peça: quem registra a Aprovação (entidade em `docs/ENTIDADES.md`) é um humano na central. O portão editorial continua sem aprovador definido (`projeto/aprovadores.json` vazio). Publicação no Instagram segue ato humano.
Privacidade: a página mostra rostos de adultos e de crianças e é prova interna. O link nasce privado; só quem o dono compartilhar abre. As imagens da página são cópias em JPEG fora do git (regra 6). Pendências iguais às de D-031 e D-032 (P-21/P-13, RS-03, dia e hora do Kids).

### D-036 · 2026-12-09 · Banner 16:9 de evento especial com fotos de 4 jovens; fundo por código enquanto o Flow não conecta
Pedido do dono: banner do zero "usando o MCP Flow", em paisagem 16:9, para evento especial, com 3 fotos enviadas (rapaz de camiseta verde, casal de camiseta JNI, selfie).
Decisão: o Flow segue **não conectado** (P-27); por escolha do dono, o banner começa já com **fundo azul feito por código** (D-026) e as fotos reais compostas por código. O Flow, quando conectado, entra só para a placa de fundo, sem texto e sem rosto: pessoa real nunca é gerada nem alterada por IA (RS-07). Família K (colagem em camadas, três molduras) em 1920×1080. Gerador: `projeto/ferramentas/arte_banner_evento.py`. Fotos só em `saidas/banner-evento-referencia/` (fora do git).
Autorização: declarada pelo dono para as quatro pessoas em destaque (RS-02); termo a anexar antes de publicar. Menor: o bebê da foto 1 **fica fora do recorte** (RS-03), junto com o rapaz que o segura, que não está entre os autorizados; o recorte encosta no rosto do rapaz da frente por isso, e a borda direita leva uma sombra leve para apagar o resto do vizinho. Idade do casal da foto 2: o dono confirma que são maiores ou que os responsáveis autorizaram.
Pendente: textos do evento (nome, data, horário, local, chamada), que o dono manda no chat; até lá a prova sai com campos marcados entre colchetes e não pode ser publicada.
Atualização (mesmo dia): textos recebidos. Churrasco especial de aniversário (três aniversariantes, nomes informados pelo dono), sexta 11/12, 19h30, R$ 25 por pessoa, queimado e futebol. Casal da foto 2 fica junto (rapaz de azul à direita da moça); camiseta verde e selfie, cada um na sua moldura. Bloco de texto centrado na altura; gerador passou a reprovar texto que estoura a coluna (antes cortava a terceira linha do apoio sem avisar). **Chave PIX fora da arte e fora do git**: é e-mail pessoal, e RS-06 proíbe contato na peça; vai na legenda ou na mensagem, ou entra na arte só por decisão do dono. Endereço pendente: o portão reprova até ele chegar.

### D-037 · 2026-12-18 · Capa A4 do roteiro da Cantata de Natal, com selo provisório tirado da arte de Natal
Pedido do dono: capa do roteiro impresso da cantata de Natal, em A4, azul, com o logo da igreja centralizado e o título "Cantata de Natal". Referência: a arte "Culto de Natal" (story) enviada por ele (céu noturno, serifa de alto contraste, "T" em ouro).
Ajuste do dono (mesmo dia): título em uma linha só, "Cantata de Natal", centralizado, com maiúsculas e minúsculas como ele escreveu.
Decisão: gerador `projeto/ferramentas/capa_cantata_natal.py`, spec `projeto/pecas/capa-cantata-natal-2026.json`, saída PNG + PDF A4 a 300 dpi (2480×3508) em `saidas/cantata-natal/` (fora do git). Fundo por código, sem IA. Título em Prata, a mesma serifa já usada (D-028).
Selo: o logo oficial segue ausente (P-19). Por escolha do dono, o selo foi **recortado da arte de Natal** (~184 px) e redesenhado em escala por código: o traço creme vira máscara por luminância, ampliada e limiarizada; o anel externo, que é um círculo geométrico, é redesenhado por código. Nada é gerado por IA. A capa é **prova**: para impressão final, trocar pelo arquivo oficial (P-19) e gerar de novo.
Teste do dono (mesmo dia): o selo redondo deu lugar ao **logo horizontal** ("Igreja do Nazareno · Central da Tijuca", com chama e livro), recortado do topo da arte de Ação Social que ele enviou (~444 px de largura). É branco sobre azul chapado, então sai limpo pela menor das três cores, ampliado 3,3× e limiarizado. Largura na capa: 12,5 cm, em creme. Continua provisório: o arquivo oficial (P-19) é o que vai para a gráfica. A spec guarda os dois caminhos (`logo` e `selo`); sem `logo`, volta o selo.
Teste de cor (mesmo dia): título "Cantata de Natal" em **bege `#E3CFA6`** (campo `paleta.titulo`); o logo continua em creme. Contraste do título: 10,5:1.
