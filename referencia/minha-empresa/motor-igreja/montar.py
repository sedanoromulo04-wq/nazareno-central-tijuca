"""Gera o montagem.json de uma peça do motor `igreja` a partir do plano de edição.

Entradas (em producao/reels/igreja/<peça>/):
  registro/plano-edicao.json  campo `visual` (receitas, trilha, lu, blocos com rosto e planos, flashes, pb, cor, legenda, destaque_y)
  registro/corte.json         blocos de voz (gerado por cortar.py)
  registro/texto-de-tela.json palavras_chave e destaques vindos do `voz` (opcional: sem ele, sem destaque)
Saída: montagem.json (que o compor.js lê), ou o arquivo de --saida.

Uso:
  python producao/video/igreja/montar.py <peça> [<peça> ...] [--saida <arquivo|pasta>]

Formato de `visual` em plano-edicao.json (blocos e palavras contados a partir de 1, como em texto-de-tela.json):
  "visual": {
    "receitas": ["R-A"],
    "trilha": {"estilo": "adoracao", "bpm": 70, "tom": "D", "seed": 11}, "lu": 15,
    "blocos": [ {"rosto": [0.50, 0.20], "planos": [ ... ]}, ... ]      # um item por bloco do corte, na ordem
    "flashes": [{"bloco": 2, "palavra": "Foi"}],                        # clarão branco no início da palavra
    "pb": [{"de": {"bloco": 4, "palavra": "cheio"}, "ate": {"bloco": 5, "palavra": "prendem,"}}],  # P&B do início de `de` ao fim de `ate`
    "cor": {...}, "legenda": {...}, "destaque_y": 1040, "final_preto": 0.8,                        # opcionais (padrões do lote de 25/10)
    "ilustracoes": "producao/reels/igreja/<peça>/ilustracoes/"          # opcional
  }
  Planos de um bloco (a soma tem que dar a duração do bloco; `d` ausente = "resto" do bloco):
    {"t": "v", "z": 1.18, "d": 3.45}                 imagem do próprio take, boca sincronizada com a voz, zoom z
    {"t": "i", "n": "02", "d": 2.0}                  ilustração <ilustracoes>/02.png em caixa 5:4 com Ken Burns
    {"t": "b", "take": "IMG_5712", "in": 8.0, "d": 1.0, "z": 1.0, "rosto": [0.5, 0.25]}   b-roll de louvor (SEMPRE mudo: a voz é a do pregador)
  `palavra` aceita "ocorrencia": n (padrão 1). `rosto` = fração x/y do rosto no quadro 1080x1920 (lida na folha de contato);
  o zoom é enquadrado para pôr o rosto a 50 % da largura e 30 % da altura do recorte.
"""
import json, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cortar import RAIZ, achar_peca, MED  # noqa: E402

W, H = 1080, 1920
COR = {"saturacao": 0.92, "contraste": 1.05, "quente": 0.02, "grao": 2, "vinheta": True}
LEGENDA = {"y": 1180, "corpo": 96, "acento": "&H0000C8FF"}


def enq(z, f):
    """fx/fy que põem o rosto (fração fx_r, fy_r do quadro) a 50 % da largura e 30 % da altura do recorte."""
    fxr, fyr = f
    cw, ch = W / z, H / z
    if z == 1:
        return {}
    fx = (fxr * W - cw / 2) / (W - cw)
    fy = (fyr * H - 0.30 * ch) / (H - ch)
    return {"fx": round(min(1, max(0, fx)), 3), "fy": round(min(1, max(0, fy)), 3)}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def linha_do_tempo(corte):
    """Início de cada bloco na peça e as palavras (texto, início e fim na peça) de cada bloco."""
    t0, blocos = 0.0, []
    for b in corte["blocos"]:
        d = json.load(open(os.path.join(RAIZ, b["words"]), encoding="utf-8"))
        ws = [(w["word"].strip(), w["start"], w["end"]) for s in d["segments"] for w in s["words"]
              if w["end"] > b["in"] + 0.08 and w["start"] < b["out"] - 0.05]
        blocos.append({"t0": t0, "dur": b["out"] - b["in"],
                       "ws": [(x, t0 + max(0, a - b["in"]), t0 + min(b["out"], e) - b["in"]) for x, a, e in ws]})
        t0 += b["out"] - b["in"]
    return blocos, t0


def tempo(bl, bloco, palavra, fim=False, n=1):
    """Tempo na peça da palavra (bloco contado a partir de 1)."""
    if not 1 <= bloco <= len(bl):
        raise SystemExit(f"bloco {bloco} não existe (a peça tem {len(bl)})")
    hits = [w for w in bl[bloco - 1]["ws"] if norm(w[0]) == norm(palavra)]
    if len(hits) < n:
        raise SystemExit(f"palavra '{palavra}' (ocorrência {n}) não está no bloco {bloco}")
    w = hits[n - 1]
    return round(w[2] if fim else w[1], 2)


