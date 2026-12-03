# Paletas

## REGRA DE MARCA (D-026, 2026-12-03): sempre o tom de azul

**Toda arte nova parte de uma base azul; as outras cores entram só como acento** (uma cor de acento por arte: título secundário, palavra-chave, pílula ou linha de destaque). Nada de fundo vermelho, amarelo ou vinho inteiro. A referência é o perfil de referência (print enviado pelo dono em 2026-12-03). Valores **medidos** nesse print:

| Papel | Valor medido | Onde aparece |
| --- | --- | --- |
| Base escura | `#02040E`, `#050C10`, `#0A101D` | Fundos de capa, cartaz de campanha |
| Azul-petróleo médio | `#142534`, `#5C7C84` | Degradê e sombras |
| Índigo | `#2D3969`, `#24334E` | Vídeos e cartaz de oração |
| Claros acinzentados | `#AABDB4`, `#99C7C1`, `#DAE0D6` | Vazamento de luz, texto creme |
| Azul vivo | painel do mosaico de convite | Bloco de cor da colagem |

Famílias de azul do projeto (`arte_carrossel_kids.py`): **petróleo** (acento ciano `#7FE0D8` ou lima `#D6F56A`), **índigo** (acento ouro `#F0D39E` ou coral `#FF8A6B`) e **royal** (acento amarelo `#FFD84A` ou creme `#F2EEE3`). As paletas vinho, violeta, ouro e kids usadas nos primeiros carrosséis e artes do Culto Kids (D-023 a D-025) ficam **superadas por esta regra**.

## Paletas anteriores

Valores **medidos por amostragem** de pixels nas referências (REF-A); são aproximações por causa da granulação e do degradê. Confirmar com o arquivo original ou com quem produziu as referências (P-10).

| Nome | Fundo (topo) | Fundo (base) | Texto principal | Destaque | Observação |
| --- | --- | --- | --- | --- | --- |
| `petroleo` | `#05131B` | `#030F14` | creme `#F0D39E` | azul-teal da sombra | Família D; em F vira degradê até verde-água `#A1C3BE` |
| `vinho` | `#1A080E` | `#0F0408` | creme `#F0D39E` | vermelho-vinho da sombra | |
| `noite` | `#070C1F` | `#040614` | creme `#F0D39E` | azul-royal da sombra | |
| `anil` | `#09101A` | `#A9B9DB` | creme-claro | azul-lavanda | Degradê da família F |
| `ouro` | `#212122` | `#DDC793` | creme-claro | dourado | Degradê da família F |
| `marinho` | `#101C42` | `#101C42` | branco | rosa-salmão das fotos | Fundo liso da família C |
| `grafite` | `#2B2B2B` | `#2B2B2B` | branco | vermelho-tijolo | Fundo liso da família C |
| `branco` | `#FEFEFE` | `#FEFEFE` | quase preto | nenhum | Fundo liso da família C |

Cores de apoio recorrentes: branco para texto sobre foto, vermelho-tijolo para palavra-chave (já usado nas legendas de vídeo, ver `estilo.json`), dourado-creme para título quente.

## Regras

1. Uma arte usa **uma** paleta. Mistura só nas colagens K, onde o bloco de cor vem da própria paleta.
2. Texto sobre foto exige degradê escuro sob o texto até atingir o contraste mínimo (`docs/ARTES.md`, verificadores).
3. O dourado-creme é a cor de **destaque do título**; não usar também em todo o apoio.
4. Cada paleta precisa de par claro e escuro quando houver versão para feed claro e para story.

## Candidatas a acrescentar (testar antes)

Estas **não existem nas referências**; entram só depois de um teste aprovado:

- Verde-floresta profundo (familiaridade com natureza, calma).
- Terracota (acolhimento).
Não adotar nenhuma sem teste: a regra do esqueleto é só configurar o que já foi usado.

### Tons medidos da capa de referência (D-028)
Base #02040F, meio #223949, feixe #5A808B, cunha clara #AEBFB4, texto #EDECE1, horário gigante #2A434F translúcido. Acento só em pílula e detalhes.
