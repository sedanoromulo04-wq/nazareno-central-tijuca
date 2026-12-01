"""Corte da fala de uma peça do motor `igreja`.

Lê producao/reels/igreja/<peça>/registro/plano-edicao.json (campo `corte`) e grava:
  - registro/corte.json (blocos de voz com o texto de cada um, tempo de palavra e correções de grafia);
  - a seção "## Fala aprovada (corte)" no item de fila indicado em `item` (omitida com --sem-fila).

A fala do pregador é cortada, nunca reescrita (clientes/igreja/restricoes.md): as correções mexem só na legenda.

Uso:
  python producao/video/igreja/cortar.py <peça> [<peça> ...] [--sem-fila] [--saida <arquivo|pasta>]
  <peça> = nome da pasta em producao/reels/igreja/ (ou só o fim: "casa-vazia").
  --saida: grava o corte.json ali em vez de registro/corte.json (um arquivo para uma peça; uma pasta existente para várias).

Formato de `corte` em plano-edicao.json:
  "corte": {
    "decisao": "texto livre: quem decidiu e com que base (entra na seção da fila)",
    "blocos": [["IMG_5737", 78.65, 80.25, "<janela .json de palavras, relativa à raiz>"], ...],
    "correcoes": [{"de": "a", "para": "A", "t": 147.42, "take": "IMG_5733", "por": "início de frase"}, ...],
    "excluido": ["o que ficou fora do corte e por quê", ...]
  }
Janela de palavras: catalogo/janelas/<take>_<a>-<b>.json (Whisper medium, gerado por
metodo/investigacoes/igreja-edicao/midia/transcrever-janelas.py).
"""
import json, os, re, sys, unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
PASTA_PECAS = os.path.join(RAIZ, "producao", "reels", "igreja")
MED = "clientes/igreja/material-recebido/culto-2026-10-25/media/"


