#!/usr/bin/env python3
"""Quinta da Vitória em carrossel de 2 slides (capa + colagem), a partir do PADRÃO de um post de referência:
capa = foto em duotone + título em serifa de alto contraste + horário gigante cortado na base;
slide 2 = colagem de 3 fotos em molduras arredondadas sobre degradê + bloco de texto.
Nada da imagem, do texto, do selo ou do endereço do post de referência é usado.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_carrossel_vitoria.py [saida_dir]"""
import os, sys, json, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps
R = os.environ.get("CENTRAL_RAIZ", ".")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "saidas/quinta-vitoria-carrossel")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
FD = os.path.join(R, "referencia/minha-empresa/motor-igreja/fontes/")
def serif(px): return ImageFont.truetype(FD + "Gloock-Regular.ttf", px)
def sans(px, peso=400):
    f = ImageFont.truetype(FD + "Outfit[wght].ttf", px); f.set_variation_by_axes([peso]); return f
def inter(px): return ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", px)
def foto(n):
    if isinstance(n, str): return n
    return glob.glob(os.path.join(R, f"projeto/design/referencias/REF-G-culto-quinta-{n:02d}-*.jpg"))[0]
def hexc(h, a=255): h = h.lstrip("#"); return (int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), a)
CREME = hexc("#F2EEE3")
SELO = Image.open(os.path.join(R, "projeto/design/assets/selo-provisorio.png")).convert("RGBA")
RODAPE = ["RUA GENERAL ROCA, 340.", "TIJUCA"]
SEM_ROSTO = {15}

PALETAS = {
 "petroleo": dict(sombra="#030A1C", meio="#0E4F6B", alto="#A9D4D0", topo="#6FA9AE", base="#040A1C", brilho="#9FD6D2"),
 "vinho":    dict(sombra="#14040A", meio="#6B1424", alto="#EBBBA3", topo="#BC5C60", base="#12040A", brilho="#F0A890"),
 "violeta":  dict(sombra="#060818", meio="#2B2A8C", alto="#B9B7F2", topo="#7276D6", base="#05061A", brilho="#A6A8F5"),
 "kids":     dict(sombra="#1F0A06", meio="#B3262B", alto="#F6D54A", topo="#F2C94C", base="#7A1218", brilho="#FFE27A"),
 "kidsazul": dict(sombra="#071433", meio="#1D4FB0", alto="#F6D54A", topo="#F6D54A", base="#0B1B4A", brilho="#FFE27A"),
 "ouro":     dict(sombra="#120C04", meio="#7A5418", alto="#F0D39E", topo="#D9AE62", base="#120C04", brilho="#F5D690"),
}

def cobrir(im, w, h, foco=(0.5, 0.5)):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int(min(max(foco[0] * im.width - w / 2, 0), im.width - w)); y = int(min(max(foco[1] * im.height - h / 2, 0), im.height - h))
    return im.crop((x, y, x + w, y + h))

FORCA = {'kids': 0.85, 'kidsazul': 0.85, 'petroleo': 0.62, 'vinho': 0.8, 'violeta': 0.7, 'ouro': 0.9}
def duotone(im, p, forca=0.62):
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    d = ImageOps.colorize(g, hexc(p["sombra"])[:3], hexc(p["alto"])[:3], mid=hexc(p["meio"])[:3])
    return Image.blend(im.convert("RGB"), d, forca)

