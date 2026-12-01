## 2026-10-27 · Pendente: FC7 e a palavra-síntese gigante nos cortes de pregação (cliente igreja, decisão humana)

As referências de igreja que o usuário mandou em 2026-10-26 (`metodo/investigacoes/igreja-edicao/referencias/PADROES.md`, receita R-A) usam uma palavra-síntese gigante sobre o pregador no clímax. FC7 (decisão do usuário em 2026-09-20, Rio Sol) veta frase de efeito sobre legenda dinâmica. O portão às cegas aplicou FC7 ao Reel `agora-nao` e reprovou (2026-10-27). Até o usuário decidir, os cortes de pregação da igreja saem **sem** destaque (só legenda dinâmica com palavra-chave em acento); o motor `producao/video/igreja` mantém o recurso (`destaques[]`, `destaque_y`) desligado por montagem. **Pendente:** o usuário dizer se a igreja ganha exceção ao FC7 (e, se ganhar, com que condição: palavra dita no mesmo instante, no máximo 1 por peça, só no clímax).

## 2026-10-27 · Decidido: legenda branca e vermelha gigante na igreja (resolve a pendência anterior)

Palavras do usuário, 2026-10-27: "A legenda ficou muito simples o estilo e a cor precisa ser branca e vermelha bem grande conforme o exemplo que eu trouxe de referência … isso precisa ser refeito". A referência é `Dd_9u-KPEEY` ("Referência 1", ficha em `metodo/investigacoes/igreja-edicao/referencias/fichas/Dd_9u-KPEEY.md`).

Como fica:
- Legenda padrão da igreja = estilo `vermelho-gigante` do motor `producao/video/igreja/compor.js`.
- **Branco grande:** Archivo Black, 112 px, revelado palavra a palavra.
- **Vermelho gigante:** Anton, preenche a largura, esticado na vertical, passando atrás do pregador. A máscara da pessoa sai de `recorte.py`. Só as palavras de `palavras_chave`, no instante em que são ditas.
- O amarelo de acento e os `destaques[]` saem da igreja.

Por que não fere FC7: a palavra vermelha é a própria fala, no tempo dela (some quando a frase acaba). Não é tarja nem frase de efeito repetida. FC7 continua valendo: texto que não foi dito no instante não entra.

Verificação:
- IG5 confere a zona segura dos blocos vermelhos (`plano-cortes.json` → `vermelhas`).
- O portão confere, no SRT, que cada palavra vermelha está dentro da fala.
