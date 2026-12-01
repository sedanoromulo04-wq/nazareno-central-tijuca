# Integrações: o que entra, o que fica de fora

Pergunta do dono: **o que realmente integrar e o que seria sobrecarga?** Critério: integra-se o que remove trabalho humano **recorrente** ou garante a segurança e a verificação; o resto espera por necessidade comprovada.

## 1. Tabela de decisão

| Ferramenta | Decisão | Quando | Motivo |
| --- | --- | --- | --- |
| **ffmpeg nativo** | Integrar | Fase 3 | Corte, legenda queimada, áudio e imagem; local, rápido, sem custo |
| **Whisper (local)** | Integrar | Fase 3 | Transcrição com tempo por palavra: base da legenda e da seleção de trechos |
| **Spec JSON + validador** | Integrar | Fase 1 | Habilita edição e re-render; verificável por código |
| **Servidor local + interface web** | Integrar | Fase 4 | Poder de edição do dono; elimina dependências frágeis |
| **Geração de imagem via Artlist (MCP)** | Integrar, com trava | Fase 5 (conexão já feita em 2026-12-01) | Geração e edição de imagem, com o modelo GPT Image 2.6 disponível no catálogo; custo em créditos, aprovação por geração |
| **API da OpenAI direta** | Reserva | Só se o Artlist falhar | Provedor alternativo atrás da mesma interface |
| **Índice do Drive** | Integrar | Fase 2 | Material pesado fica lá; a central só indexa |
| **Recorte de pessoa por máscara** | Depois | Se necessário | Para legenda acima da cabeça; custo alto de engenharia |
| **Remotion** | Depois, se necessário | Verificar licença | Licença gratuita só para pessoa física, até 3 pessoas ou sem fins lucrativos; alguns tipos de organização exigem permissão escrita |
| **Editor de linha do tempo completo** | Não | n/a | Sobrecarga; edição por parâmetros cobre o requisito |
| **ffmpeg.wasm (no navegador)** | Não | n/a | ~31 MB, cabeçalhos especiais, mais lento; há computador local |
| **HeyGen e avatar de IA** | Não | n/a | Pessoa real e confiança importam; risco de imagem e voz |
| **Espelho em Notion** | Não | n/a | Fonte de fragilidade na Central anterior |
| **Artifact do claude.ai como painel** | Não | n/a | Idem |
| **Operário agendado no Windows** | Não | n/a | Idem; execução sob demanda |
| **Radar de tendências automático** | Não | n/a | Sem decisão que dele dependa agora |
| **Lentes de copy (F1 a F7)** | Não | n/a | Excessivo para o volume; voz e restrições bastam |
| **Coordenação de frentes** | Não | n/a | Específica de múltiplas sessões paralelas |

## 2. Geração de imagem

### 2.0 Provedor escolhido: Artlist (MCP)

Conectado na sessão em 2026-12-01. Verificado: o catálogo de imagem lista, entre outros, **GPT Image 2**, **GPT Image 2.5** e **GPT Image 2.6** (além de Flux, Nano Banana, Seedream, Ideogram, Recraft e outros). Isso resolve a dúvida sobre o "gpt 2.6": ele existe **como modelo do catálogo do Artlist**. Continua **não confirmado** na API direta da OpenAI.

| Item | Situação |
| --- | --- |
| Plano e saldo | Verificado na conexão: plano com créditos mensais e saldo disponível. Valores não são gravados no repositório |
| Capacidades | Texto para imagem; edição, recolorir e retoque de imagem enviada ou já gerada; várias imagens por chamada; kits de estilo; referências salvas |
| Custo | Cada geração tem cotação prévia (consulta de custo sem gerar). Gerações caras exigem confirmação explícita do usuário |
| Modelo | Escolhido por nome no catálogo e lido de configuração. Candidato inicial: GPT Image 2.6; alternativas a testar: Nano Banana, Seedream, Ideogram (texto em imagem) |
| Armazenamento | A saída fica no projeto do Artlist; baixa-se para o Drive/local quando aprovada. Nada de mídia no git |

Como entra no fluxo:

1. O Curador de mídia (agente) escreve o prompt a partir da pauta e de `projeto/estilo.json`.
2. **Cotação** do custo antes de gerar. O valor aparece ao aprovador.
3. **Aprovação humana** registrada na entidade Imagem gerada (`aprovada_por`).
4. Geração; o resultado volta como candidata, nunca direto na peça.
5. O humano escolhe a imagem; só então a spec ganha `origem: gerada`.
6. Edições seguintes (trocar cor, retoque) usam **edição da imagem anterior**, com prompt mínimo, sem regerar do zero.
7. Download da imagem aprovada para o armazenamento local e registro no ledger, com custo.

