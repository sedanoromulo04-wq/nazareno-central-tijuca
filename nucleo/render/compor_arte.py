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

SELO = None
def selo(d, cx, y, cor, tam=120):
    """Selo oficial se houver arquivo (projeto/design/assets); senão, texto provisório."""
    global SELO
    sp = os.path.join(ROOT, "projeto/design/assets/selo-provisorio.png")
    if os.path.exists(sp):
        if SELO is None: SELO = Image.open(sp).convert("RGBA")
        m = SELO.resize((tam, tam), Image.LANCZOS)
        d._image.alpha_composite(m, (int(cx - tam / 2), int(y - 20))); return
    texto(d, (cx, y), "IGREJA DO NAZARENO", F("rotulo", 26), cor, esp=7, ancora="c")
    texto(d, (cx, y + 36), "T I J U C A", F("apoio", 22), cor, esp=6, ancora="c")

def faixa_horario(d, cx, y, dia, hora, cor, cor_fundo=None):
    t = f"{dia}  ·  {hora}"
    f = F("rotulo", 40); w = largura(d, t, f, 5)
    box = (cx - w / 2 - 38, y - 14, cx + w / 2 + 38, y + 66)
    d.rounded_rectangle(box, radius=40, outline=cor, width=3, fill=cor_fundo)
    texto(d, (cx, y + 4), t, f, cor, esp=5, ancora="c")

