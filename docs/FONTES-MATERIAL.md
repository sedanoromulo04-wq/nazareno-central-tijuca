# Fontes de material bruto

Mapa do que existe no Google Drive e de onde procurar cada tipo de material. Camada: **projeto** (é o acervo da igreja); a regra de funcionamento é do núcleo (`ARQUITETURA.md`, seção 5). Levantamento de 2026-12-01, somente leitura, pelo conector do Drive. O registro máquina-legível está em `dados/indice/fontes.json`.

> **Alcance do levantamento.** Medi com exatidão as duas pastas planas e **4 das 29 pastas** de `FOTOS IGREJA 2026` (a raiz e os cultos de 19/11, 22/11 e 29/11). As outras 25 subpastas têm nome, id e data, mas **ainda sem contagem**. Ver a seção 7.

## 1. As três fontes

| Apelido | Pasta no Drive | Dono | Conteúdo | Estrutura |
| --- | --- | --- | --- | --- |
| `cultos-2026` | **FOTOS IGREJA 2026** | Conta da igreja | O acervo dos cultos de 2026: fotos e vídeos por culto, mais arquivos soltos | 29 subpastas, uma por culto ou evento |
| `videos-avulsos` | **VÍDEOS** | O dono do projeto | 67 vídeos (41 MOV e 26 MP4), 1,45 GB | Plana, sem subpastas |
| `fotos-avulsas` | **FOTOS** | O dono do projeto | 67 imagens (37 JPG e 30 HEIC), 54 MB | Plana, sem subpastas |

As duas pastas avulsas foram criadas em 28/11/2026, pelo dono. O acervo dos cultos é da conta da igreja e recebe envio de várias pessoas.

## 2. Onde procurar o quê

| Procuro | Vá em | Observação |
| --- | --- | --- |
| **Vídeo de um culto específico** | `cultos-2026` / pasta do culto | Principal fonte de corte de pregação e de louvor. Arquivos de iPhone (`IMG_nnnn.MOV`), de 20 a 880 MB cada |
| **Fotos de um culto específico** | `cultos-2026` / pasta do culto | Fotos de iPhone em HEIC (`IMG_nnnn.HEIC`) |
| **Vídeo da quinta de 04/06/2026** | Raiz de `cultos-2026` | 8 vídeos de Android (`20260604_hhmmss.mp4`), um com 706 MB; mais 15 fotos do mesmo dia |
| **Vídeos de apoio ou b-roll** | `videos-avulsos` | Conteúdo ainda **não classificado**; ver seção 5 |
| **Fotos de apoio, ambiente, detalhe** | `fotos-avulsas` | 30 originais HEIC e 37 JPG de baixa resolução; ver seção 5 |
| **Reel já editado por terceiro** | Raiz de `cultos-2026` | `Reel - Nenhuma bet (pregação culto 19-11) - PRÉVIA 720p.mp4`: **não é material bruto**, é uma peça pronta; serve de comparação |
| **Música** | Raiz de `cultos-2026` | `02 Meu alvo.mp3`: música de terceiros, **sem direito confirmado**; não usar (RS-05) |

## 3. Os cultos mapeados (`cultos-2026`)

Datas lidas dos nomes das pastas. O ano foi assumido como 2026 quando o nome não traz ano. Dia da semana e tipo foram calculados; **a confirmar com o dono**.

### Medidos

| Pasta | Data | Dia | Vídeos | Fotos | Tamanho |
| --- | --- | --- | --- | --- | --- |
| Culto 19.11.26 | 19/11 | quinta | 26 | 5 | 4,8 GB |
| Culto 22.11.2026 | 22/11 | domingo | 20 | 6 | 1,6 GB |
| Culto 29.11.2026 | 29/11 | domingo | 13 | 17 | 1,5 GB |
| Raiz (arquivos soltos de 04/06 e outros) | n/a | n/a | 8 | 15 | 2,6 GB |

Cuidado: os vídeos de 19/11 incluem **duas duplicatas** (`IMG_6450.MOV` e `IMG_6452.MOV`, enviados duas vezes).

### Ainda sem contagem (25 pastas)

| Quando | Pasta | Dia | Tipo sugerido |
| --- | --- | --- | --- |
| 04 ou 07/06 | Culto quinta - 07/06 | datas em conflito (ver abaixo) | quinta, a confirmar |
| 21/06 | Culto 21.06.26 | domingo | domingo |
| 28/06 | Culto 28.06; EBD 28.06 | domingo | domingo; EBD |
| 05/07 | Culto 05.07 | domingo | domingo |
| 12/07 | Culto 12.07 | domingo | domingo |
| 16/07 | Culto 16.07 | quinta | quinta |
| 19/07 | Culto 19.07; Imago Dei | domingo | domingo; Imago Dei talvez seja o mesmo evento |
| 27/07 | Culto jovem 27/7 | segunda | especial |
| 02/08 | Culto 02.08.2026 | domingo | domingo |
| 09/08 | Culto 09.08.2026; CULTO DOS PAIS 09.08.26 | domingo | domingo; Culto dos Pais |
| 13/08 | CULTO 13.08 QUINTA | quinta | quinta |
| 16/08 | Culto 16/8 Niver Pr Judson | domingo | especial |
| 18/10 | CULTO 18/10 | domingo | domingo |
| 25/10 | Culto 25.10.26 | domingo | domingo (o lote 1 do `minha-empresa` saiu deste culto) |
| 08/11 | Culto 08.11.2026; CULTO 08.11.26 | domingo | duas pastas para o mesmo dia |
| 12/11 | Culto 12.11.2026 | quinta | quinta |
| 15/11 | CULTO 15.11.26 | domingo | domingo |
| sem data | EBF; 1- Alegria 2026; CONGRESSO DE MULHERES 2026; TATAME 13 ANOS | n/a | especiais |

