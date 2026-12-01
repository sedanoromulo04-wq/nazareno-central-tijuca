# Artes estáticas: método de design com IA

Camada de **núcleo**: vale para qualquer projeto. Nada aqui cita igreja, culto ou cliente. O visual de um projeto mora em `projeto/design/`.

Cobre posts de feed, stories e capas. O vídeo segue `ARQUITETURA.md`.

## 1. Princípio

**Explorar com IA, congelar em template, produzir por parâmetros.**

| Fase | Ferramenta | Resultado |
| --- | --- | --- |
| Exploração | Modelo de imagem (provedor configurado) | Muitas variações para o humano escolher |
| Congelamento | Humano + Claude Code | A variação vencedora vira **template** parametrizado |
| Produção semanal | Código (renderização de HTML) | Arte nova em segundos, só trocando campos |
| Fundos e tratamentos | Modelo de imagem, **sem texto** | Placas de fundo, texturas, ajuste de foto |

Por quê: modelo de imagem erra texto pequeno (horário, endereço, versículo) com baixa frequência, mas erra. Informação factual não pode depender de sorte. Por isso o texto das artes de produção é composto **por código** e conferido **por código**. O modelo de imagem entra onde é forte: atmosfera, textura, composição de fundo.

Isso aplica ao design o mesmo princípio do vídeo: a peça é um JSON, edita-se o campo e re-renderiza.

## 2. Spec da arte

```json
{
  "arte_id": "arte-AAAAMMDD-NNN",
  "evento_tipo": "<tipo definido em projeto/>",
  "formato": "feed_4x5 | story_9x16 | paisagem_16x9",
  "familia": "<familia definida em projeto/design/>",
  "paleta": "<paleta definida em projeto/design/>",
  "textos": {
    "kicker": "…", "titulo": "…", "apoio": "…",
    "horario": "…", "local": "…", "referencia": "…", "chamada": "…"
  },
  "imagens": [
    { "papel": "fundo|moldura_1|moldura_2", "origem": "drive|gerada", "ref": "…" }
  ],
  "hipotese": "…", "metrica": "…"
}
```

Os campos de texto são **slots**: cada família declara quais usa e o limite de caracteres de cada um.

## 3. O que o projeto declara (`projeto/design/`)

| Item | Conteúdo |
| --- | --- |
| Famílias | Anatomia de cada layout: slots, hierarquia, quando usar |
| Paletas | Cores nomeadas, com função (fundo, texto, destaque) |
| Tipografia | Papéis (display, título, apoio, rótulo) e fontes |
| Marca | Logo, versão clara e escura, área de respiro |
| Fotografia | Regras de tratamento e de uso |
| Prompts | Biblioteca de prompts para placas de fundo |
| Referências | Índice das referências aprovadas (arquivos no Drive) |

## 4. Matriz de variação

Variação = **família × paleta × formato × copy**. Convenção de nome: `<familia><n>-<paleta>`.

Regras para não virar bagunça:

1. Cada arte usa **uma** família e **uma** paleta.
2. Em uma semana, nunca repetir a mesma combinação família+paleta em peças seguidas do mesmo perfil.
3. Toda família existe nos três formatos antes de entrar em produção.
4. Uma família só é "aprovada" depois de passar nos verificadores com texto real em pelo menos dois formatos.

## 5. Verificadores (código)

| Verificador | Confere |
| --- | --- |
| Texto exato | Horário, local e referência conferem com o evento e a fonte oficial |
| Limite de slot | Nenhum texto passa do limite de caracteres da família |
| Contraste | Razão de contraste mínima entre texto e fundo (4,5:1 para texto pequeno; 3:1 para texto grande) |
| Zona segura | Texto fora das margens que o canal pode cortar |
| Proporção | Dimensão exata do formato |
| Imagem | Autorização confirmada para toda foto com pessoa identificável (`ENTIDADES.md`) |
| Origem | Imagem gerada marcada como `gerada` para o portão de divulgação |

Verificação do que o olho vê (hierarquia, atmosfera, "está bonito") é do **portão editorial humano**.

## 6. Fluxo de exploração com IA

1. **Brief**: objetivo da arte, evento, tom, formato.
2. **Rodada ampla**: gerar de 6 a 12 variações em um lote, **uma cotação para o lote**, aprovada antes (`INTEGRACOES.md`).
3. **Curadoria humana**: eliminar, escolher 1 a 3, anotar o que gostou e o que não.
4. **Rodada de refinamento**: editar a imagem escolhida com prompt mínimo (muda só o que foi anotado), sem regerar do zero.
5. **Congelar**: reconstruir a vencedora como template parametrizado; o texto passa a ser composto por código.
6. **Registrar**: família nova entra no catálogo do projeto, com data e origem.

Regras:
- Prompt de produção não contém dados pessoais nem nome de pessoa real.
- Cada geração fica registrada com custo e aprovador.
- Exploração com texto dentro da imagem é permitida **só para escolher estilo**; nada dessa saída é publicado sem passar pelo verificador de texto exato.

## 7. Tratamento de foto

Foto de celular de evento é o material base. Regras do núcleo:

1. Tratamento definido por perfil (granulação, duotone, vinheta, contraste), em parâmetros, não manual por peça.
2. O mesmo tratamento em toda a arte, para unidade visual.
3. Recorte de pessoa e substituição de fundo só com autorização explícita (`ENTIDADES.md`).
4. Foto com rosto identificável só entra com autorização confirmada.

## 8. Produção semanal

1. O evento da semana gera o brief automaticamente a partir de `projeto/`.
2. O sistema propõe N combinações família × paleta respeitando a regra de rodízio.
3. Humano escolhe, edita campos, aprova.
4. Exporta nos formatos pedidos.

## 9. Fora do escopo

- Edição de arte em editor livre (camadas arrastáveis). Edita-se por campos.
- Geração de pessoas, rostos ou assinaturas.
- Animação de arte (vira vídeo, outra fase).

## Portão de confronto (D-022)
Antes de qualquer entrega: (1) `confrontar.py` passa; (2) folha referência × saída conferida por olhos; (3) a spec declara o uso de imagem (fundo gerado, foto própria, ambos ou nenhuma), com pessoas e autorização. Divergência fica registrada em `DECISOES.md`, não escondida.
