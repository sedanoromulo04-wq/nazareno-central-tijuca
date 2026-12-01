# Proveniência

Cópia **de leitura** do motor de vídeo da igreja que existia no repositório `minha-empresa`. Não é código da central: é a referência a partir da qual o núcleo será desenhado (`docs/MOTOR-VIDEO.md`). Nada daqui roda sozinho neste repositório.

| Item | Valor |
| --- | --- |
| Repositório de origem | `sedanoromulo04-wq/minha-empresa` |
| Branch | `claude/notebook-2026-10-31` (a igreja **não** está na `master`) |
| Commit | `5d614f05cbaf7d581abbf36af36c42926b2e37ea` (31/10/2026) |
| Importado em | 2026-12-01 |

## O que foi trazido

| Pasta ou arquivo | Origem |
| --- | --- |
| `motor-igreja/` | `producao/video/igreja/` (sem `__pycache__`, sem o modelo binário `yunet.onnx` e sem cache) |
| `dependencias/lutas-compor.js`, `lutas-trilha.js` | `producao/video/lutas/`: o motor da igreja **estende** estes arquivos sem editá-los |
| `dependencias/corte-real-legenda.js` | `producao/video/scripts/`: legenda dinâmica palavra a palavra |
| `dependencias/verificar-video.js` | `scripts/`: verificação de arquivo (tabela de famílias) |
| `skill/editar-reel-igreja.SKILL.md` | `.claude/skills/editar-reel-igreja/SKILL.md`: a sequência do bruto ao Reel |
| `producao-video-igreja.md` | `clientes/igreja/producao-video.md`: configuração de mídia do projeto |
| `decisoes-legenda-2026-10-27.md` | trecho de `metodo/decisoes.md` com as decisões do dono sobre a legenda |
| `transcricao/` | `metodo/investigacoes/igreja-edicao/midia/`: folha de contato, transcrição com Whisper, índice e retranscrição de janelas |
| `referencias/` | `PADROES.md`, ficha e análise da referência `Dd_9u-KPEEY` (a da legenda branca e vermelha) |
| `peca-modelo-hoje-nao-da/` | specs, SRT e verificação da peça menor e mais limpa do lote 1 |

## O que ficou de fora de propósito

- Vídeos (`.mp4`), áudio e fotos do culto: peso no Drive.
- O modelo `yunet.onnx` (rosto): baixa-se de novo da fonte original, licença em `motor-igreja/modelos/LICENCA.md`.
- Coordenação de frentes, fila de itens, agentes e hooks da empresa: específicos de lá.
- Fotos de referência do Instagram de terceiros.

## Licenças

- Fontes **Anton** e **Archivo Black**: OFL, texto em `motor-igreja/fontes/`.
- O código é do próprio dono. Os pacotes que ele usa (ffmpeg, Whisper, OpenCV, PyTorch e outros) têm licenças próprias; conferir ao instalar.
