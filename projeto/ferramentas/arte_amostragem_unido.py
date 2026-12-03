#!/usr/bin/env python3
"""Amostragem de 10 carrosséis (capa + card único culto + Kids) com FOTOS TRATADAS e ENQUADRADAS (D-029).
Cada variação usa fotos diferentes; cada foto passa por recorte (tira cartaz, teto, vazio) + tratamento de cor (tratar_foto.py).
Fotos das crianças: fora do git (saidas/culto-kids-referencia/).
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_amostragem_unido.py"""
import os, sys, json, glob, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageOps
from tratar_foto import tratar, recortar, abafar
R = os.environ.get("CENTRAL_RAIZ", ".")
COR_ORIGINAL = os.environ.get("COR", "original") == "original"   # D-031: o dono liberou a cor original das fotos
OUT = os.path.join(R, "saidas/amostragem-10d" if COR_ORIGINAL else "saidas/amostragem-10b")
os.makedirs(OUT, exist_ok=True)
sp = importlib.util.spec_from_file_location("kk", os.path.join(R, "projeto/ferramentas/arte_carrossel_kids.py"))
kk = importlib.util.module_from_spec(sp); sys.argv = [sys.argv[0], OUT]; sp.loader.exec_module(kk)
cv = kk.cv

# escolha crítica: 12 fotos de adultos aproveitadas (01, 06, 08 menores; 12 tom de dor) + 2 de crianças
# recorte = fração (x0, y0, x1, y1) que tira cartaz cortado, teto, parede vazia e sobra
CAIXA = {1: (0.08, 0.0, 0.95, 0.95), 2: (0, 0, 1, 0.95), 3: (0.2, 0, 1, 1), 4: (0.02, 0.08, 0.98, 0.95), 5: (0, 0, 1, 0.85), 7: (0.05, 0.05, 0.75, 1), 9: (0, 0.08, 1, 0.95),
         10: (0, 0.14, 1, 0.9), 13: (0.2, 0.3, 0.95, 1), 14: (0.3, 0.46, 1, 1), 15: (0, 0.04, 1, 0.92), 16: (0, 0.18, 1, 1)}
# descartadas na escolha crítica: 06 e 08 (menores com rosto, RS-03); 12 (tom de dor, não combina com celebração); 11 (cartaz atrás do rosto)
# 01 (menina de costas, sem rosto), 02 e 03 entram por pedido do dono (D-030); o cartaz atrás de 02 e 03 é abafado por retoque
KIDS = {17: (0, 0.3, 1, 0.97), 18: (0, 0.28, 1, 1)}
RET = {2: [(0.73, 0, 1.0, 0.31)], 3: [(0.17, 0.13, 0.42, 0.58)]}   # cartaz com texto atrás da pessoa: borra e escurece
_c = {}
def adulto(n):
    if n not in _c:
        o = ImageOps.exif_transpose(Image.open(cv.foto(n))).convert("RGB")
        for r in RET.get(n, []): o = abafar(o, r)
        _c[n] = tratar(recortar(o, CAIXA[n]), original=COR_ORIGINAL)
    return _c[n]
def crianca(n):
    k = ("k", n)
    if k not in _c:
        if n == 1: _c[k] = adulto(1); return _c[k]    # a menina ajoelhada (REF-G 01) é do Kids
        f = os.path.join(R, "saidas/culto-kids-referencia/" + ("REF-I-culto-kids-01-turma-na-cozinha.jpg" if n == 17 else "REF-I-culto-kids-02-menino-hang-loose-sala.jpg"))
        _c[k] = tratar(recortar(ImageOps.exif_transpose(Image.open(f)).convert("RGB"), KIDS[n]), mistura=0.28, sat=0.9, vinheta=0.15, original=COR_ORIGINAL)
    return _c[k]