def render(spec, fundo_path, saida):
    if spec.get("formato") == "story": return render_story(spec, fundo_path, saida)
    if spec["familia"] == "S": return render_slide(spec, fundo_path, saida)
    fam = spec["familia"]; p = spec["paleta"]
    cor_t, cor_d = hexc(p["texto"]), hexc(p.get("destaque", p["texto"]))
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
        if spec.get("foto"):
            ph = Image.open(os.path.join(ROOT, "projeto/design/assets", spec["foto"])).convert("RGB")
            r = max(W / ph.width, H / ph.height) * spec.get("foto_zoom", 1.0)
            ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
            fx, fy = spec.get("foto_foco", [0.5, 0.5])  # ponto da foto (rosto) que vai para o terço de cima
            x0 = int(min(max(fx * ph.width - W / 2, 0), ph.width - W))
            y0 = int(min(max(fy * ph.height - 0.24 * H, 0), ph.height - H))
            im = ph.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
        im = degrade_base(im, 0.22, 0.80, 0.93)
        d = ImageDraw.Draw(im, "RGBA")
        selo(d, cx, 70, cor_t, 130)
        fts = [ajustar(d, ln.upper(), "pesada", 960, 170) for ln in spec["titulo"]]
        fa = F("rotulo", 38); la = quebrar(d, spec["apoio"], fa, 900)
        alt = 50 + sum(int(f.size * 1.12) for f in fts) + 20 + 54 * len(la)
        y = 1075 - alt  # pílula termina ~1190, endereço em 1275
        texto(d, (cx, y), spec["kicker"].upper(), F("rotulo", 32), cor_t, esp=12, ancora="c"); y += 50
        for ln, f in zip(spec["titulo"], fts):
            texto(d, (cx, y), ln.upper(), f, cor_t, ancora="c"); y += int(f.size * 1.12)
        for ln in la:
            texto(d, (cx, y + 20), ln, fa, cor_t, ancora="c"); y += 54
        faixa_horario(d, cx, y + 50, spec["dia"], spec["hora"], cor_t)
        texto(d, (cx, 1275), spec["rodape"].upper(), F("rotulo", 22), cor_t, esp=6, ancora="c")

    elif fam == "C":
        im = Image.new("RGBA", (W, H), hexc(p["fundo"]))
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((14, 14, W - 15, H - 15), outline=hexc(p["texto"], 90), width=2)
        def foto(nome, y):
            ph = Image.open(os.path.join(ROOT, "projeto/design/assets", nome)).convert("RGBA")
            alvo = 372 / 560
            if ph.height / ph.width > alvo:  # vertical: recorta faixa 3:2 em torno do foco
                hh = int(ph.width * alvo); fy = spec.get("foco_" + ("cima" if y < 500 else "baixo"), 0.4)
                t = int(min(max(fy * ph.height - hh / 2, 0), ph.height - hh)); ph = ph.crop((0, t, ph.width, t + hh))
            ph = ph.resize((560, int(560 * ph.height / ph.width)), Image.LANCZOS)
            im.alpha_composite(ph, (cx - 280, y)); return ph.height
        h1 = foto(spec["foto_cima"], 100)
        y = 100 + h1 + 50
        for ln in spec["titulo"]:
            partes = ln if isinstance(ln, list) else [[ln, 1]]
            fs = [(t, F("titulo", 112 if pesado else 92)) for t, pesado in partes]
            tw = sum(largura(d, t.upper() + " ", f) for t, f in fs)
            while tw > 960:
                fs = [(t, F("titulo", int(f.size * 0.94))) for t, f in fs]
                tw = sum(largura(d, t.upper() + " ", f) for t, f in fs)
            x = cx - tw / 2
            for (t, f), (_, pesado) in zip(fs, partes):
                texto(d, (x, y), t.upper(), f, cor_t if pesado else hexc(p["leve"])); x += largura(d, t.upper() + " ", f)
            y += int(max(f.size for _, f in fs) * 1.2)
        texto(d, (cx, y + 8), spec["apoio"].upper(), F("rotulo", 34), hexc(p["leve"]), esp=4, ancora="c")
        y2 = 790
        h2 = foto(spec["foto_baixo"], y2)
        d = ImageDraw.Draw(im, "RGBA")
        selo(d, cx + 280 - 50, y2 + h2 - 100, cor_t, 84)
        texto(d, (cx, y2 + h2 + 48), spec["linha"].upper(), F("rotulo", 34), cor_t, esp=6, ancora="c")
        texto(d, (cx, y2 + h2 + 104), spec["rodape"].upper(), F("rotulo", 22), hexc(p["leve"]), esp=6, ancora="c")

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
    if spec.get("prova_interna"):
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((0, 0, W, 34), fill=(200, 20, 20, 220))
        texto(d, (W // 2, 6), "PROVA INTERNA · AUTORIZAÇÃO DE IMAGEM PENDENTE", F("rotulo", 20), (255, 255, 255, 255), esp=3, ancora="c")
    im.convert("RGB").save(saida, quality=95)

def render_story(spec, fundo_path, saida, SH=1920):
    import tempfile
    base = dict(spec); base["formato"] = "feed"
    # fundo em 1080x1920; o miolo 1080x1350 é centralizado
    bg = Image.open(fundo_path).convert("RGB")
    r = max(W / bg.width, SH / bg.height)
    bg = bg.resize((int(bg.width*r)+1, int(bg.height*r)+1), Image.LANCZOS)
    x = (bg.width - W)//2; y0 = int((bg.height - SH) * spec.get("ancora_y", 0.5))
    bg = bg.crop((x, y0, x+W, y0+SH))
    dy = (SH - H)//2
    with tempfile.TemporaryDirectory() as t:
        fp = os.path.join(t, "m.png"); bg.crop((0, dy, W, dy+H)).save(fp)
        mid = os.path.join(t, "o.png"); render(base, fp, mid)
        art = Image.open(mid).convert("RGBA")
    canvas = bg.convert("RGBA")
    # escurece topo e base do story para continuar a vinheta
    canvas = degrade_base_h(canvas, SH)
    m = Image.new("L", (W, H), 255)
    for i in range(140):
        v = int(255*i/140); m.paste(v, (0, i, W, i+1)); m.paste(v, (0, H-1-i, W, H-i))
    canvas.paste(art, (0, dy), m)
    canvas.convert("RGB").save(saida, quality=95)

def degrade_base_h(im, SH):
    ov = Image.new("RGBA", im.size, (0,0,0,0)); d = ImageDraw.Draw(ov)
    for y in range(SH):
        a = int(150 * max(0, 1 - y/420)) if y < 420 else int(150 * max(0, (y-(SH-420))/420))
        d.line((0, y, W, y), fill=(0,0,0,min(a,150)))
    return Image.alpha_composite(im, ov)

def render_slide(spec, fundo_path, saida):
    SW, SH = 1080, 1440
    global H
    h0 = H; H = SH
    try:
        p = spec["paleta"]; ct, cd = hexc(p["texto"]), hexc(p["destaque"])
        im = fundo(fundo_path, spec)
        im = degrade_base(im, 0.0 if spec.get("cobertura") else 0.35, 1.0, spec.get("escuro", 0.75))
        d = ImageDraw.Draw(im, "RGBA"); cx = W//2
        d.rectangle((0,0,W,12), fill=cd)
        texto(d, (70, 70), spec["rotulo"].upper(), F("rotulo", 26), cd, esp=8)
        texto(d, (W-70, 70), f'{spec["n"]}/{spec["total"]}', F("rotulo", 26), ct, esp=4, ancora="r")
        y = spec.get("y", 560)
        for ln in spec["linhas"]:
            nome = spec.get("fonte", "titulo")
            f = ajustar(d, ln.upper() if nome=="titulo" else ln, nome, 940, spec.get("px", 190))
            texto(d, (70, y), ln.upper() if nome=="titulo" else ln, f, cd if ln.startswith("*") is False and spec.get("acento")==ln else ct)
            y += int(f.size*1.1)
        if spec.get("apoio"):
            f = F("apoio", 40)
            for ln in quebrar(d, spec["apoio"], f, 940):
                texto(d, (70, y+70), ln, f, ct); y += 56
        if spec.get("cta"):
            faixa_horario(d, 70+300, 1260, spec["cta"][0], spec["cta"][1], ct)
        texto(d, (70, 1370), spec["rodape"].upper(), F("rotulo", 22), ct, esp=6)
        if spec["n"] < spec["total"]: texto(d, (W-70, 1370), "DESLIZE  →", F("rotulo", 22), cd, esp=6, ancora="r")
        im = grao(im, 9) if False else im
        im.convert("RGB").save(saida, quality=95)
    finally:
        H = h0

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    render(spec, sys.argv[2], sys.argv[3])
