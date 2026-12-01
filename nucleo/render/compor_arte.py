#!/usr/bin/env python3
"""Compõe uma arte estática a partir de uma spec JSON: fundo (sem texto) + texto por código.
Uso: compor_arte.py spec.json fundo.png saida.png
Regra: o modelo de imagem só faz fundo; todo texto é composto aqui (docs/ARTES.md)."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H = 1080, 1350
FONTS = {
    "titulo": "referencia/minha-empresa/motor-igreja/fontes/Anton-Regular.ttf",
    "pesada": "referencia/minha-empresa/motor-igreja/fontes/ArchivoBlack-Regular.ttf",
    "serif_i": "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
    "serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "rotulo": "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
    "apoio": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
}
ROOT = os.environ.get("CENTRAL_RAIZ", ".")

def F(nome, px):
    p = FONTS[nome]
    return ImageFont.truetype(p if p.startswith("/") else os.path.join(ROOT, p), px)

def hexc(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

def largura(d, t, f, esp=0):
    return d.textlength(t, font=f) + esp * max(len(t) - 1, 0)

def texto(d, xy, t, f, cor, esp=0, ancora="l"):
    x, y = xy
    w = largura(d, t, f, esp)
    if ancora == "c": x -= w / 2
    elif ancora == "r": x -= w
    if esp == 0:
        d.text((x, y), t, font=f, fill=cor); return
    for ch in t:
        d.text((x, y), ch, font=f, fill=cor); x += d.textlength(ch, font=f) + esp

def ajustar(d, t, nome, max_w, max_px, min_px=24, esp=0):
    px = max_px
    while px > min_px and largura(d, t, F(nome, px), esp) > max_w: px -= 2
    return F(nome, px)

def quebrar(d, t, f, max_w):
    linhas, atual = [], ""
    for p in t.split():
        c = (atual + " " + p).strip()
        if largura(d, c, f) <= max_w: atual = c
        else: linhas.append(atual); atual = p
    if atual: linhas.append(atual)
    return linhas

def fundo(path, spec):
    im = Image.open(path).convert("RGB")
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - W) // 2; y = int((im.height - H) * spec.get("ancora_y", 0.5))
    im = im.crop((x, y, x + W, y + H)).convert("RGBA")
    if spec.get("espelhar"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im

def degrade_base(im, de=0.45, ate=1.0, alfa=0.82, cor=(0, 0, 0)):
    g = Image.new("L", (1, H))
    for y in range(H):
        t = (y / H - de) / (ate - de)
        g.putpixel((0, y), int(255 * alfa * max(0, min(1, t)) ** 1.3))
    g = g.resize((W, H))
    ov = Image.new("RGBA", (W, H), cor + (255,)); ov.putalpha(g)
    return Image.alpha_composite(im, ov)

def grao(im, forca=10):
    import random
    random.seed(7)
    n = Image.effect_noise((W, H), 40).convert("L")
    n = ImageChops.subtract(n, Image.new("L", (W, H), 128)).point(lambda v: min(255, v * 2))
    ov = Image.new("RGBA", (W, H), (255, 255, 255, 0)); ov.putalpha(n.point(lambda v: int(v * forca / 40)))
    return Image.alpha_composite(im, ov)

def selo(d, cx, y, cor):
    texto(d, (cx, y), "IGREJA DO NAZARENO", F("rotulo", 26), cor, esp=7, ancora="c")
    texto(d, (cx, y + 36), "T I J U C A", F("apoio", 22), cor, esp=6, ancora="c")

def faixa_horario(d, cx, y, dia, hora, cor, cor_fundo=None):
    t = f"{dia}  ·  {hora}"
    f = F("rotulo", 40); w = largura(d, t, f, 5)
    box = (cx - w / 2 - 38, y - 14, cx + w / 2 + 38, y + 66)
    d.rounded_rectangle(box, radius=40, outline=cor, width=3, fill=cor_fundo)
    texto(d, (cx, y + 4), t, f, cor, esp=5, ancora="c")

def render(spec, fundo_path, saida):
    fam = spec["familia"]; p = spec["paleta"]
    cor_t, cor_d = hexc(p["texto"]), hexc(p["destaque"])
    im = fundo(fundo_path, spec)
    cx = W // 2

    if fam == "D":
        im = degrade_base(im, 0.5, 1.0, 0.7)
        d = ImageDraw.Draw(im, "RGBA")
        selo(d, cx, 70, cor_t)
        texto(d, (cx, 560), spec["kicker"].upper(), F("rotulo", 30), cor_t, esp=10, ancora="c")
        linhas = spec["titulo"]
        y = 620
        for ln in linhas:
            f = ajustar(d, ln, "serif_i", 940, 190)
            for k in range(14, 0, -2):  # sombra extrudada
                texto(d, (cx + k, y + k), ln, f, hexc(p["sombra"]), ancora="c")
            texto(d, (cx, y), ln, f, cor_t, ancora="c")
            y += int(f.size * 1.02)
        faixa_horario(d, cx, y + 40, spec["dia"], spec["hora"], cor_t)
        if spec.get("referencia"):
            texto(d, (cx, y + 150), spec["referencia"], F("serif_i", 38), cor_t, ancora="c")
        texto(d, (cx, 1275), spec["rodape"].upper(), F("rotulo", 22), cor_t, esp=6, ancora="c")

    elif fam == "V":
        im = degrade_base(im, 0.28, 0.82, 0.92)
        d = ImageDraw.Draw(im, "RGBA")
        selo(d, cx, 70, cor_t)
        texto(d, (70, 430), spec["kicker"].upper(), F("rotulo", 30), cor_d, esp=9)
        y = 480
        for ln in spec["titulo"]:
            f = ajustar(d, ln.upper(), "titulo", 940, 190)
            texto(d, (70, y), ln.upper(), f, cor_t); y += int(f.size * 1.08)
        f = F("apoio", 38)
        y += 26
        for ln in quebrar(d, spec["apoio"], f, 980):
            texto(d, (70, y + 14), ln, f, cor_t); y += 52
        faixa_horario(d, 70 + 250, y + 40, spec["dia"], spec["hora"], cor_t)
        texto(d, (70, 1275), spec["rodape"].upper(), F("rotulo", 22), cor_t, esp=6)

    elif fam == "F":
        im = degrade_base(im, 0.55, 1.0, 0.6)
        big = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
        fb = ajustar(bd, spec["gigante"], "titulo", 1000, 700)
        texto(bd, (cx, 1350 - int(fb.size*1.05)), spec["gigante"], fb, hexc(p["texto"], 38), ancora="c")
        im = Image.alpha_composite(im, big)
        d = ImageDraw.Draw(im, "RGBA")
        selo(d, cx, 70, cor_t)
        y = 520
        for ln in spec["titulo"]:
            f = ajustar(d, ln.upper(), "serif", 900, 130, esp=8)
            texto(d, (cx, y), ln.upper(), f, cor_t, esp=8, ancora="c"); y += int(f.size * 1.15)
        texto(d, (cx, y + 20), spec["dia"].upper(), F("rotulo", 44), cor_d if p.get("destaque_claro") else cor_t, esp=14, ancora="c")
        texto(d, (cx, y + 90), spec["faixa"].upper(), F("rotulo", 28), cor_t, esp=8, ancora="c")
        texto(d, (cx, 1275), spec["rodape"].upper(), F("rotulo", 22), cor_t, esp=6, ancora="c")

    elif fam == "Q":
        im = degrade_base(im, 0.0, 1.0, 0.12)
        d = ImageDraw.Draw(im, "RGBA")
        selo(d, cx, 70, cor_t)
        f = F("serif_i", spec.get("corpo_px", 78))
        linhas = []
        for par in spec["texto"]:
            linhas += quebrar(d, par, f, 860) + [""]
        linhas = linhas[:-1]
        alt = sum(int(f.size * 1.28) if l else int(f.size * 0.7) for l in linhas)
        y = (H - alt) // 2 - 20
        for l in linhas:
            if l: texto(d, (cx, y), l, f, cor_t, ancora="c")
            y += int(f.size * 1.28) if l else int(f.size * 0.7)
        d.line((cx - 60, y + 24, cx + 60, y + 24), fill=cor_d, width=3)
        texto(d, (cx, y + 60), spec["assinatura"].upper(), F("rotulo", 26), cor_d, esp=8, ancora="c")
        faixa_horario(d, cx, 1170, spec["dia"], spec["hora"], cor_t)
        texto(d, (cx, 1290), spec["rodape"].upper(), F("rotulo", 22), cor_t, esp=6, ancora="c")

    im = grao(im, 9)
    im.convert("RGB").save(saida, quality=95)

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    render(spec, sys.argv[2], sys.argv[3])
