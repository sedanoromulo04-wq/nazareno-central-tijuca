#!/usr/bin/env python3
"""Carrossel oficial da Quinta da Vitória: slide 1 = capa; slide 2 = CARD DO CULTO KIDS com foto.
Regra de paleta (D-026): base sempre AZUL; as outras cores entram só como acento.
Fotos das crianças: fora do git (saidas/culto-kids-referencia/). Dia e horário do Kids: ASSUNÇÃO a confirmar.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_carrossel_kids.py [saida_dir]"""
import os, sys, json, importlib.util
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
R = os.environ.get("CENTRAL_RAIZ", ".")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "saidas/quinta-vitoria-unido")
os.makedirs(OUT, exist_ok=True)
sp = importlib.util.spec_from_file_location("cv", os.path.join(R, "projeto/ferramentas/arte_carrossel_vitoria.py"))
cv = importlib.util.module_from_spec(sp); sp.loader.exec_module(cv)
cv.foto = lambda n: n if isinstance(n, str) else __import__("glob").glob(os.path.join(R, f"projeto/design/referencias/REF-G-culto-quinta-{n:02d}-*.jpg"))[0]
FD = os.path.join(R, "referencia/minha-empresa/motor-igreja/fontes/")
from PIL import ImageFont
cv.serif = lambda px: ImageFont.truetype(FD + "Prata-Regular.ttf", px)                     # título: igual ao da referência (serifa larga de alto contraste)
_PESO = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "SemiBold"}
cv.sans = lambda px, peso=400: ImageFont.truetype(FD + f"Poppins-{_PESO[min(_PESO, key=lambda k: abs(k - peso))]}.ttf", px)
W, H = cv.W, cv.H; hexc = cv.hexc; CREME = cv.CREME
K1 = os.path.join(R, "saidas/culto-kids-referencia/REF-I-culto-kids-01-turma-na-cozinha.jpg")
K2 = os.path.join(R, "saidas/culto-kids-referencia/REF-I-culto-kids-02-menino-hang-loose-sala.jpg")
for n in (K1, K2):
    if not os.path.exists(n): sys.exit("fotos do Culto Kids ausentes em saidas/culto-kids-referencia/")

# paletas: a base é a MESMA da capa de referência (medida no print); só o acento varia
REF = dict(sombra="#02040F", meio="#223949", alto="#9DB5B0", topo="#6E9AA2", base="#030B1C", brilho="#AEBFB4")
for nome, ac in {"azul-ciano": "#7FE0D8", "azul-ouro": "#F0D39E", "azul-amarelo": "#FFD84A", "azul-lima": "#D6F56A", "azul-coral": "#FF8A6B", "azul-royal": "#F2EEE3"}.items():
    cv.PALETAS[nome] = dict(REF, acento=ac)
CREME = hexc("#EDECE1"); cv.CREME = CREME

def fundo_grad(p):
    g = Image.new("RGB", (1, H)); ct, cb = hexc(p["topo"])[:3], hexc(p["base"])[:3]
    for y in range(H):
        t = min(1, max(0, (y - 120) / 1000)) ** 0.85
        g.putpixel((0, y), tuple(int(ct[i] + (cb[i] - ct[i]) * t) for i in range(3)))
    return g.resize((W, H)).convert("RGBA")

def pilula(d, cx, y, t, cor, f):
    w = d.textlength(t, font=f) + 5 * (len(t) - 1)
    d.rounded_rectangle((cx - w / 2 - 38, y - 14, cx + w / 2 + 38, y + 66), radius=40, outline=cor, width=3)
    cv.texto(d, (cx, y + 4), t, f, cor, esp=5, ancora="c")

