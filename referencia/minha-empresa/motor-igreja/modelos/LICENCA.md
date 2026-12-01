# Modelos usados pelo motor `igreja`

| Arquivo | Para quê | Origem | Licença |
| --- | --- | --- | --- |
| `yunet.onnx` (233 KB) | detectar rosto e medir o tom da pele (analisar.py, verificar.js IG12) | opencv_zoo, `face_detection_yunet_2023mar.onnx` (copiado de `clientes/romulo-sedano/investigacoes/modelos`, mesma origem) | MIT segundo o repositório opencv_zoo (`models/face_detection_yunet/LICENSE`); **não reconferido nesta sessão** (a busca de 2026-10-26 falhou por conexão) |

## rnnoise (`arnndn`): NÃO usado

Procurei em `GregorR/rnnoise-models` (cinco modelos de 2018). O repositório não traz arquivo LICENSE; o README só diz que "nenhum trabalho ali é criativo e portanto não está sujeito a direitos autorais". Isso não é licença declarada, então nenhum `.rnnn` foi baixado. A redução de ruído da voz usa `afftdn` (com o piso medido por take) + `anlmdn`. Se um modelo com licença declarada aparecer, basta colocar o `.rnnn` aqui e registrar a licença nesta tabela: o `compor.js` passa a usar `arnndn` sozinho.
