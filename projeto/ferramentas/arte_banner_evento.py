#!/usr/bin/env python3
"""Banner 16:9 de evento especial (D-036): fundo azul da marca por código + 3 fotos reais em molduras + texto por código.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/arte_banner_evento.py projeto/pecas/arte-20261209-001.json [fundo.png]
Sem fundo.png, a placa é feita aqui (degradê, feixe de luz, granulação). Com fundo.png (placa do Flow/Artlist, sem texto
e sem rosto), ela substitui a placa. Pessoa real nunca passa por IA (RS-07). Saída e fotos ficam fora do git (saidas/)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tratar_foto as T

R = os.environ.get("CENTRAL_RAIZ", ".")
W, H = 1920, 1080
FON = os.path.join(R, "referencia/minha-empresa/motor-igreja/fontes")
F = lambda n, px: ImageFont.truetype(os.path.join(FON, n), px)
# molduras: (centro x, centro y, largura, altura, rotação em graus); a ordem é a de empilhamento
MOLD = {"moldura_a": (1135, 548, 470, 820, -3.0), "moldura_b": (1598, 360, 350, 584, 4.0), "moldura_c": (1580, 812, 352, 430, -2.5)}
BORDA, SEGURA = 12, 60          # borda branca da moldura; zona segura do canal (px)

def hexc(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def placa(p):
    """Degradê azul (D-026, tons de D-028), feixe diagonal de luz, vinheta e granulação."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H)[..., None]
    a, b = np.array(hexc(p["base_topo"])[:3]), np.array(hexc(p["base_meio"])[:3])
    img = a + (b - a) * t
    fx = np.array(hexc(p["feixe"])[:3])
    d = np.abs((xx - W * 0.78) * 0.55 + (yy + 0) * 0.83 - H * 0.05) / (W * 0.20)            # feixe vindo do alto à direita
    luz = np.clip(1 - d, 0, 1) ** 2.2 * 0.42 * np.clip(1.15 - yy / H, 0, 1)
    img = img + (fx - img) * luz[..., None]
    r = np.sqrt(((xx - W * 0.5) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2)
    img = img * (1 - 0.45 * np.clip(r - 0.6, 0, 1))[..., None]
    rng = np.random.default_rng(36)
    img = img + rng.normal(0, 5.5, (H, W, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

def foto(info, w, h):
    im = Image.open(os.path.join(R, info["ref"])).convert("RGB")
    if info["papel"] == "moldura_b":                       # apaga o resto do vizinho na borda direita (D-036)
        im = T.abafar(im, (0.725, 0.0, 1.0, 0.6), raio=30, escurecer=0.75)
    im = T.recortar(im, info["recorte"])
    im = T.tratar(im, original=True)
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def colar_moldura(base, im, cx, cy, rot):
    w, h = im.size
    q = Image.new("RGBA", (w + 2 * BORDA, h + 2 * BORDA), (242, 238, 227, 255))
    q.paste(im, (BORDA, BORDA))
    q = q.rotate(rot, resample=Image.BICUBIC, expand=True)
    sombra = Image.new("RGBA", q.size, (0, 0, 0, 0)); sombra.putalpha(q.getchannel("A").point(lambda v: int(v * 0.55)))
    sombra = sombra.filter(ImageFilter.GaussianBlur(18))
    x, y = int(cx - q.width / 2), int(cy - q.height / 2)
    base.alpha_composite(sombra, (x + 10, y + 18)); base.alpha_composite(q, (x, y))
    return (x, y, x + q.width, y + q.height)

def esp(d, xy, t, f, cor, e):
    x, y = xy
    for ch in t: d.text((x, y), ch, font=f, fill=cor); x += d.textlength(ch, font=f) + e
    return x

def caber(d, t, nome, max_w, px, minimo=40):
    while px > minimo and d.textlength(t, font=F(nome, px)) > max_w: px -= 4
    return F(nome, px)

def quebrar(d, t, f, max_w):
    ls, at = [], ""
    for p in t.split():
        c = (at + " " + p).strip()
        if d.textlength(c, font=f) <= max_w: at = c
        else: ls.append(at); at = p
    return ls + ([at] if at else [])

def textos(base, s):
    p, tx = s["paleta"], s["textos"]
    creme, ac = hexc(p["texto"]), hexc(p["acento"]); X, LARG = 120, 700
    camada = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(camada)
    caixas, estouro = {}, []
    y = 0
    if tx.get("kicker"):
        f = F("Poppins-SemiBold.ttf", 26); esp(d, (X, y), tx["kicker"].upper(), f, ac, 5); caixas["kicker"] = (X, y, X + LARG, y + 34); y += 64
    t0 = y
    linhas = quebrar(d, tx["titulo"].upper(), F("Anton-Regular.ttf", 168), LARG)
    px = 168 if len(linhas) <= 2 else 128
    if len(linhas) > 2: linhas = quebrar(d, tx["titulo"].upper(), F("Anton-Regular.ttf", 128), LARG)
    if len(linhas) > 3: estouro.append("titulo passa de 3 linhas")
    for l in linhas:
        ft = caber(d, l, "Anton-Regular.ttf", LARG, px)
        d.text((X - 4, y), l, font=ft, fill=creme); fundo_l = d.textbbox((X - 4, y), l, font=ft)[3]; y += int(ft.size * 1.0)
    y = fundo_l; caixas["titulo"] = (X, t0, X + LARG, y); y += 30
    fa = F("Poppins-Regular.ttf", 30)
    la = quebrar(d, tx["apoio"], fa, LARG - 40)
    if tx.get("destaque"):
        fd = F("Poppins-SemiBold.ttf", 34); ld = quebrar(d, tx["destaque"], fd, LARG - 20)
    else: ld = []
    if len(la) + len(ld) > 3: estouro.append("apoio + destaque passam de 3 linhas")
    for l in la: d.text((X, y), l, font=fa, fill=creme[:3] + (215,)); y += 44
    for l in ld: d.text((X, y), l, font=fd, fill=ac); y += 50
    y += 30
    fp = F("Poppins-SemiBold.ttf", 34); rot = f'{tx["data"]}  ·  {tx["horario"]}'.upper()
    pw = d.textlength(rot, font=fp) + 64
    d.rounded_rectangle((X, y, X + pw, y + 68), radius=34, fill=ac); d.text((X + 32, y + 13), rot, font=fp, fill=hexc("#0A101D"))
    caixas["pilula"] = (X, y, X + pw, y + 68); y += 100
    fl = F("Poppins-Medium.ttf", 28)
    for k in ("valor", "atividades", "local"):
        if not tx.get(k): continue
        d.line((X, y + 20, X + 40, y + 20), fill=ac, width=3)
        d.text((X + 58, y), tx[k], font=fl, fill=creme)
        if d.textlength(tx[k], font=fl) > LARG - 58: estouro.append(f"{k} passa da coluna")
        caixas[k] = (X, y, X + LARG, y + 40); y += 54
    dy = int((H - y) / 2)                                    # centra o bloco na altura
    base.alpha_composite(camada, (0, dy))
    caixas = {k: (a0, b0 + dy, c0, e0 + dy) for k, (a0, b0, c0, e0) in caixas.items()}
    caixas["_estouro"] = estouro
    return caixas

def gerar(spec_path, fundo=None):
    s = json.load(open(spec_path))
    base = placa(s["paleta"]) if not fundo else Image.open(fundo).convert("RGBA").resize((W, H), Image.LANCZOS)
    molduras = {}
    for info in s["imagens"]:
        cx, cy, w, h, rot = MOLD[info["papel"]]
        if info.get("autorizacao_imagem") != "confirmada" and info.get("pessoas_identificaveis") != "nao":
            raise SystemExit(f'{info["ref"]}: autorização de imagem não confirmada (RS-02)')
        molduras[info["papel"]] = colar_moldura(base, foto(info, w, h), cx, cy, rot)
    caixas = textos(base, s)
    out = os.path.join(R, "saidas/banner-evento", s["arte_id"] + ".png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    base.convert("RGB").save(out, optimize=True)
    return out, molduras, caixas, s

def conferir(out, molduras, caixas, s):
    """Portão em código (docs/ARTES.md §5): proporção, limite de slot, zona segura, texto dentro da coluna, contraste."""
    falhas = []
    im = Image.open(out)
    if im.size != (W, H): falhas.append(f"proporção {im.size}")
    for k, v in s["textos"].items():
        if len(v) > s["slots_max"].get(k, 999): falhas.append(f"slot {k} com {len(v)} > {s['slots_max'][k]}")
        if "[" in v or "?" in v: falhas.append(f"slot {k} ainda é campo marcado")
    falhas += caixas.pop("_estouro", [])
    for k, (x0, y0, x1, y1) in list(caixas.items()) + list(molduras.items()):
        if x0 < SEGURA or y0 < SEGURA * 0.5 or x1 > W - SEGURA * 0.5 or y1 > H - SEGURA * 0.3: falhas.append(f"{k} fora da zona segura {x0, y0, x1, y1}")
    def lum(c):
        c = [v / 255 for v in c[:3]]; c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    fundo_txt = np.asarray(im.crop((100, 150, 840, 960))).reshape(-1, 3)
    claro = np.percentile(fundo_txt @ [0.299, 0.587, 0.114], 60)
    amostra = fundo_txt[np.argmin(np.abs(fundo_txt @ [0.299, 0.587, 0.114] - claro))]
    cr = (lum(hexc(s["paleta"]["texto"])) + 0.05) / (lum(amostra) + 0.05)
    if cr < 4.5: falhas.append(f"contraste {cr:.1f} < 4,5")
    return falhas, round(cr, 1)

if __name__ == "__main__":
    out, mo, cx, s = gerar(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    falhas, cr = conferir(out, mo, cx, s)
    print(out); print("contraste do texto:", cr)
    print("PORTÃO:", "aprovado" if not falhas else "reprovado"); [print(" -", f) for f in falhas]
