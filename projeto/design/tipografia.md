# Tipografia

Papéis, não fontes. As fontes das referências **não foram identificadas** (P-19). As candidatas abaixo são **hipótese de semelhança visual**, todas da biblioteca Google Fonts sob licença OFL (uso livre, inclusive comercial); confirmar o parentesco olhando as referências em tamanho real, ou perguntar a quem as fez.

| Papel | Aparência nas referências | Candidata |
| --- | --- | --- |
| `display_serifa_italica` | Serifa itálica de alto contraste, grande | Playfair Display Italic |
| `display_serifa_romana` | Serifa romana de alto contraste, caixa alta | Playfair Display, Cormorant |
| `titulo_condensado` | Grotesca condensada pesada, caixa alta | Anton, Archivo Narrow Bold |
| `titulo_leve` | Mesma família em peso leve, para contraste | Archivo Narrow Regular |
| `rotulo_espacado` | Grotesca média, caixa alta, entreletra aberta | Archivo, Inter |
| `apoio` | Grotesca regular | Inter |

## Regras

1. Dois papéis de display no máximo por arte.
2. Caixa alta com entreletra aberta só em textos curtos (kicker, rótulo, endereço).
3. Acentos nunca cortados: conferir "VITÓRIA", "GRAÇAS", "ÀS" e similares. **A acentuação em caixa alta é um verificador**: o render precisa preservar o acento.
4. Corpo mínimo do endereço: legível a 25% do tamanho (referência: 18 px em arte de 1080 px de largura, a validar).
5. Fonte entra no repositório só se licença permitir; do contrário, referência por nome e instalação local.

## Carrossel Quinta da Vitória + Kids (D-028)
Título: Prata (serifa de alto contraste), creme #EDECE1, "da" miúdo entre as linhas. Apoio, endereço e horário gigante: Poppins (Light no gigante, Medium/SemiBold no "quinta-feira"). Ambas OFL, em `referencia/minha-empresa/motor-igreja/fontes/`.

## Tratamento de foto (D-029)
Foto de celular com luz de palco sai roxa, vermelha e laranja. `tratar_foto.py` leva o roxo e o azul-royal para o azul petróleo da marca e deixa pele e vermelho de roupa como estão. Recorte primeiro, tratamento depois.
