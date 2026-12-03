#!/usr/bin/env python3
"""Carrossel oficial da Quinta da Vitória: slide 1 = capa; slide 2 = CARD DO CULTO KIDS com foto.
Regra de paleta (D-026): base sempre AZUL; as outras cores entram só como acento.
Fotos das crianças: fora do git (saidas/culto-kids-referencia/). Dia e horário do Kids: ASSUNÇÃO a confirmar.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_carrossel_kids.py [saida_dir]"""
import os, sys, json, importlib.util
from PIL import Image, ImageDraw, ImageFilter, ImageChops
R = os.environ.get("CENTRAL_RAIZ", ".")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "saidas/quinta-vitoria-kids")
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

COPY = dict(linha1="QUINTA", ligacao="da", linha2="VITÓRIA", sub="toda quinta-feira", gigante="19H30")
VARS = [
 dict(id="kv1", paleta="azul-ciano", capa=15, foco=(0.5, 0.5), layout="A"),
 dict(id="kv2", paleta="azul-ouro", capa=13, foco=(0.5, 0.45), layout="B"),
 dict(id="kv3", paleta="azul-amarelo", capa=15, foco=(0.5, 0.4), layout="C"),
 dict(id="kv4", paleta="azul-lima", capa=7, foco=(0.42, 0.5), layout="B"),
 dict(id="kv5", paleta="azul-coral", capa=15, foco=(0.4, 0.5), layout="A"),
 dict(id="kv6", paleta="azul-royal", capa=13, foco=(0.5, 0.5), layout="C"),
]
for v in VARS:
    v.update(COPY); v["sem_banner"] = False
    cap = cv.capa(v); cap.save(os.path.join(OUT, v["id"] + "-1-capa.png"))
    card_kids(v).save(os.path.join(OUT, v["id"] + "-2-culto-kids.png"))
    rosto = v["capa"] not in cv.SEM_ROSTO
    spec = {"id": v["id"], "formato": "carrossel_4x5", "slides": ["capa Quinta da Vitória", "card Culto Kids com foto"], "paleta": v["paleta"],
            "regra_paleta": "base azul, outras cores só como acento (D-026)", "layout_card": v["layout"], "rodape": "Rua General Roca, 340 · Tijuca",
            "assuncao_a_confirmar": "Culto Kids na quinta, 19h30",
            "imagem": {"uso": "foto", "origem": "capa: REF-G; card: REF-I (crianças, fora do git)",
                       "pessoas": "capa " + ("com rosto" if rosto else "sem rosto") + "; card: crianças identificáveis",
                       "autorizacao": "capa: pendente (P-21/P-13)" if rosto else "capa: n/a; card: declarada pelo social media em 2026-12-03, termo a anexar (RS-03)",
                       "divulgacao_ia": False},
            "prova_interna": rosto}
    json.dump(spec, open(os.path.join(R, "projeto/pecas", v["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", v["id"])