# paleta: base sempre o azul de referência; acento muda (D-026)
AC = ["azul-ciano", "azul-ouro", "azul-amarelo", "azul-lima", "azul-coral", "azul-royal"]
VARS = [
 dict(capa=15, cf=(0.5, 0.5), layout="U1", a=5, b=16, k=17, foco_a=(0.4, 0.4), foco_b=(0.55, 0.45, 1.4), foco_k=(0.5, 0.55, 1.5)),
 dict(capa=7, cf=(0.35, 0.5), layout="U2", a=10, k=18, foco_a=(0.5, 0.5), foco_k=(0.45, 0.5, 1.2)),
 dict(capa=13, cf=(0.5, 0.4), layout="U3", a=3, k=18, foco_a=(0.5, 0.4, 1.1), foco_k=(0.5, 0.5, 1.15)),
 dict(capa=16, cf=(0.5, 0.45), layout="U1", a=9, b=4, k=17, foco_a=(0.45, 0.4), foco_b=(0.5, 0.4, 1.3), foco_k=(0.3, 0.6, 1.6)),
 dict(capa=10, cf=(0.5, 0.5), layout="U2", a=7, k=17, foco_a=(0.3, 0.5), foco_k=(0.5, 0.55, 1.2)),
 dict(capa=15, cf=(0.5, 0.0), layout="U3", a=5, k=18, foco_a=(0.0, 0.5, 1.0), foco_k=(0.5, 0.5, 1.25)),
 dict(capa=4, cf=(0.5, 0.45), layout="U1", a=15, b=10, k=17, foco_a=(0.5, 0.5), foco_b=(0.5, 0.55, 1.3), foco_k=(0.65, 0.6, 1.6)),
 dict(capa=16, cf=(0.1, 0.35), layout="U2", a=16, k=18, foco_a=(0.5, 0.45), foco_k=(0.5, 0.6, 1.3)),
 dict(capa=7, cf=(0.8, 0.5), layout="U3", a=13, k=17, foco_a=(0.55, 0.45, 1.1), foco_k=(0.5, 0.55, 1.4)),
 dict(capa=5, cf=(0.5, 0.0), layout="U1", a=14, b=13, k=18, foco_a=(0.5, 0.5), foco_b=(0.55, 0.5, 1.3), foco_k=(0.45, 0.55, 1.4)),
]
VARS_B = [   # D-032: a menina ajoelhada (01) é do Kids: só aparece no quadro do Kids; capa na linha da referência oficial
 dict(capa=15, cf=(0.5, 0.5), layout="U1", a=3, b=16, k=17, foco_a=(0.5, 0.4), foco_b=(0.55, 0.45, 1.4), foco_k=(0.5, 0.55, 1.5)),
 dict(capa=13, cf=(0.5, 0.4), layout="U3", a=2, k=1, foco_a=(0.5, 0.3, 1.0), foco_k=(0.5, 0.5, 1.0)),
 dict(capa=7, cf=(0.35, 0.5), layout="U1", a=9, b=4, k=1, foco_a=(0.45, 0.4), foco_b=(0.5, 0.4, 1.3), foco_k=(0.55, 0.3, 1.6)),
 dict(capa=16, cf=(0.85, 0.4), layout="U2", a=3, k=18, foco_a=(0.44, 0.5, 1.6), foco_k=(0.45, 0.5, 1.2)),
 dict(capa=10, cf=(0.5, 0.5), layout="U3", a=15, k=17, foco_a=(0.5, 0.45, 1.0), foco_k=(0.5, 0.55, 1.4)),
 dict(capa=13, cf=(0.5, 0.7), layout="U1", a=2, b=3, k=1, foco_a=(0.5, 0.3), foco_b=(0.5, 0.45, 1.5), foco_k=(0.55, 0.3, 1.6)),
 dict(capa=16, cf=(0.1, 0.35), layout="U3", a=3, k=17, foco_a=(0.5, 0.4, 1.05), foco_k=(0.5, 0.55, 1.4)),
 dict(capa=4, cf=(0.5, 0.45), layout="U2", a=5, k=1, foco_a=(0.4, 0.3, 1.2), foco_k=(0.5, 0.35, 1.2)),
 dict(capa=7, cf=(0.8, 0.5), layout="U2", a=16, k=18, foco_a=(0.5, 0.42), foco_k=(0.45, 0.5, 1.2)),
 dict(capa=15, cf=(0.5, 0.15), layout="U1", a=2, b=9, k=18, foco_a=(0.5, 0.3), foco_b=(0.45, 0.4, 1.3), foco_k=(0.45, 0.55, 1.4)),
]
def principal(lista=None, pref="uv"):
    for i, v in enumerate(lista or VARS, 1):
        v.update(id=f"{pref}{i:02d}", paleta=AC[(i - 1) % 6], **kk.COPY, sem_banner=False, duo=(0.9 if COR_ORIGINAL else 0.7), cap=(0.26 if COR_ORIGINAL else 0.34), feixe=(170 if COR_ORIGINAL else 120), cunha=(200 if COR_ORIGINAL else 170), deslocar=30, faixa=(120 if COR_ORIGINAL else 150))
        v.update(foco=v["cf"], adulto=v["a"], adulto2=v.get("b"), img_capa=adulto(v["capa"]), img_a=adulto(v["a"]), img_k=crianca(v["k"]))
        if v.get("b"): v["img_b"] = adulto(v["b"])
        kk.capa_ref(v).save(os.path.join(OUT, v["id"] + "-1-capa.png"))
        kk.card_unido(v).save(os.path.join(OUT, v["id"] + "-2-culto-e-kids.png"))
        fotos = [n for n in (v["capa"], v["a"], v.get("b")) if n]
        spec = {"id": v["id"], "formato": "carrossel_4x5", "slides": ["capa Quinta da Vitória + aviso do Culto Kids", "card único: culto + Culto Kids"],
                "paleta": v["paleta"], "regra_paleta": "base azul, acento varia (D-026)", "layout_card": v["layout"], "rodape": "Rua General Roca, 340 · Tijuca",
                "assuncao_a_confirmar": "Culto Kids na quinta, 19h30",
                "tratamento": "recorte + níveis + tom azul da marca + curva + vinheta (tratar_foto.py, D-029)",
                "imagem": {"uso": "foto", "origem": f"REF-G {fotos}; REF-I {v['k']} (crianças, fora do git)",
                           "pessoas": "adultos e crianças identificáveis",
                           "autorizacao": "adultos: pendente (P-21/P-13); crianças: declarada pelo social media, termo a anexar (RS-03)", "divulgacao_ia": False},
                "prova_interna": True}
        json.dump(spec, open(os.path.join(R, "projeto/pecas", v["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("ok", v["id"], fotos, v["k"])
if __name__ == "__main__": principal(VARS_B, "ud" if COR_ORIGINAL else "uw")
