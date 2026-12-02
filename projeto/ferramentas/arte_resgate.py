#!/usr/bin/env python3
"""Congresso Jovem RESGATE: compõe a arte (texto por código; fundo gerado; fotos e logos do dono).
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_resgate.py saida.png [formato: feed|story]"""
import sys, os, json, importlib.util
from PIL import Image, ImageDraw, ImageFilter
R = os.environ.get("CENTRAL_RAIZ", ".")
spec = importlib.util.spec_from_file_location("ca", os.path.join(R, "nucleo/render/compor_arte.py")); ca = importlib.util.module_from_spec(spec); spec.loader.exec_module(ca)
ca.ROOT = R
A = os.path.join(R, "projeto/design/assets/resgate/")
J = json.load(open(os.path.join(R, "projeto/pecas/resgate-congresso-jovem.json"), encoding="utf-8"))["texto"]
W, H = 1080, 1350
AM = (228, 242, 24, 255)      # amarelo neon
BR = (255, 255, 255, 255); PR = (8, 18, 12, 255)

def skew(img, k=0.18):
    w, h = img.size
    return img.transform((w + int(h * k), h), Image.AFFINE, (1, k, -h * k if k > 0 else 0, 0, 1, 0), Image.BICUBIC)

def tag(im, cx, y, l1, l2=None, w=None):
    d = ImageDraw.Draw(im, "RGBA")
    wmax = 236
    f1 = ca.ajustar(d, l1, "pesada", wmax - 30, 22, 12); f2 = ca.ajustar(d, l2 or "", "pesada", wmax - 30, 21, 11)
    wd = max(ca.largura(d, l1, f1), ca.largura(d, l2 or "", f2)) + 34
    h = 62 if l2 else 46
    x0, x1 = cx - wd / 2, cx + wd / 2
    d.polygon([(x0 + 12, y), (x1 + 12, y), (x1 - 12, y + h), (x0 - 12, y + h)], fill=AM)
    if l2:
        ca.texto(d, (cx, y + 7), l1, ca.F("rotulo", 15), PR, ancora="c")
        ca.texto(d, (cx, y + 30), l2, f2, PR, ancora="c")
    else:
        ca.texto(d, (cx, y + 13), l1, f1, PR, ancora="c")

