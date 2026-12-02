#!/usr/bin/env python3
"""Congresso Jovem RESGATE v2: convidados recortados (sem fundo) + 3 variações.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_resgate_v2.py <dir_recortes> <dir_fundos> <saida_dir>"""
import sys, os, json, importlib.util
from PIL import Image, ImageDraw, ImageFilter, ImageChops
R = os.environ.get("CENTRAL_RAIZ", ".")
sp = importlib.util.spec_from_file_location("ca", os.path.join(R, "nucleo/render/compor_arte.py")); ca = importlib.util.module_from_spec(sp); sp.loader.exec_module(ca); ca.ROOT = R
A = os.path.join(R, "projeto/design/assets/resgate/")
J = json.load(open(os.path.join(R, "projeto/pecas/resgate-congresso-jovem.json"), encoding="utf-8"))["texto"]
RC, FD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1080, 1350
AM = (226, 245, 20, 255); BR = (255, 255, 255, 255); PR = (6, 14, 9, 255)

CORTE_X = {"mikaella": (0.30, 1.0), "demetrio": (0.0, 1.0)}
def recorte(nome, alt, prop=1.25, wmax=None):
    c = Image.open(os.path.join(RC, nome + ".png")).convert("RGBA")
    c = c.crop(c.getchannel("A").getbbox())
    a, b = CORTE_X.get(nome, (0, 1)); c = c.crop((int(c.width * a), 0, int(c.width * b), c.height)); c = c.crop(c.getchannel("A").getbbox())
    c = c.crop((0, 0, c.width, min(c.height, int(c.width * prop))))       # meio corpo
    k = alt / c.height
    if wmax and c.width * k > wmax: k = wmax / c.width
    return c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)

def adesivo(c, borda=7, cor=(255, 255, 255, 255), sombra=True):
    a = c.getchannel("A")
    big = Image.new("RGBA", (c.width + 2 * borda + 30, c.height + 2 * borda + 30), (0, 0, 0, 0))
    m = Image.new("L", big.size, 0); m.paste(a, (borda + 15, borda + 15))
    st = m.filter(ImageFilter.MaxFilter(2 * borda + 1)).point(lambda v: 255 if v > 40 else 0)
    if sombra:
        sh = Image.new("RGBA", big.size, (0, 0, 0, 160)); sh.putalpha(st.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .6)))
        big = Image.alpha_composite(big, ImageChops.offset(sh, 8, 10))
    lay = Image.new("RGBA", big.size, cor); lay.putalpha(st); big = Image.alpha_composite(big, lay)
    big.alpha_composite(c, (borda + 15, borda + 15)); return big

def base_inferior(c, fade=80):
    a = c.getchannel("A"); m = Image.new("L", c.size, 255)
    for k in range(fade): m.paste(int(255 * (1 - k / fade)), (0, c.height - fade + k, c.width, c.height - fade + k + 1))
    c.putalpha(ImageChops.multiply(a, m)); return c

def fundo(nome, escurecer=0.0, y=0):
    b = Image.open(os.path.join(FD, nome)).convert("RGB"); b = b.resize((W, int(b.height * W / b.width)), Image.LANCZOS)
    im = Image.new("RGBA", (W, H), (5, 12, 8, 255)); im.paste(b, (0, y))
    if escurecer: im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * escurecer))))
    return im

def luma_alpha(p, w, cor=(255, 255, 255)):
    p = Image.open(A + p).convert("RGB"); a = p.convert("L").point(lambda v: 0 if v < 110 else min(255, (v - 110) * 3))
    r = Image.new("RGBA", p.size, cor + (0,)); r.putalpha(a); return r.resize((w, int(w * p.height / p.width)), Image.LANCZOS)