Padrões visíveis: não há pasta entre 16/08 e 18/10; há 3 pares de pastas do mesmo dia (08/11, 09/08 e 28/06); os nomes misturam formatos (`dd.mm.aaaa`, `dd.mm.aa`, `dd/mm` e sem ano).

## 4. Quem envia

Há cinco contas que enviam material (a do dono, a da igreja e três pessoas). Em 4 pastas de culto, o conector mostra que o dono **não tem permissão de edição**. Isso é bom: a central só lê e **nunca altera o Drive**. Os endereços de e-mail não são guardados no repositório.

Consequência para a autorização de imagem (P-13): quem envia não é necessariamente quem tem autoridade sobre as pessoas fotografadas.

## 5. Qualidade e uso provável

Leitura pelo tamanho e pelo nome do arquivo. **Não abri nem vi o conteúdo**; é hipótese até a triagem visual (Fase 2).

| Tipo de arquivo | Quantidade vista | Leitura |
| --- | --- | --- |
| `IMG_nnnn.MOV` e `.HEIC` (iPhone) | maioria nos cultos | Originais de câmera: **melhor qualidade**; base para corte e foto |
| `AAAAMMDD_HHMMSS.mp4` e `.jpg` (Android) | 23 | Originais de câmera Android, do culto de 04/06 |
| UUID `.jpg` (36 em FOTOS) | 36 | Mediana de 0,24 MB: provável cópia comprimida de mensageiro ou rede social; **evitar como base** para arte |
| UUID `.mp4` (21 em VÍDEOS) | 21 | Provável baixado de aplicativo; **verificar qualidade e origem** |
| Prévia 720p | 1 | Saída de edição; não é bruto |

## 6. Regras de uso do acervo

1. **O Drive é a fonte; a central só lê.** Nunca mover, renomear nem apagar arquivo do Drive por automação.
2. **O repositório guarda só o índice** (`dados/indice/`): ids, títulos, tamanhos, datas, tipo. Mídia fica no Drive e em cópia local (`dados/local/`, fora do git).
3. **Identificar sempre pelo id do Drive**, nunca pelo nome: há nomes repetidos e pastas do mesmo dia.
4. **Normalização por mapa, não por renomeação.** Cada pasta recebe um `evento_id` (`culto-AAAA-MM-DD`, ver `ENTIDADES.md`) em `dados/indice/fontes.json`; o nome original é preservado. Para o futuro, o nome recomendado das pastas novas é `AAAA-MM-DD-<quinta|domingo|especial>-<descrição>`.
5. **Material com `autorizacao_imagem` pendente não vira peça** (`ENTIDADES.md`). Todo o acervo começa como `pendente`.
6. **Música e prévias ficam fora da produção**: o MP3 e a prévia de reel não entram como material.
7. **Duplicatas** (mesmo título e mesmo tamanho) são sinalizadas no índice; o uso é da cópia mais antiga.
8. **Arquivos que não são mídia** (um PDF de comprovante na raiz) não são lidos nem indexados.

## 7. Como completar o índice

O conector do Drive devolve cerca de 700 caracteres por arquivo, sem filtro de campos. Estimativa do que resta: umas 20 mil a 25 mil unidades de contexto por pasta, de 25 pastas. É caro por esse caminho.

| Opção | Custo | Vantagem |
| --- | --- | --- |
| **A. Script local no computador do dono** (Drive para computador ou `rclone lsjson`) | Quase nenhum | Completo, repetível, com tamanho e data; vira o **indexador da Fase 2** |
| B. Delegar a vários agentes pelo conector | Alto em contexto | Sem instalar nada |
| C. Medir só as pastas que forem usadas | Baixo | Ritmo da produção; o índice cresce por demanda |

**Caminho escolhido (D-021): o mais barato.** Um script de Google Apps Script, que roda **na conta do próprio dono**, sem instalar nada: `projeto/ferramentas/drive-indexador.gs`. Ele percorre as três pastas e grava dois arquivos novos no Drive (resumo pequeno e lista completa), sem mover, renomear, apagar nem ler conteúdo, e sem registrar e-mails. O Claude lê só o resumo (poucos milhares de unidades de contexto, em vez de centenas de milhares). A lista completa vira o índice de arquivos.

Passo a passo para o dono: abrir `script.google.com`, colar o arquivo, executar a função `indexar`, autorizar, e avisar.

Antes do script: opção **C** (medir por demanda). O próximo culto a medir é o de 25/10 (já trabalhado no `minha-empresa`) e o de 12/11.

## 8. Triagem visual (próxima etapa)

Antes de usar qualquer arquivo, cada culto passa por:
1. **Folha de contato** (um quadro por vídeo, miniaturas por foto), gerada localmente.
2. **Ficha por arquivo:** momento do culto (louvor, pregação, ministração, bastidor), pessoas em destaque, menores visíveis, risco de imagem, melhor trecho.
3. **Transcrição** dos vídeos com fala (Whisper), para a seleção de trechos.

O motor de referência (`referencia/minha-empresa/`) já tem a folha de contato (`folha.py`) e a transcrição (`transcricao/`), e o `minha-empresa` guardou fichas do culto de 25/10.