def render(saida, formato="feed"):
    bg = Image.open(A + "fundo-resgate-1.png").convert("RGB")
    bg = bg.resize((W, int(bg.height * W / bg.width)), Image.LANCZOS)          # 1080x1350
    im = Image.new("RGBA", (W, H), (4, 12, 8, 255))
    gm = Image.new("L", bg.size, 255)
    for k in range(180): gm.paste(int(255 * k / 180), (0, k, W, k + 1))
    im.paste(bg, (0, 260), gm)                                                     # alpinistas descem para a zona de baixo
    # esfumado do topo (a imagem é deslocada) e vinheta
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for y in range(0, 700):
        od.line((0, y, W, y), fill=(4, 12, 8, int(255 * max(0, 1 - y / 700) ** 1.4)))
    im = Image.alpha_composite(im, ov)
    d = ImageDraw.Draw(im, "RGBA")
    # logos
    jn = Image.open(A + "logo-jni.png").convert("RGB"); lg = Image.open(A + "logo-igreja.png").convert("RGB")
    def luma_alpha(p):  # logo branco sobre verde: usa luminância como alfa
        a = p.convert("L").point(lambda v: 0 if v < 110 else min(255, (v - 110) * 3))
        r = Image.new("RGBA", p.size, (255, 255, 255, 0)); r.putalpha(a); return r
    j = luma_alpha(jn).resize((250, int(250 * jn.height / jn.width)), Image.LANCZOS); im.alpha_composite(j, (36, 28))
    l = luma_alpha(lg).resize((190, int(190 * lg.height / lg.width)), Image.LANCZOS); im.alpha_composite(l, (W - 36 - 190, 24))
    d = ImageDraw.Draw(im, "RGBA")
    # título
    ca.texto(d, (W // 2, 70), "CONGRESSO JOVEM", ca.ajustar(d, "CONGRESSO JOVEM", "pesada", 440, 40), BR, ancora="c")
    f = ca.F("pesada", 150)
    t = Image.new("RGBA", (1000, 200), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    w1 = ca.largura(td, "RESGAT", f); td.text((0, 0), "RESGAT", font=f, fill=BR); td.text((w1, 0), "E", font=f, fill=AM)
    t = skew(t.crop((0, 0, int(w1 + ca.largura(td, "E", f)) + 10, 200)), 0.16)
    im.alpha_composite(t, ((W - t.width) // 2, 120))
    d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(300, 320), (800, 312), (790, 366), (290, 374)], fill=AM)
    ca.texto(d, (W // 2 + 4, 328), J["versiculo"].upper(), ca.F("pesada", 30), PR, ancora="c")
    # oradores
    n = 5; cw = W // n
    for i in range(n):
        p = Image.open(A + f"orador{i+1}.png").convert("RGB")
        p = p.resize((cw, int(p.height * cw / p.width)), Image.LANCZOS).crop((0, 0, cw, 200))
        m = Image.new("L", (cw, 200), 255)
        for k in range(40): m.paste(int(255 * (1 - k / 40)), (0, 160 + k, cw, 161 + k))
        im.paste(p, (i * cw, 400), m)
    for i, (a, b) in enumerate(J["oradores"]):
        tag(im, i * cw + cw // 2, 585, a, b)
    d = ImageDraw.Draw(im, "RGBA")
    # pastores (esquerda embaixo)
    pp = Image.open(A + "pastores.png").convert("RGB"); pp = pp.resize((300, int(pp.height * 300 / pp.width)), Image.LANCZOS)
    m = Image.new("L", pp.size, 255)
    for k in range(60): m.paste(int(255 * (1 - k / 60)), (0, pp.height - 60 + k, pp.width, pp.height - 59 + k))
    im.paste(pp, (24, 870), m)
    tag(im, 190, 1050, J["pastores"][0], J["pastores"][1] + " · PASTORES")
    # atrações (direita)
    d = ImageDraw.Draw(im, "RGBA")
    for k, (txt, y) in enumerate([("APRESENTAÇÃO", 830), ("MINISTÉRIO KADOSH", 862), ("APRESENTAÇÃO", 930), ("DE PEÇA", 962)]):
        pass
    d.rectangle((590, 960, 1060, 1122), fill=(4, 12, 8, 170))
    ca.texto(d, (1040, 970), "APRESENTAÇÃO", ca.F("rotulo", 24), BR, esp=3, ancora="r")
    ca.texto(d, (1040, 998), "MINISTÉRIO KADOSH", ca.ajustar(d, "MINISTÉRIO KADOSH", "pesada", 470, 38), AM, ancora="r")
    d.line((720, 1046, 1040, 1046), fill=(255, 255, 255, 140), width=2)
    ca.texto(d, (1040, 1052), "APRESENTAÇÃO DE", ca.F("rotulo", 24), BR, esp=3, ancora="r")
    ca.texto(d, (1040, 1080), "PEÇA", ca.F("pesada", 36), AM, ancora="r")
    # faixa de informações
    d.rectangle((0, 1130, W, H), fill=(4, 12, 8, 235)); d.line((0, 1130, W, 1130), fill=AM, width=4)
    ca.texto(d, (60, 1168), "DATA", ca.F("rotulo", 24), BR, esp=4)
    ca.texto(d, (60, 1204), J["data"], ca.F("pesada", 38), AM)
    d.line((300, 1160, 300, 1300), fill=(255, 255, 255, 120), width=2)
    ca.texto(d, (330, 1160), J["local"][0], ca.F("rotulo", 26), BR)
    ca.texto(d, (330, 1192), J["local"][1], ca.F("rotulo", 26), BR)
    ca.texto(d, (330, 1232), J["local"][2], ca.F("apoio", 24), BR)
    d.line((770, 1160, 770, 1300), fill=(255, 255, 255, 120), width=2)
    ca.texto(d, (800, 1205), J["instagram"], ca.F("pesada", 30), AM)
    im = ca.grao(im, 8)
    if formato == "story":
        S = Image.new("RGBA", (W, 1920), (4, 12, 8, 255)); S.alpha_composite(im, (0, 285)); im = S
    im.convert("RGB").save(saida, quality=95)

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "feed")