def norm(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def achar_peca(arg):
    """Devolve (nome da pasta, caminho absoluto). Aceita o nome completo, o fim do nome ou um caminho."""
    if os.path.isdir(arg):
        p = os.path.abspath(arg)
        return os.path.basename(p), p
    cand = os.path.join(PASTA_PECAS, arg)
    if os.path.isdir(cand):
        return arg, cand
    achados = sorted(d for d in os.listdir(PASTA_PECAS) if d.endswith("-" + arg) and os.path.isdir(os.path.join(PASTA_PECAS, d)))
    if len(achados) == 1:
        return achados[0], os.path.join(PASTA_PECAS, achados[0])
    raise SystemExit(f"peça '{arg}' não encontrada em producao/reels/igreja/" + (f" (ambíguo: {achados})" if achados else ""))


def chave_curta(nome):
    return re.sub(r"^\d{4}-\d\d-\d\d-", "", nome)


def palavras(arq, a, b, corr, take, com_tempo=False):
    """Texto do trecho [a, b] da janela de palavras, com as correções de grafia aplicadas.
    com_tempo=True devolve [(palavra, fim no arquivo)] em vez do texto."""
    caminho = os.path.join(RAIZ, arq)
    if not os.path.exists(caminho):
        raise SystemExit(f"janela de palavras não existe: {arq}")
    d = json.load(open(caminho, encoding="utf-8"))
    ws = [w for s in d["segments"] for w in s["words"] if w["end"] > a + 0.08 and w["start"] < b - 0.05]
    out = []
    for w in ws:
        txt = w["word"].strip()
        for c in corr:
            if c["take"] != take:
                continue
            if norm(txt) == norm(c["de"]) and abs(w["start"] - c["t"]) <= 0.3:
                pont = re.search(r"[.,!?;:]+$", txt)
                txt = c["para"] + ("" if re.search(r"[.,!?;:]$", c["para"]) or not c["para"] else (pont.group(0) if pont else ""))
                break
        if txt:
            out.append((txt, w["end"]) if com_tempo else txt)
    return out if com_tempo else " ".join(out)


# R1 (promessa completa nos 3 primeiros segundos): pregação é falada devagar e o portão reprovou duas peças do lote de
# 25/10 porque a primeira frase só fechava aos 4 s e aos 7 s. A primeira frase do bloco 1 tem de terminar (. ? !) até 3,0 s.
LIMITE_ABERTURA = 3.0


def fim_primeira_frase(plano):
    take, a, b, arq = plano["corte"]["blocos"][0]
    for txt, fim in palavras(arq, a, b, plano["corte"].get("correcoes", []), take, com_tempo=True):
        if re.search(r"[.?!]$", txt):
            return round(min(fim, b) - a, 2), txt
    return None, None


def montar_corte(nome, plano):
    c = plano["corte"]
    blocos, linhas, total = [], [], 0.0
    for i, (take, a, b, arq) in enumerate(c["blocos"], 1):
        if b <= a:
            raise SystemExit(f"{nome}: bloco {i} com out <= in")
        txt = palavras(arq, a, b, c.get("correcoes", []), take)
        blocos.append({"take": take, "arquivo": MED + take + ".MOV", "in": a, "out": b, "words": arq, "texto": txt})
        linhas.append(f"{i}. `{take}` {a:.2f}–{b:.2f} s ({b - a:.1f} s): {txt}")
        total += b - a
    corte = {"chave": chave_curta(nome), "duracao_voz": round(total, 2), "blocos": blocos,
             "correcoes": c.get("correcoes", []), "excluido": c.get("excluido", [])}
    return corte, linhas, total


def secao_fila(nome, plano, linhas, total):
    c = plano["corte"]
    decisao = c.get("decisao", "Decidido pelo orquestrador (Opus) sobre retranscrição Whisper medium com tempo de palavra.")
    sec = ["## Fala aprovada (corte)", "",
           f"{decisao} A fala do pregador é cortada, nunca reescrita (`clientes/igreja/restricoes.md`). Voz: {total:.1f} s. "
           f"Registro: `producao/reels/igreja/{nome}/registro/corte.json`.", ""]
    sec += linhas + ["", "Grafia corrigida (o som não muda; só a legenda):", ""]
    sec += [f"- `{x['take']}` {x['t']:.2f} s: \"{x['de']}\" → \"{x['para'] or '(sai)'}\" ({x['por']})" for x in c.get("correcoes", [])]
    sec += ["", "Fora do corte:", ""] + [f"- {x}" for x in c.get("excluido", [])] + [""]
    return sec


def gravar_fila(plano, sec):
    item = plano.get("item")
    if not item:
        raise SystemExit("plano-edicao.json sem `item` (caminho do item de fila); use --sem-fila ou preencha o campo")
    fila = os.path.join(RAIZ, item)
    if not os.path.exists(fila):
        raise SystemExit(f"item de fila não existe: {item}")
    t = open(fila, encoding="utf-8").read()
    t = re.sub(r"\n## Fala aprovada \(corte\)\n.*?(?=\n## |\Z)", "\n", t, flags=re.S).rstrip("\n") + "\n\n" + "\n".join(sec)
    open(fila, "w", encoding="utf-8").write(t)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sem_fila, saida, pecas, i = False, None, [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--sem-fila":
            sem_fila = True
        elif a == "--saida":
            i += 1
            if i >= len(argv):
                raise SystemExit("--saida pede um caminho")
            saida = argv[i]
        elif a.startswith("-"):
            raise SystemExit(f"opção desconhecida: {a}")
        else:
            pecas.append(a)
        i += 1
    if not pecas:
        raise SystemExit(__doc__)
    if saida and len(pecas) > 1 and not os.path.isdir(saida):
        raise SystemExit("--saida com várias peças exige uma pasta existente")
    for arg in pecas:
        nome, pasta = achar_peca(arg)
        pp = os.path.join(pasta, "registro", "plano-edicao.json")
        if not os.path.exists(pp):
            raise SystemExit(f"{nome}: falta registro/plano-edicao.json")
        plano = json.load(open(pp, encoding="utf-8"))
        if "corte" not in plano:
            raise SystemExit(f"{nome}: plano-edicao.json sem o campo `corte`")
        corte, linhas, total = montar_corte(nome, plano)
        if saida:
            destino = os.path.join(saida, f"corte-{chave_curta(nome)}.json") if os.path.isdir(saida) else saida
        else:
            destino = os.path.join(pasta, "registro", "corte.json")
        os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
        json.dump(corte, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        if not sem_fila:
            gravar_fila(plano, secao_fila(nome, plano, linhas, total))
        print(nome, f"{total:.1f}s", "->", destino, "(fila intacta)" if sem_fila else f"(+ {plano['item']})")
        print("\n".join(linhas))
        t1, ult = fim_primeira_frase(plano)
        if t1 is None or t1 > LIMITE_ABERTURA:
            print(f"AVISO R1: a primeira frase do bloco 1 fecha em {t1 if t1 is not None else 'nunca (sem . ? !)'} s"
                  f" (limite {LIMITE_ABERTURA} s); o portão reprova. Escolha outro bloco de abertura.")
        else:
            print(f"R1 ok: a primeira frase fecha em {t1} s (\"{ult}\")")
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