def card_kids(v):
    p = cv.PALETAS[v["paleta"]]; ac = hexc(p["acento"]); im = fundo_grad(p)
    ph1, ph2 = Image.open(K1).convert("RGB"), Image.open(K2).convert("RGB")
    lay = v["layout"]; d = ImageDraw.Draw(im, "RGBA")
    if lay == "A":   # colagem em molduras, como o padrão do slide 2 de referência
        cv.texto(d, (102, 52), "Culto Kids", cv.serif(96), CREME)
        cv.colar(im, ph1, 102, 190, 663, 800, 46, (0.5, 0.55))
        cv.colar(im, ph2, 790, 470, 240, 340, 40, (0.45, 0.4, 1.5))
        cv.colar(im, ph1, 650, 850, 392, 400, 40, (0.33, 0.72, 2.2))
        d = ImageDraw.Draw(im, "RGBA")
        cv.texto(d, (254, 1030), "ESTA QUINTA,", cv.sans(40, 300), CREME)
        cv.texto(d, (254, 1080), "TRAGA A", cv.sans(40, 700), CREME); cv.texto(d, (254, 1130), "CRIANÇADA", cv.sans(40, 700), ac)
        cv.texto(d, (254, 1186), "19H30", cv.sans(40, 300), CREME)
    elif lay == "B":  # foto grande + título grande
        cv.colar(im, ph1, 70, 200, 940, 650, 50, (0.5, 0.5))
        cv.colar(im, ph2, 690, 250, 300, 380, 44, (0.45, 0.35, 1.3))
        d = ImageDraw.Draw(im, "RGBA")
        cv.texto(d, (70, 872), "Culto", cv.serif(190), CREME); cv.texto(d, (70, 1030), "Kids", cv.serif(190), ac)
        cv.texto(d, (560, 1060), "CRIANÇAS DE", cv.sans(34, 300), CREME); cv.texto(d, (560, 1106), "TODAS AS IDADES", cv.sans(34, 700), CREME)
        pilula(d, 815, 1176, "Quinta · 19h30", ac, cv.sans(36, 500))
    else:             # C: título no topo, duas fotos escalonadas
        cv.texto(d, (70, 70), "Culto", cv.serif(190), CREME); cv.texto(d, (70, 235), "Kids", cv.serif(190), ac)
        cv.colar(im, ph1, 60, 470, 480, 700, 46, (0.55, 0.55, 1.5))
        cv.colar(im, ph2, 560, 540, 460, 700, 46, (0.45, 0.5, 1.2))
        d = ImageDraw.Draw(im, "RGBA")
        cv.texto(d, (W - 70, 150), "ESTA QUINTA,", cv.sans(34, 300), CREME, ancora="r")
        cv.texto(d, (W - 70, 196), "TRAGA A CRIANÇADA", cv.sans(34, 700), CREME, ancora="r")
        cv.texto(d, (W - 70, 242), "19H30", cv.sans(34, 700), ac, ancora="r")
    d = ImageDraw.Draw(im, "RGBA")
    if lay != "C": im.alpha_composite(cv.SELO.resize((150, 150), Image.LANCZOS), (W - 58 - 150, 40))
    else: im.alpha_composite(cv.SELO.resize((96, 96), Image.LANCZOS), (W - 58 - 96, 26))
    cv.texto(d, (W // 2, 1300), "RUA GENERAL ROCA, 340 · TIJUCA", cv.inter(22), CREME, esp=6, ancora="c")
    return cv.grao(im, 7).convert("RGB")

def chip(d, x, y, t, cor, f, ancora="l"):
    w = d.textlength(t, font=f) + 4 * (len(t) - 1)
    if ancora == "c": x -= (w + 56) / 2
    d.rounded_rectangle((x, y, x + w + 56, y + 62), radius=31, fill=hexc("#050A14", 215), outline=cor, width=3)
    cv.texto(d, (x + 28, y + 12), t, f, cor, esp=4)

def card_unido(v):
    """Slide 2: culto normal + Culto Kids no MESMO card (padrão do slide 2 de referência)."""
    p = cv.PALETAS[v["paleta"]]; ac = hexc(p["acento"]); im = fundo_grad(p)
    A = v.get("img_a") or Image.open(cv.foto(v["adulto"])).convert("RGB"); B = v.get("img_b") or (Image.open(cv.foto(v["adulto2"])).convert("RGB") if v.get("adulto2") else None)
    k1 = k2 = v.get("img_k"); k1 = k1 or Image.open(K1).convert("RGB"); k2 = k2 or Image.open(K2).convert("RGB")
    lay = v["layout"]
    if lay == "U1":    # grande (adulto) + média (adulto) + pequena (criança) sobreposta
        cv.colar(im, A, 102, 136, 663, 855, 46, v.get("foco_a", (0.5, 0.5)))
        cv.colar(im, B, 790, 433, 240, 362, 40, v.get("foco_b", (0.5, 0.45, 1.3)))
        cv.colar(im, k1, 650, 816, 392, 434, 40, v.get("foco_k", (0.35, 0.72, 2.0)))
        d = ImageDraw.Draw(im, "RGBA")
        cv.texto(d, (140, 186), "LOUVOR · PALAVRA · COMUNHÃO", cv.sans(23, 400), CREME, esp=2)
        cv.texto(d, (150, 1030), "E TAMBÉM", cv.sans(38, 300), CREME)
        cv.texto(d, (150, 1076), "PARA AS CRIANÇAS,", cv.sans(38, 700), CREME)
        cv.texto(d, (150, 1122), "CULTO KIDS", cv.sans(38, 700), ac)
        cv.texto(d, (150, 1176), "19H30", cv.sans(38, 300), CREME)
        sel = (W - 58 - 150, 52, 150)
    elif lay == "U2":  # culto em cima, Kids embaixo, título à direita
        cv.colar(im, A, 70, 150, 940, 540, 50, v.get("foco_a", (0.5, 0.5)))
        cv.colar(im, k2, 70, 640, 520, 590, 46, v.get("foco_k", (0.45, 0.42, 1.25)))
        d = ImageDraw.Draw(im, "RGBA")
        cv.texto(d, (630, 760), "E TAMBÉM", cv.sans(34, 300), CREME)
        cv.texto(d, (630, 800), "Culto", cv.serif(124), CREME); cv.texto(d, (630, 925), "Kids", cv.serif(124), ac)
        cv.texto(d, (630, 1070), "PARA AS CRIANÇAS", cv.sans(30, 700), CREME)
        pilula(d, 790, 1130, "Quinta · 19h30", ac, cv.sans(32, 500))
        sel = (W - 58 - 110, 22, 110)
    else:              # U3: duas altas lado a lado, cada uma com sua etiqueta
        cv.texto(ImageDraw.Draw(im, "RGBA"), (70, 60), "Culto + Kids", cv.serif(150), CREME)
        cv.colar(im, A, 60, 300, 470, 840, 46, v.get("foco_a", (0.5, 0.5, 1.2)))
        cv.colar(im, k2, 550, 380, 470, 840, 46, v.get("foco_k", (0.42, 0.45, 1.3)))
        d = ImageDraw.Draw(im, "RGBA")
        chip(d, 90, 1050, "CULTO", CREME, cv.sans(28, 600)); chip(d, 580, 1130, "CULTO KIDS", ac, cv.sans(28, 600))
        cv.texto(d, (70, 232), "ESTA QUINTA, 19H30", cv.sans(32, 500), ac)
        sel = (W - 58 - 100, 30, 100)
    d = ImageDraw.Draw(im, "RGBA")
    im.alpha_composite(cv.SELO.resize((sel[2], sel[2]), Image.LANCZOS), (sel[0], sel[1]))
    cv.texto(d, (W // 2, 1300), "RUA GENERAL ROCA, 340 · TIJUCA", cv.inter(22), CREME, esp=6, ancora="c")
    im = cv.grao(im, 7)
    cv.banner(im, any(n not in cv.SEM_ROSTO for n in (v["adulto"], v.get("adulto2")) if n))
    return im.convert("RGB")

def capa_ref(v):
    """Capa no desenho da referência: foto azul escura, feixe de luz à esquerda, cunha verde-água embaixo à direita,
    título em serifa larga com 'da' miúdo entre as linhas, subtítulo em sans e horário gigante escuro e translúcido."""
    p = cv.PALETAS[v["paleta"]]; ac = hexc(p["acento"])
    ph = cv.cobrir(v.get("img_capa") or Image.open(cv.foto(v["capa"])).convert("RGB"), W, H, v.get("foco", (0.5, 0.45)))
    im = cv.duotone(ph, p, v.get("duo", 1.0)).convert("RGBA")
    lum = sum(ImageOps.grayscale(im.convert("RGB")).resize((64, 80)).getdata()) / (64 * 80 * 255)
    cap = v.get("cap", 0.15)
    if lum > cap: im = Image.blend(Image.new("RGBA", (W, H), hexc(p["sombra"])), im, cap / lum)
    if v.get("faixa"):   # sombra suave atrás do título: a foto aparece, o texto não briga com ela
        import math
        g = Image.new("L", (1, H), 0)
        for y in range(H):
            t = (y - 400) / 820
            if 0 < t < 1: g.putpixel((0, y), int(v["faixa"] * math.sin(math.pi * t) ** 0.8))
        sh = Image.new("RGBA", (W, H), hexc(p["sombra"])); sh.putalpha(g.resize((W, H))); im = Image.alpha_composite(im, sh)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    ld.polygon([(0, 330), (250, 300), (470, 1130), (0, 1240)], fill=hexc("#6FA9BC", v.get("feixe", 235)))          # feixe à esquerda
    L = L.filter(ImageFilter.GaussianBlur(85)); im = Image.alpha_composite(im, L)
    W2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); wd = ImageDraw.Draw(W2)
    wd.polygon([(330, 1450), (1160, 590), (1160, 1450)], fill=hexc(p["brilho"], v.get("cunha", 235)))               # cunha de luz
    W2 = W2.filter(ImageFilter.GaussianBlur(120)); im = Image.alpha_composite(im, W2)
    # horário gigante: escuro e translúcido, cortado na base
    big = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(big); px = 300
    while ImageFont.truetype(FD + "Poppins-Light.ttf", px).getlength("19H30") < 1215: px += 10
    fb = ImageFont.truetype(FD + "Poppins-Light.ttf", px); bb = bd.textbbox((0, 0), "19H30", font=fb)
    bd.text((-bb[0] - v.get("deslocar", 62), 1115 - bb[1]), "19H30", font=fb, fill=hexc("#2A434F", 205))
    im = Image.alpha_composite(im, big); d = ImageDraw.Draw(im, "RGBA")
    im.alpha_composite(cv.SELO.resize((150, 150), Image.LANCZOS), (58, 60))
    for i, ln in enumerate(["RUA GENERAL ROCA, 340.", "TIJUCA – RJ"]): cv.texto(d, (W - 58, 62 + i * 34), ln, cv.sans(25, 500), CREME, ancora="r")
    # título
    def ajusta(t, alvo, esp):
        px = 420
        while (cv.serif(px).getlength(t) + esp * (len(t) - 1)) > alvo: px -= 4
        return cv.serif(px)
    def tt(xy, t, f, cor, esp, st=2):   # texto com contorno fino na mesma cor: engrossa a serifa como na referência
        x, y = xy; w = sum(d.textlength(ch, font=f) for ch in t) + esp * (len(t) - 1); x -= w / 2
        for ch in t:
            d.text((x, y), ch, font=f, fill=cor, stroke_width=st, stroke_fill=cor); x += d.textlength(ch, font=f) + esp
    cx = W // 2; e1, e2 = -4, 18
    f1 = ajusta("QUINTA", 810, e1); f2 = ajusta("VITÓRIA", 930, e2)
    b1 = d.textbbox((0, 0), "QUINTA", font=f1); b2 = d.textbbox((0, 0), "VITÓRIA", font=f2)
    top = v.get("topo", 470); gap = 20
    tt((cx, top - b1[1]), "QUINTA", f1, CREME, e1)
    y2 = top + (b1[3] - b1[1]) + gap
    tt((cx, y2 - b2[1]), "VITÓRIA", f2, CREME, e2)
    fl = cv.serif(58); bl = d.textbbox((0, 0), "da", font=fl); yc = top + (b1[3] - b1[1]) + gap / 2 - (bl[1] + bl[3]) / 2
    for dx in range(-5, 6, 5):
        for dy in range(-5, 6, 5): cv.texto(d, (cx + dx, yc + dy), "da", fl, hexc(p["sombra"], 255), ancora="c")   # halo escuro, como na referência
    cv.texto(d, (cx, yc), "da", fl, CREME, ancora="c")
    ysub = y2 + (b2[3] - b2[1]) + 34
    cv.texto(d, (cx, ysub), "quinta-feira", cv.sans(76, 600), CREME, ancora="c")
    chip(d, W // 2, 322, "E TAMBÉM CULTO KIDS", ac, cv.sans(26, 500), ancora="c")
    im = cv.grao(im, 7)
    cv.banner(im, v["capa"] not in cv.SEM_ROSTO)
    return im.convert("RGB")

COPY = dict(linha1="QUINTA", ligacao="da", linha2="VITÓRIA", sub="toda quinta-feira", gigante="19H30")
VARS = [
 dict(id="ku1", paleta="azul-ciano", capa=15, foco=(0.5, 0.5), layout="U1", adulto=5, adulto2=16, foco_a=(0.4, 0.4), foco_b=(0.5, 0.45, 1.3)),
 dict(id="ku2", paleta="azul-ouro", capa=13, foco=(0.5, 0.45), layout="U2", adulto=15, foco_a=(0.5, 0.55)),
 dict(id="ku3", paleta="azul-amarelo", capa=15, foco=(0.5, 0.4), layout="U3", adulto=13, foco_a=(0.45, 0.5, 1.15)),
 dict(id="ku4", paleta="azul-lima", capa=7, foco=(0.42, 0.5), layout="U1", adulto=9, adulto2=4, foco_a=(0.35, 0.4), foco_b=(0.5, 0.42, 1.2)),
 dict(id="ku5", paleta="azul-coral", capa=15, foco=(0.4, 0.5), layout="U2", adulto=7, foco_a=(0.3, 0.5)),
 dict(id="ku6", paleta="azul-royal", capa=13, foco=(0.5, 0.5), layout="U3", adulto=14, foco_a=(0.5, 0.5, 1.2)),
]
def principal():
  for v in VARS:
      v.update(COPY); v["sem_banner"] = False
      capa_ref(v).save(os.path.join(OUT, v["id"] + "-1-capa.png"))
      card_unido(v).save(os.path.join(OUT, v["id"] + "-2-culto-e-kids.png"))
      rosto = v["capa"] not in cv.SEM_ROSTO
      spec = {"id": v["id"], "formato": "carrossel_4x5", "slides": ["capa Quinta da Vitória + aviso do Culto Kids", "card único: culto normal + Culto Kids com fotos"], "paleta": v["paleta"],
              "regra_paleta": "base azul, outras cores só como acento (D-026)", "layout_card": v["layout"], "rodape": "Rua General Roca, 340 · Tijuca",
              "assuncao_a_confirmar": "Culto Kids na quinta, 19h30",
              "imagem": {"uso": "foto", "origem": "capa: REF-G; card: REF-I (crianças, fora do git)",
                         "pessoas": "adultos com rosto no card; crianças identificáveis",
                         "autorizacao": "fotos de adultos: pendente (P-21/P-13); crianças: declarada pelo social media em 2026-12-03, termo a anexar (RS-03)",
                         "divulgacao_ia": False},
              "prova_interna": True}
      json.dump(spec, open(os.path.join(R, "projeto/pecas", v["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
      print("ok", v["id"])

if __name__ == "__main__": principal()