def vazamento(p):
    """Vazamento de luz diagonal (canto inferior direito e borda esquerda), sem passar sob o título."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c = hexc(p["brilho"], 175)
    d.polygon([(560, 1350), (1080, 880), (1080, 1350)], fill=c)
    d.polygon([(0, 150), (120, 60), (330, 620), (0, 760)], fill=hexc(p["brilho"], 120))
    L = L.filter(ImageFilter.GaussianBlur(95))
    return L

def grao(im, forca=9):
    n = Image.effect_noise((W, H), 40).convert("L")
    n = ImageChops.subtract(n, Image.new("L", (W, H), 128)).point(lambda v: min(255, v * 2))
    ov = Image.new("RGBA", (W, H), (255, 255, 255, 0)); ov.putalpha(n.point(lambda v: int(v * forca / 40)))
    return Image.alpha_composite(im, ov)

def texto(d, xy, t, f, cor, esp=0, ancora="l"):
    x, y = xy
    w = d.textlength(t, font=f) + esp * max(len(t) - 1, 0)
    if ancora == "c": x -= w / 2
    elif ancora == "r": x -= w
    if not esp: d.text((x, y), t, font=f, fill=cor); return
    for ch in t: d.text((x, y), ch, font=f, fill=cor); x += d.textlength(ch, font=f) + esp

def banner(im, rosto):
    if rosto:
        d = ImageDraw.Draw(im, "RGBA"); d.rectangle((0, 0, W, 34), fill=(200, 20, 20, 225))
        texto(d, (W // 2, 6), "PROVA INTERNA · AUTORIZAÇÃO DE IMAGEM PENDENTE", inter(20), (255, 255, 255, 255), esp=3, ancora="c")

def capa(v):
    p = PALETAS[v["paleta"]]
    im = duotone(cobrir(Image.open(foto(v["capa"])).convert("RGB"), W, H, v.get("foco", (0.5, 0.45))), p, v.get("forca", FORCA[v["paleta"]])).convert("RGBA")
    # foto clara demais é escurecida até a luminância média ficar baixa (contraste do título)
    lum = sum(ImageOps.grayscale(im.convert("RGB")).resize((64, 80)).getdata()) / (64 * 80 * 255)
    if lum > 0.30: im = Image.blend(Image.new("RGBA", (W, H), hexc(p["sombra"])), im, 0.30 / lum)
    # escurece o topo e a faixa do título para o texto ler; a luz fica nos cantos
    sc = Image.new("L", (1, H)); [sc.putpixel((0, y), int(150 * (1 - y / 900)) if y < 900 else 0) for y in range(H)]
    ov = Image.new("RGBA", (W, H), hexc(p["sombra"], 255)); ov.putalpha(sc.resize((W, H))); im = Image.alpha_composite(im, ov)
    im = Image.alpha_composite(im, vazamento(p))
    # horário gigante cortado na base
    GIG = v.get("gigante", "19H30")
    if GIG:
        big = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
        px = 400
        GIG = v.get("gigante", "19H30")
        while GIG and sans(px, 330).getlength(GIG) < 1190: px += 8
        fb = sans(px, 330); bb = bd.textbbox((0, 0), GIG, font=fb); wb = bb[2] - bb[0]
        bd.text(((W - wb) / 2 - bb[0], 1105 - bb[1]), GIG, font=fb, fill=hexc(p["alto"], 92))
        im = Image.alpha_composite(im, big)
    d = ImageDraw.Draw(im, "RGBA")
    im.alpha_composite(SELO.resize((132, 132), Image.LANCZOS), (58, 70))
    for i, ln in enumerate(RODAPE): texto(d, (W - 58, 82 + i * 34), ln, sans(25, 500), CREME, ancora="r")
    # título: serifa de alto contraste em duas linhas com "da" miúdo entre elas
    cx = W // 2
    def ajusta(t, maxw, px=360):
        while serif(px).getlength(t) > maxw: px -= 4
        return serif(px)
    esc = v.get("escala", 1.0)
    f1 = ajusta(v["linha1"], 900 * esc); f2 = ajusta(v["linha2"], 1000 * esc)
    b1 = d.textbbox((0, 0), v["linha1"], font=f1); b2 = d.textbbox((0, 0), v["linha2"], font=f2)
    topo = v.get("topo", 430); gap = 46
    texto(d, (cx, topo - b1[1]), v["linha1"], f1, CREME, ancora="c")
    y2 = topo + (b1[3] - b1[1]) + gap
    texto(d, (cx, y2 - b2[1]), v["linha2"], f2, CREME, ancora="c")
    fl = serif(64); bl = d.textbbox((0, 0), v["ligacao"], font=fl)
    texto(d, (cx, topo + (b1[3] - b1[1]) + gap / 2 - (bl[1] + bl[3]) / 2), v["ligacao"], fl, hexc(p["acento"]) if "acento" in p else CREME, ancora="c")
    ysub = y2 + (b2[3] - b2[1]) + 36
    texto(d, (cx, ysub), v["sub"], sans(78, 480), hexc(p["acento"]) if "acento" in p else CREME, ancora="c")
    im = grao(im)
    banner(im, v["capa"] not in SEM_ROSTO and not v.get("sem_banner"))
    return im.convert("RGB")

def moldura(im, caixa, raio=44, sombra=True):
    x0, y0, x1, y1 = caixa; w, h = x1 - x0, y1 - y0
    return im, (x0, y0, w, h, raio)

def colar(base, ph, x, y, w, h, raio, foco):
    if len(foco) == 3:  # (fx, fy, zoom): recorta antes de cobrir
        cw, ch = int(ph.width / foco[2]), int(ph.height / foco[2])
        x0 = int(min(max(foco[0] * ph.width - cw / 2, 0), ph.width - cw)); y0 = int(min(max(foco[1] * ph.height - ch / 2, 0), ph.height - ch))
        ph = ph.crop((x0, y0, x0 + cw, y0 + ch)); foco = (0.5, 0.5)
    f = cobrir(ph, w, h, foco).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=raio, fill=255)
    sh = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (60, 66, 60 + w, 66 + h), m)
    sh = sh.filter(ImageFilter.GaussianBlur(26)); base.alpha_composite(sh, (x - 60, y - 60))
    base.paste(f, (x, y), m)

def slide2(v):
    p = PALETAS[v["paleta"]]
    g = Image.new("RGB", (1, H))
    ct, cb = hexc(p["topo"])[:3], hexc(p["base"])[:3]
    for y in range(H):
        t = min(1, max(0, (y - 120) / 1000)) ** 0.85
        g.putpixel((0, y), tuple(int(ct[i] + (cb[i] - ct[i]) * t) for i in range(3)))
    im = g.resize((W, H)).convert("RGBA")
    im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    ph = [Image.open(foto(n)).convert("RGB") for n in v["colagem"]]
    colar(im, ph[0], 102, 136, 663, 855, 46, v["focos"][0])
    gt = Image.new("L", (663, 150)); [gt.paste(int(190 * (1 - y / 150) ** 1.4), (0, y, 663, y + 1)) for y in range(150)]
    mk = Image.new("L", (663, 855), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 662, 854), radius=46, fill=255)
    top = Image.new("L", (663, 855), 0); top.paste(gt, (0, 0)); sb = Image.new("RGBA", (663, 855), (0, 0, 0, 255)); sb.putalpha(ImageChops.multiply(top, mk))
    im.alpha_composite(sb, (102, 136))
    colar(im, ph[1], 790, 433, 240, 362, 40, v["focos"][1])
    colar(im, ph[2], 650, 816, 392, 434, 40, v["focos"][2])
    d = ImageDraw.Draw(im, "RGBA")
    texto(d, (140, 186), v["legenda"], sans(23, 400), CREME, esp=2)
    im.alpha_composite(SELO.resize((150, 150), Image.LANCZOS), (W - 58 - 150, 52))
    y = 1030
    texto(d, (254, y), v["t1"], sans(40, 300), CREME); y += 50
    for ln in v["t2"]:
        texto(d, (254, y), ln, sans(40, 700), CREME); y += 50
    texto(d, (254, y + 6), v["t3"], sans(40, 300), CREME)
    im = grao(im, 7)
    banner(im, any(n not in SEM_ROSTO for n in v["colagem"]) and not v.get("sem_banner"))
    return im.convert("RGB")

def principal():
    VARS = [  # capa: só foto sem rosto sob o título (costas, palco); rostos ficam na colagem do slide 2
     dict(id="qvc1", paleta="petroleo", capa=15, foco=(0.5, 0.5), colagem=[13, 16, 3], focos=[(0.5, 0.5), (0.5, 0.45), (0.5, 0.45)]),
     dict(id="qvc2", paleta="petroleo", capa=13, foco=(0.5, 0.45), colagem=[15, 4, 10], focos=[(0.5, 0.55), (0.45, 0.45), (0.5, 0.45)]),
     dict(id="qvc3", paleta="vinho", capa=7, foco=(0.42, 0.5), colagem=[2, 4, 12], focos=[(0.55, 0.3), (0.45, 0.4), (0.5, 0.4)]),
     dict(id="qvc4", paleta="vinho", capa=13, foco=(0.5, 0.5), colagem=[9, 16, 5], focos=[(0.35, 0.4), (0.5, 0.45), (0.4, 0.3)]),
     dict(id="qvc5", paleta="violeta", capa=7, foco=(0.78, 0.5), colagem=[5, 4, 15], focos=[(0.4, 0.4), (0.45, 0.45), (0.5, 0.5)]),
     dict(id="qvc6", paleta="ouro", capa=15, foco=(0.5, 0.45), colagem=[11, 10, 13], focos=[(0.5, 0.3), (0.5, 0.42), (0.45, 0.5)]),
    ]
    COPY = dict(linha1="QUINTA", ligacao="da", linha2="VITÓRIA", sub="toda quinta-feira",
                legenda="LOUVOR · PALAVRA · COMUNHÃO", t1="ESTA QUINTA,", t2=["VEM ADORAR", "COM A GENTE"], t3="19H30")
    for v in VARS:
        v.update(COPY)
        a, b = capa(v), slide2(v)
        a.save(os.path.join(OUT, v["id"] + "-1-capa.png")); b.save(os.path.join(OUT, v["id"] + "-2-colagem.png"))
        ns = [v["capa"]] + v["colagem"]; sem = all(n in SEM_ROSTO for n in ns)
        spec = {"id": v["id"], "familia": "F+K (carrossel de 2 slides)", "formato": "carrossel_4x5", "paleta": v["paleta"],
                "rodape": "Rua General Roca, 340 · Tijuca",
                "textos": {k: v[k] for k in ("linha1", "ligacao", "linha2", "sub", "legenda", "t1", "t2", "t3")},
                "imagem": {"uso": "foto", "origem": "fotos de culto enviadas pelo dono em 2026-12-03 (REF-G)",
                           "pessoas": "de costas/sem rosto" if sem else "rosto visível",
                           "autorizacao": "n/a" if sem else "pendente (P-21/P-13)", "divulgacao_ia": False,
                           "arquivos": [os.path.basename(foto(n)) for n in ns]},
                "referencia_de_padrao": "carrossel de 2 slides do perfil de referência (post enviado pelo dono em 2026-12-03); só o padrão, nada do conteúdo",
                "prova_interna": not sem}
        json.dump(spec, open(os.path.join(R, "projeto/pecas", v["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("ok", v["id"])


if __name__ == "__main__":
    principal()