def titulo(im, y, cor_resg=BR, cor_e=AM, tam=200, sombra=True, cx=W // 2):
    f = ca.F("pesada", tam); t = Image.new("RGBA", (1400, tam + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    w1 = d.textlength("RESGAT", font=f); d.text((10, 0), "RESGAT", font=f, fill=cor_resg); d.text((10 + w1, 0), "E", font=f, fill=cor_e)
    t = t.crop(t.getbbox()); k = .18
    t = t.transform((t.width + int(t.height * k), t.height), Image.AFFINE, (1, k, -t.height * k, 0, 1, 0), Image.BICUBIC)
    # textura de pincel: corrói as bordas com ruído
    n = Image.effect_noise(t.size, 90).convert("L").point(lambda v: 0 if v < 70 else 255).filter(ImageFilter.MinFilter(3))
    t.putalpha(ImageChops.multiply(t.getchannel("A"), ImageChops.lighter(n, t.getchannel("A").filter(ImageFilter.MinFilter(7)))))
    if t.width > 1010: t = t.resize((1010, int(t.height * 1010 / t.width)), Image.LANCZOS)
    if sombra:
        s = Image.new("RGBA", t.size, (0, 0, 0, 200)); s.putalpha(t.getchannel("A").point(lambda v: int(v * .8)))
        im.alpha_composite(s, (cx - t.width // 2 + 10, y + 12))
    im.alpha_composite(t, (cx - t.width // 2, y)); return y + t.height

def faixa(d, x0, y, x1, h, cor=AM): d.polygon([(x0 + 14, y), (x1 + 14, y), (x1 - 14, y + h), (x0 - 14, y + h)], fill=cor)

def tag(d, cx, y, l1, l2, cor=AM, txt=PR, wmax=210):
    f1 = ca.ajustar(d, l1, "rotulo", wmax, 16, 10); f2 = ca.ajustar(d, l2, "pesada", wmax, 21, 11)
    wd = max(d.textlength(l1, font=f1), d.textlength(l2, font=f2)) + 30
    faixa(d, cx - wd / 2, y, cx + wd / 2, 58, cor)
    ca.texto(d, (cx, y + 6), l1, f1, txt, ancora="c"); ca.texto(d, (cx, y + 28), l2, f2, txt, ancora="c")

ORD = ["demetrio", "mikaella", "eudis", "marcos", "ailson"]

def elenco(im, y_base, alt=430, alt_centro=500, passo=205, borda=True, tags_y=None, cor_tag=AM):
    xs = [W // 2 + (i - 2) * passo for i in range(5)]
    ordem = [0, 4, 1, 3, 2]                                    # centro por cima
    for i in ordem:
        a = alt_centro if i == 2 else alt
        c = base_inferior(recorte(ORD[i], a, 1.25, int(a * 0.62)), 70)
        c = adesivo(c) if borda else c
        im.alpha_composite(c, (xs[i] - c.width // 2, y_base - c.height + (22 if borda else 0)))
    d = ImageDraw.Draw(im, "RGBA")
    for i, (l1, l2) in enumerate(J["oradores"]):
        tag(d, xs[i], tags_y if tags_y else y_base - 10, l1, l2, cor_tag)

def info(im, y=1180, fundo_cor=(5, 12, 8, 235), cor=AM, extra="Ministério Kadosh · Peça teatral"):
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, y, W, H), fill=fundo_cor); d.line((0, y, W, y), fill=cor, width=4)
    ca.texto(d, (50, y + 30), "DATA", ca.F("rotulo", 22), BR, esp=4); ca.texto(d, (50, y + 58), J["data"], ca.F("pesada", 34), cor)
    d.line((290, y + 26, 290, y + 146), fill=(255, 255, 255, 110), width=2)
    ca.texto(d, (316, y + 26), "IGREJA DO NAZARENO CENTRAL DA TIJUCA", ca.F("rotulo", 22), BR)
    ca.texto(d, (316, y + 58), J["local"][2], ca.F("apoio", 22), BR)
    ca.texto(d, (316, y + 96), extra, ca.F("rotulo", 19), cor)
    d.line((790, y + 26, 790, y + 146), fill=(255, 255, 255, 110), width=2)
    ca.texto(d, (815, y + 62), J["instagram"], ca.F("pesada", 28), cor)

def cabecalho(im, y_t=70, cor_e=AM, cor_r=BR):
    im.alpha_composite(luma_alpha("logo-jni.png", 230), (34, 26)); lg = luma_alpha("logo-igreja.png", 175); im.alpha_composite(lg, (W - 34 - 175, 22))
    d = ImageDraw.Draw(im, "RGBA"); ca.texto(d, (W // 2, y_t), "CONGRESSO JOVEM", ca.F("pesada", 36), BR, ancora="c")

def pastores(im, x, y, alt=230):
    c = adesivo(base_inferior(recorte("pastores", alt, 9), 50), 6)
    im.alpha_composite(c, (x, y)); d = ImageDraw.Draw(im, "RGBA")
    tag(d, x + c.width // 2, y + c.height - 40, "PRA. CAROLINE E PR. JUDSON", "PASTORES", wmax=300)

def var_a():  # verde neon
    im = fundo("fundo-verde.png"); cabecalho(im)
    yb = titulo(im, 110, BR, AM, 215)
    d = ImageDraw.Draw(im, "RGBA"); faixa(d, 330, yb + 10, 750, 50, PR); ca.texto(d, (W // 2, yb + 18), J["versiculo"].upper(), ca.F("pesada", 28), AM, ancora="c")
    elenco(im, 935, 560, 650, 212)
    pastores(im, 30, 960, 190)
    d = ImageDraw.Draw(im, "RGBA")
    ca.texto(d, (1040, 1010), "MINISTÉRIO KADOSH", ca.F("pesada", 34), AM, ancora="r"); ca.texto(d, (1040, 990), "APRESENTAÇÃO", ca.F("rotulo", 18), BR, esp=3, ancora="r")
    ca.texto(d, (1040, 1080), "PEÇA TEATRAL", ca.F("pesada", 34), AM, ancora="r"); ca.texto(d, (1040, 1060), "APRESENTAÇÃO DE", ca.F("rotulo", 18), BR, esp=3, ancora="r")
    info(im); return im

def var_b():  # grunge + pincelada
    im = fundo("fundo-grunge.png", 0.0, -40); cabecalho(im)
    d = ImageDraw.Draw(im, "RGBA")
    yb = titulo(im, 190, BR, AM, 220, sombra=True)
    ca.texto(d, (W // 2, yb + 16), "“ELE NOS RESGATOU DO DOMÍNIO DAS TREVAS” · COLOSSENSES 1:13-14", ca.F("rotulo", 20), BR, esp=1, ancora="c")
    elenco(im, 1015, 600, 690, 212, borda=True, cor_tag=AM)
    pastores(im, 30, 1000 - 30, 150) if False else None
    info(im, 1180, extra="Pastores: Pra. Caroline e Pr. Judson · Kadosh · Peça"); return im

def var_c():  # alpinistas
    im = fundo("fundo-resgate-1.png", 0.0, 60)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for y in range(H): od.line((0, y, W, y), fill=(4, 10, 6, int(210 * max(0, (y - 640) / 560))) if y > 640 else (4, 10, 6, int(200 * max(0, 1 - y / 380))))
    im = Image.alpha_composite(im, ov); cabecalho(im)
    yb = titulo(im, 110, BR, AM, 215)
    d = ImageDraw.Draw(im, "RGBA"); faixa(d, 330, yb + 10, 750, 50); ca.texto(d, (W // 2, yb + 18), J["versiculo"].upper(), ca.F("pesada", 28), PR, ancora="c")
    elenco(im, 1150, 520, 600, 212, borda=False, tags_y=1100)
    info(im, 1180, extra="Pastores: Pra. Caroline e Pr. Judson · Kadosh · Peça"); return im

os.makedirs(OUT, exist_ok=True)
for nome, fn in [("A-verde", var_a), ("B-grunge", var_b), ("C-alpinistas", var_c)]:
    im = ca.grao(fn(), 7); im.convert("RGB").save(os.path.join(OUT, f"resgate-{nome}.png"), quality=95)
