#!/usr/bin/env python3
"""Quinta da Vitória: variações de arte com as fotos REF-G (projeto/design/referencias).
Escreve as specs em projeto/pecas/qv-*.json e renderiza com nucleo/render/compor_arte.py.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_quinta_vitoria.py [saida_dir]
Texto sempre por código; nenhuma imagem gerada por IA."""
import os, sys, json, glob, importlib.util
R = os.environ.get("CENTRAL_RAIZ", ".")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "saidas/quinta-vitoria")
os.makedirs(OUT, exist_ok=True)
sp = importlib.util.spec_from_file_location("ca", os.path.join(R, "nucleo/render/compor_arte.py"))
ca = importlib.util.module_from_spec(sp); sp.loader.exec_module(ca); ca.ROOT = R

REFS = os.path.join(R, "projeto/design/referencias")
def foto(n):
    return glob.glob(os.path.join(REFS, f"REF-G-culto-quinta-{n:02d}-*.jpg"))[0]
def rel(n):  # relativo a projeto/design/assets, como o renderizador espera
    return "../referencias/" + os.path.basename(foto(n))

RODAPE = "Rua General Roca, 340 · Tijuca"
SEM_ROSTO = {15}
BRANCO = {"texto": "#FFFFFF", "destaque": "#F2B35E"}
CREME = {"texto": "#F0D39E", "destaque": "#F0D39E"}

def imagem(ns):
    sem = all(n in SEM_ROSTO for n in ns)
    return {"uso": "foto", "origem": "fotos de culto enviadas pelo dono em 2026-12-03 (REF-G, projeto/design/referencias)",
            "pessoas": "de costas/sem rosto" if sem else "rosto visível",
            "autorizacao": "n/a" if sem else "pendente (P-21/P-13)", "divulgacao_ia": False,
            "arquivos": [os.path.basename(foto(n)) for n in ns]}

def base(id_, fam, ns, **kw):
    s = {"id": id_, "familia": fam, "rodape": RODAPE, "imagem": imagem(ns),
         "hipotese": "Quinta da Vitória: foto real do culto convida mais que placa gerada", "fundo_foto": foto(ns[0])}
    if not all(n in SEM_ROSTO for n in ns): s["prova_interna"] = True
    s.update(kw); return s

S = []
foto_de = {}
# V: foto em tela cheia
V = [  # (id, foto, foco, apoio, paleta)
 ("qv-v1", 3, [0.5, 0.47], "Vem adorar com a gente", BRANCO),
 ("qv-v2", 16, [0.5, 0.45], "Vem ouvir a Palavra", BRANCO),
 ("qv-v3", 15, [0.5, 0.5], "Traga alguém com você", BRANCO),
 ("qv-v4", 13, [0.45, 0.5], "De mãos erguidas, juntos", CREME),
 ("qv-v5", 9, [0.35, 0.43], "Uma noite de louvor e Palavra", BRANCO),
 ("qv-v6", 2, [0.55, 0.22], "Venha como você está", CREME),
 ("qv-v7", 7, [0.2, 0.5], "Louvor, Palavra e comunhão", BRANCO),
 ("qv-v8", 14, [0.5, 0.5], "Tem lugar para você", BRANCO),
]
for id_, n, foco, apoio, pal in V:
    S.append(base(id_, "V", [n], paleta=pal, foto=rel(n), foto_foco=foco, kicker="Quinta da", titulo=["Vitória"],
                  apoio=apoio, dia="Quinta", hora="19h30"))
# D: serifa itálica com sombra extrudada
S.append(base("qv-d1", "D", [15], paleta={"texto": "#F0D39E", "destaque": "#8FB0E8", "sombra": "#1B3E8F"},
              kicker="Toda quinta-feira", titulo=["Quinta da", "Vitória"], dia="Quinta-feira", hora="19h30", ancora_y=0.45))
S.append(base("qv-d2", "D", [13], paleta={"texto": "#F0D39E", "destaque": "#C9506A", "sombra": "#7A1426"},
              kicker="Toda quinta-feira", titulo=["Quinta da", "Vitória"], dia="Quinta-feira", hora="19h30", ancora_y=0.4))
# F: serifa romana e horário gigante
for id_, n, ay in (("qv-f1", 15, 0.5), ("qv-f2", 5, 0.35), ("qv-f3", 13, 0.4)):
    S.append(base(id_, "F", [n], paleta=CREME, titulo=["Quinta", "da Vitória"], dia="Quinta-feira",
                  faixa="Toda semana às 19h30", gigante="19H30", ancora_y=ay))
# C: duas fotos em moldura
C = [  # (id, cima, baixo, paleta, foco_cima, foco_baixo)
 ("qv-c1", 4, 10, {"fundo": "#101C42", "texto": "#FFFFFF", "leve": "#C9D2EE"}, 0.40, 0.42),
 ("qv-c2", 3, 7, {"fundo": "#2B2B2B", "texto": "#FFFFFF", "leve": "#D8D8D8"}, 0.45, 0.5),
 ("qv-c3", 9, 2, {"fundo": "#101C42", "texto": "#FFFFFF", "leve": "#C9D2EE"}, 0.42, 0.25),
 ("qv-c4", 13, 14, {"fundo": "#FEFEFE", "texto": "#111111", "leve": "#555555"}, 0.45, 0.5),
]
for id_, a, b, pal, fa, fb in C:
    S.append(base(id_, "C", [a, b], paleta=pal, foto_cima=rel(a), foto_baixo=rel(b),
                  titulo=[[["Quinta da", 0], ["Vitória", 1]]], apoio="Vem adorar com a gente",
                  linha="Quinta · 19h30", foco_cima=fa, foco_baixo=fb))

from PIL import Image, ImageFilter
def escurecer(path, alfa, desfoque=0):
    """Fundo para D e F: foto escurecida (e levemente desfocada) para o título não brigar com rosto e mão."""
    im = Image.open(path).convert("RGB")
    if desfoque: im = im.filter(ImageFilter.GaussianBlur(desfoque))
    ov = Image.new("RGB", im.size, (4, 6, 18))
    return Image.blend(im, ov, alfa)
FUNDO_ESC = {"D": (0.55, 2), "F": (0.5, 3)}

STORIES = ["qv-v1", "qv-v3", "qv-d1", "qv-f1"]
for s in S: foto_de[s["id"]] = s["fundo_foto"]
for s in S:
    fp = s.pop("fundo_foto")
    if s["familia"] in FUNDO_ESC:
        a, bl = FUNDO_ESC[s["familia"]]
        fp = os.path.join(OUT, "_fundo-" + s["id"] + ".png"); escurecer(foto_de[s["id"]], a, bl).save(fp)
    with open(os.path.join(R, "projeto/pecas", s["id"] + ".json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
    ca.render(dict(s), fp, os.path.join(OUT, s["id"] + "-feed-4x5.png"))
    if s["id"] in STORIES:
        st = dict(s); st["formato"] = "story"
        ca.render(st, fp, os.path.join(OUT, s["id"] + "-story-9x16.png"))
    print("ok", s["id"])