Um **kit de estilo** do Artlist pode carregar paleta e diretrizes visuais do projeto (cores da legenda, tom). É configuração de projeto, criada só depois que as referências do pastor existirem (P-10).

Limites por projeto (`restricoes.md`): sem pessoa real gerada por IA (RS-07); sem rosto de pastor ou membro; prompt sem dados pessoais.

Escopo: **somente imagem**. As mesmas conexões oferecem vídeo, música, voz e 3D, mas isso **não entra** na base. Música gerada, em particular, não substitui os louvores da igreja e não é decisão desta fase.

### 2.0.1 Fallback de provedor

| Ordem | Provedor | Situação |
| --- | --- | --- |
| 1 | Artlist (MCP) | Ativo; kit de estilo "Nazareno Tijuca" criado |
| 2 | Flow (MCP) | **Declarado, não conectado**: não existe no catálogo de conectores desta sessão (P-27) |
| 3 | API da OpenAI direta | Reserva futura, só se decidido |

Regras do fallback, valendo para qualquer provedor:

1. **Gatilhos:** erro do provedor, créditos insuficientes, serviço indisponível, modelo aposentado.
2. **Troca explícita, nunca silenciosa:** a central avisa o aprovador e registra a troca no ledger (`dados/geracoes.jsonl`, campo `provedor`).
3. **Mesmo portão:** cotação prévia e aprovação humana valem no fallback do mesmo jeito.
4. **A fonte da verdade do estilo é o repositório**, não o kit do provedor: `projeto/design/` (paletas, famílias, `prompts.md`). O kit do Artlist é um **espelho**. Como outro provedor não terá o kit, o prompt precisa carregar as regras por texto. Por isso os prompts em `prompts.md` são autossuficientes e repetem as proibições.
5. O fallback **não muda o resultado esperado**: fundo sem texto, sem rosto. Se o modelo do fallback não obedecer, o verificador reprova do mesmo jeito.

### 2.1 Fatos da pesquisa anterior (API direta da OpenAI)

Fatos verificados e não verificados (pesquisa da mesa):

| Afirmação | Situação |
| --- | --- |
| Existe o modelo `gpt-image-2` na Images API, para geração e edição | Confirmado |
| O id "gpt 2.6" citado pelo dono | **Não confirmado** na API da OpenAI. O nome aparece em ferramentas de terceiros (Higgsfield expõe `gpt_image_2_6`) |
| Aposentadoria do `gpt-image-2` em 10/02/2027 | Informação de agregador, **não confirmada** na fonte primária |
| Preço por imagem | Fontes de terceiros divergem (US$ 0,008 a US$ 0,053); consultar preço oficial antes de orçar |

Consequência de desenho: **provedor e modelo são configuração** (`projeto/capacidades.json`), nunca valor fixo no código. O núcleo fala com uma interface de "provedor de imagem" (cotar, gerar, editar, baixar); Artlist é a primeira implementação, a API da OpenAI seria outra. Antes da Fase 5: testar o modelo em uma imagem real, conferir o custo cotado e registrar o resultado.

Usos previstos (a confirmar com o dono): capa de peça, fundo, ilustração de parábola. Fotografia de pessoa real por IA fica **proibida** pelas restrições do projeto.

Travas (valem para qualquer provedor):

1. Credenciais só no ambiente do provedor ou em variável de ambiente; nunca no repositório.
2. Aprovação humana antes de cada geração.
3. Custo estimado e real registrados por peça.
4. Prompt sem dados pessoais.
5. Imagem gerada recebe marca de origem na spec (`origem: gerada`) para o portão de divulgação de IA.

## 3. Conectores disponíveis na sessão

O ambiente do Claude Code já expõe conectores (Google Drive, Canva, Higgsfield, Notion, Miro). Regra: **disponível não significa integrado**. Cada um só entra se resolver uma dor registrada. Em particular, a edição de vídeo da Higgsfield (editing room) é alternativa a avaliar contra o ffmpeg local, mas depende de serviço externo e créditos; não entra na base.

## 4. Publicação

A API oficial de publicação do Instagram existe, mas as páginas da Meta divergem no limite diário (de 50 a 100 posts por 24 horas). Para o volume da igreja isso não restringe. Decisão: **publicação é manual** na Fase 5; automatizar via API só depois de o fluxo estar estável e com aprovação explícita do dono.

## 5. Como uma integração nova é aceita

1. Descrever a dor recorrente que resolve.
2. Estimar custo (dinheiro, manutenção, risco de licença e privacidade).
3. Verificar licença e termos com fonte.
4. Prova pequena em uma peça real.
5. Registrar em `DECISOES.md`.
Sem os passos 1 a 3, a integração não entra.