def ancora(bl, a, fim=False):
    return tempo(bl, a["bloco"], a["palavra"], fim=fim, n=a.get("ocorrencia", 1))


def montar(nome, pasta, plano):
    P = plano["visual"]
    rel = f"producao/reels/igreja/{nome}"
    corte = json.load(open(os.path.join(pasta, "registro", "corte.json"), encoding="utf-8"))
    extra_p = os.path.join(pasta, "registro", "texto-de-tela.json")
    extra = json.load(open(extra_p, encoding="utf-8")) if os.path.exists(extra_p) else {"palavras_chave": [], "destaques": []}
    if len(corte["blocos"]) != len(P["blocos"]):
        raise SystemExit(f"{nome}: o corte tem {len(corte['blocos'])} blocos e o plano visual {len(P['blocos'])}")
    ilu = P.get("ilustracoes", rel + "/ilustracoes/")
    bl, total = linha_do_tempo(corte)
    fontes, planos, voz = {}, [], []
    for bi, (b, vb) in enumerate(zip(corte["blocos"], P["blocos"]), 1):
        rosto, pls = vb["rosto"], vb["planos"]
        ap = b["take"].lower().replace("img_", "t")
        fontes[ap] = {"arquivo": b["arquivo"], "nota": "pregação, púlpito"}
        voz.append({"fonte": ap, "in": b["in"], "out": b["out"], "words": b["words"], "words_offset": 0})
        dur = b["out"] - b["in"]
        fixo = sum(p["d"] for p in pls if p.get("d", "resto") != "resto")
        if sum(1 for p in pls if p.get("d", "resto") == "resto") > 1:
            raise SystemExit(f"{nome}: bloco {bi} com mais de um plano 'resto'")
        for p in pls:
            d = p.get("d", "resto")
            d = round(dur - fixo if d == "resto" else d, 3)
            if p["t"] == "v":
                planos.append({"voz_sync": True, "dur": d, "zoom": p["z"], **enq(p["z"], rosto)})
            elif p["t"] == "b":
                z = p.get("z", 1.1)
                chave = "louvor_" + p["take"][-4:]
                fontes[chave] = {"arquivo": MED + p["take"] + ".MOV", "nota": "louvor, equipe de palco em atuação (risco baixo na ficha)"}
                planos.append({"fonte": chave, "in": p["in"], "dur": d, "zoom": z, **enq(z, p.get("rosto", [0.5, 0.25]))})
            elif p["t"] == "i":
                planos.append({"imagem": ilu + p["n"] + ".png", "dur": d, "caixa": True, "kenburns": 1.06})
            else:
                raise SystemExit(f"{nome}: tipo de plano desconhecido '{p['t']}' no bloco {bi}")
    # soma exata = voz (arredondamento)
    planos[-1]["dur"] = round(planos[-1]["dur"] + (total - sum(p["dur"] for p in planos)), 3)
    destaques = []
    for d in extra.get("destaques", []):
        de = tempo(bl, d["bloco"], d["palavra"], n=d.get("ocorrencia", 1))
        ate = round(min(de + d.get("dur", 1.4), total - 0.1), 2)
        destaques.append({"de": de, "ate": ate, "texto": d["texto"], "cor": "&H00FFFFFF"})
    return {
        "chave": nome, "cliente": "igreja", "data": plano.get("data", nome[:10]), "item": plano.get("item"),
        "receitas": P["receitas"], "fontes": fontes, "voz": voz, "planos": planos,
        "correcoes": [{"de": c["de"], "para": c["para"], "t": c["t"]} for c in corte["correcoes"]],
        "palavras_chave": extra.get("palavras_chave", []), "destaques": destaques,
        "flashes": [ancora(bl, f) for f in P.get("flashes", [])],
        "pb": [{"de": ancora(bl, x["de"]), "ate": ancora(bl, x["ate"], fim=True)} for x in P.get("pb", [])],
        "final_preto": P.get("final_preto", 0.8), "cor": P.get("cor", COR), "destaque_y": P.get("destaque_y", 1040),
        "legenda": P.get("legenda", LEGENDA),
        "trilha": {"gerar": P["trilha"], "lu_abaixo_da_voz": P["lu"]},
    }, total


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    saida, pecas, i = None, [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--saida":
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
        if "visual" not in plano:
            raise SystemExit(f"{nome}: plano-edicao.json sem o campo `visual`")
        if not os.path.exists(os.path.join(pasta, "registro", "corte.json")):
            raise SystemExit(f"{nome}: falta registro/corte.json (rode cortar.py antes)")
        m, total = montar(nome, pasta, plano)
        if saida:
            destino = os.path.join(saida, f"montagem-{nome}.json") if os.path.isdir(saida) else saida
        else:
            destino = os.path.join(pasta, "montagem.json")
        os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
        json.dump(m, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(nome, f"voz {total:.2f}s, {len(m['planos'])} planos, destaques {len(m['destaques'])}, flashes {m['flashes']}, pb {m['pb']} -> {destino}")


if __name__ == "__main__":
    main(sys.argv[1:])
