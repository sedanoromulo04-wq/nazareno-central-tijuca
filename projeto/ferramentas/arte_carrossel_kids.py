#!/usr/bin/env python3
"""Carrossel oficial da Quinta da Vitória: slide 1 = capa; slide 2 = CARD DO CULTO KIDS com foto.
Regra de paleta (D-026): base sempre AZUL; as outras cores entram só como acento.
Fotos das crianças: fora do git (saidas/culto-kids-referencia/). Dia e horário do Kids: ASSUNÇÃO a confirmar.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_carrossel_kids.py [saida_dir]"""
import os, sys, json, importlib.util
from PIL import Image, ImageDraw, ImageFilter, ImageChops
R = os.environ.get("CENTRAL_RAIZ", ".")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "saidas/quinta-vitoria-unido")
os.makedirs(OUT, exist_ok=True)
sp = importlib.util.spec_from_file_location("cv", os.path.join(R, "projeto/ferramentas/arte_carrossel_vitoria.py"))
cv = importlib.util.module_from_spec(sp); sp.loader.exec_module(cv)
cv.foto = lambda n: n if isinstance(n, str) else __import__("glob").glob(os.path.join(R, f"projeto/design/referencias/REF-G-culto-quinta-{n:02d}-*.jpg"))[0]
W, H = cv.W, cv.H; hexc = cv.hexc; CREME = cv.CREME
K1 = os.path.join(R, "saidas/culto-kids-referencia/REF-I-culto-kids-01-turma-na-cozinha.jpg")
K2 = os.path.join(R, "saidas/culto-kids-referencia/REF-I-culto-kids-02-menino-hang-loose-sala.jpg")
for n in (K1, K2):
    if not os.path.exists(n): sys.exit("fotos do Culto Kids ausentes em saidas/culto-kids-referencia/")

# paletas AZUIS (medidas no print do perfil de referência) + acento
BASE_PETROLEO = dict(sombra="#02040E", meio="#0F4A63", alto="#AABDB4", topo="#6FA3A8", base="#050A14", brilho="#9FD6D2")
BASE_INDIGO = dict(sombra="#05061A", meio="#2D3969", alto="#A9B9DB", topo="#6F86C4", base="#060A1E", brilho="#9DB4F0")
BASE_ROYAL = dict(sombra="#030A24", meio="#1E4FD8", alto="#9DB8FF", topo="#3F6FE0", base="#030A24", brilho="#7FA0FF")
cv.PALETAS.update({
    "azul-ciano": dict(BASE_PETROLEO, acento="#7FE0D8"), "azul-lima": dict(BASE_PETROLEO, acento="#D6F56A"),
    "azul-ouro": dict(BASE_INDIGO, acento="#F0D39E"), "azul-coral": dict(BASE_INDIGO, acento="#FF8A6B"),
    "azul-amarelo": dict(BASE_ROYAL, acento="#FFD84A"), "azul-royal": dict(BASE_ROYAL, acento="#F2EEE3")})
for k in ("azul-ciano", "azul-lima", "azul-ouro", "azul-coral", "azul-amarelo", "azul-royal"): cv.FORCA[k] = 0.62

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
    A = Image.open(cv.foto(v["adulto"])).convert("RGB"); B = Image.open(cv.foto(v["adulto2"])).convert("RGB") if v.get("adulto2") else None
    k1, k2 = Image.open(K1).convert("RGB"), Image.open(K2).convert("RGB")
    lay = v["layout"]
    if lay == "U1":    # grande (adulto) + média (adulto) + pequena (criança) sobreposta
        cv.colar(im, A, 102, 136, 663, 855, 46, v.get("foco_a", (0.5, 0.5)))
        cv.colar(im, B, 790, 433, 240, 362, 40, v.get("foco_b", (0.5, 0.45, 1.3)))
        cv.colar(im, k1, 650, 816, 392, 434, 40, (0.35, 0.72, 2.0))
        d = ImageDraw.Draw(im, "RGBA")
        cv.texto(d, (140, 186), "LOUVOR · PALAVRA · COMUNHÃO", cv.sans(23, 400), CREME, esp=2)
        cv.texto(d, (150, 1030), "E TAMBÉM", cv.sans(38, 300), CREME)
        cv.texto(d, (150, 1076), "PARA AS CRIANÇAS,", cv.sans(38, 700), CREME)
        cv.texto(d, (150, 1122), "CULTO KIDS", cv.sans(38, 700), ac)
        cv.texto(d, (150, 1176), "19H30", cv.sans(38, 300), CREME)
        sel = (W - 58 - 150, 52, 150)
    elif lay == "U2":  # culto em cima, Kids embaixo, título à direita
        cv.colar(im, A, 70, 150, 940, 540, 50, v.get("foco_a", (0.5, 0.5)))
        cv.colar(im, k2, 70, 640, 520, 590, 46, (0.45, 0.42, 1.25))
        d = ImageDraw.Draw(im, "RGBA")
        cv.texto(d, (630, 760), "E TAMBÉM", cv.sans(34, 300), CREME)
        cv.texto(d, (630, 800), "Culto", cv.serif(124), CREME); cv.texto(d, (630, 925), "Kids", cv.serif(124), ac)
        cv.texto(d, (630, 1070), "PARA AS CRIANÇAS", cv.sans(30, 700), CREME)
        pilula(d, 790, 1130, "Quinta · 19h30", ac, cv.sans(32, 500))
        sel = (W - 58 - 110, 22, 110)
    else:              # U3: duas altas lado a lado, cada uma com sua etiqueta
        cv.texto(ImageDraw.Draw(im, "RGBA"), (70, 60), "Culto + Kids", cv.serif(150), CREME)
        cv.colar(im, A, 60, 300, 470, 840, 46, v.get("foco_a", (0.5, 0.5, 1.2)))
        cv.colar(im, k2, 550, 380, 470, 840, 46, (0.42, 0.45, 1.3))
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

def capa_unida(v):
    im = cv.capa(v).convert("RGBA"); p = cv.PALETAS[v["paleta"]]; d = ImageDraw.Draw(im, "RGBA")
    chip(d, W // 2, 262, "E TAMBÉM CULTO KIDS", hexc(p["acento"]), cv.sans(30, 600), ancora="c")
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
for v in VARS:
    v.update(COPY); v["sem_banner"] = False
    capa_unida(v).save(os.path.join(OUT, v["id"] + "-1-capa.png"))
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
