#!/usr/bin/env python3
"""Capa A4 do roteiro da Cantata de Natal (D-037): fundo azul-noite por código + selo centralizado + título em Prata.
Uso: CENTRAL_RAIZ=. python3 projeto/ferramentas/capa_cantata_natal.py projeto/pecas/capa-cantata-natal-2026.json
O selo é provisório (P-19): recortado da arte de Natal e redesenhado em escala por código, sem IA.
Quando o arquivo oficial chegar, use `selo.arquivo_oficial` na spec (PNG com transparência) e gere de novo."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = os.environ.get("CENTRAL_RAIZ", ".")
DPI = 300
W, H = 2480, 3508                                # A4 a 300 dpi
MARGEM = round(10 / 25.4 * DPI)                  # 10 mm livres para impressão
FON = os.path.join(R, "referencia/minha-empresa/motor-igreja/fontes")
F = lambda n, px: ImageFont.truetype(os.path.join(FON, n), px)
cm = lambda v: round(v / 2.54 * DPI)

def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

def fundo(p, cy_brilho):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = yy / H
    topo, meio, base = hexc(p["topo"]), hexc(p["meio"]), hexc(p["base"])
    img = np.where((t < 0.55)[..., None], topo + (meio - topo) * (t / 0.55)[..., None],
                   meio + (base - meio) * ((t - 0.55) / 0.45)[..., None])
    d = np.sqrt(((xx - W / 2) / (W * 0.55)) ** 2 + ((yy - cy_brilho) / (W * 0.55)) ** 2)
    img = img + np.array([40, 62, 88], np.float32) * (np.clip(1 - d, 0, 1) ** 2.4)[..., None] * 0.55   # brilho atrás do selo
    r = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    img = img * (1 - 0.5 * np.clip(r - 0.55, 0, 1))[..., None]                                          # vinheta
    img = img + np.random.default_rng(37).normal(0, 4.5, (H, W, 1))                                    # granulação
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

def selo(s, largura_px, creme):
    """Máscara do traço creme do selo, ampliada e limiarizada; anel externo redesenhado como círculo."""
    if s.get("arquivo_oficial"):
        im = Image.open(os.path.join(R, s["arquivo_oficial"])).convert("RGBA")
        return im.resize((largura_px, round(im.height * largura_px / im.width)), Image.LANCZOS)
    ref = Image.open(os.path.join(R, s["ref"])).convert("L")
    cx, cy = s["centro_px"]; rr = s["raio_px"] + 4
    rec = ref.crop((round(cx - rr), round(cy - rr), round(cx + rr), round(cy + rr)))
    k = largura_px / (2 * rr)
    a = np.asarray(rec).astype(np.float32)
    n = a.shape[0]; yy, xx = np.mgrid[0:n, 0:n]; dist = np.sqrt((xx - n / 2) ** 2 + (yy - n / 2) ** 2)
    a = np.clip((a - 45) / (205 - 45), 0, 1) * (dist < s["raio_px"] - 14)                # só o miolo (ícone e letras)
    m = Image.fromarray((a * 255).astype(np.uint8)).resize((largura_px, largura_px), Image.BICUBIC)
    m = m.filter(ImageFilter.GaussianBlur(k * 0.35))
    v = np.asarray(m).astype(np.float32) / 255
    v = np.clip((v - 0.30) / 0.22, 0, 1); v = v * v * (3 - 2 * v)                          # limiar suave: borda limpa
    out = Image.new("RGBA", (largura_px, largura_px), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    traco = max(round(k * 1.1), 3); ri = round((s["raio_px"] / rr) * largura_px / 2)
    c = largura_px / 2
    d.ellipse((c - ri, c - ri, c + ri, c + ri), fill=(3, 12, 26, 150), outline=tuple(creme) + (235,), width=traco)  # disco escuro + anel
    cor = Image.new("RGBA", out.size, tuple(creme) + (255,)); cor.putalpha(Image.fromarray((v * 255).astype(np.uint8)))
    out.alpha_composite(cor)
    return out

def logo_recortado(lg, largura_px, creme):
    """Logo branco sobre azul chapado (arte de Ação Social): alfa pela menor das três cores (o azul tem R baixo),
    ampliado e limiarizado para a borda ficar limpa. O desenho é o do arquivo de origem; nada é recriado (D-037)."""
    ref = Image.open(os.path.join(R, lg["ref"])).convert("RGB").crop(tuple(lg["caixa"]))
    a = np.asarray(ref).astype(np.float32).min(axis=2)
    a = np.clip((a - 125) / (235 - 125), 0, 1)
    k = largura_px / ref.width; alt = round(ref.height * k)
    m = Image.fromarray((a * 255).astype(np.uint8)).resize((largura_px, alt), Image.BICUBIC)
    m = m.filter(ImageFilter.GaussianBlur(k * 0.3))
    v = np.asarray(m).astype(np.float32) / 255
    v = np.clip((v - 0.32) / 0.22, 0, 1); v = v * v * (3 - 2 * v)
    out = Image.new("RGBA", (largura_px, alt), tuple(creme) + (0,))
    out.putalpha(Image.fromarray((v * 255).astype(np.uint8)))
    bb = out.getchannel("A").getbbox()                                                    # corta o vazio em volta
    return out.crop(bb)

def gerar(spec_path):
    s = json.load(open(spec_path)); p = s["paleta"]; tx = s["textos"]
    creme = [int(x) for x in hexc(p["texto"])]; ouro = [int(x) for x in hexc(p["ouro"])]
    marca = s.get("logo") or s["selo"]
    lw = cm(marca["largura_cm"])
    sy = round(H * 0.40)                                                                  # centro do selo
    base = fundo(p, sy)
    sl = logo_recortado(s["logo"], lw, creme) if s.get("logo") else selo(s["selo"], lw, creme)
    sx0 = (W - sl.width) // 2
    sombra = Image.new("RGBA", sl.size, (0, 0, 0, 0)); sombra.putalpha(sl.getchannel("A").point(lambda v: v // 3))
    base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(30)), (sx0, sy - sl.height // 2 + 14))
    base.alpha_composite(sl, (sx0, sy - sl.height // 2))
    caixas = {"selo": (sx0, sy - sl.height // 2, sx0 + sl.width, sy + sl.height // 2)}
    d = ImageDraw.Draw(base)
    # título em uma linha, centralizado, na caixa em que o dono escreveu (D-037)
    t = tx["titulo"]
    f = F("Prata-Regular.ttf", 300)
    while d.textlength(t, font=f) > W - 2 * MARGEM - cm(3.0): f = F("Prata-Regular.ttf", f.size - 6)
    y = sy + sl.height // 2 + cm(2.4)
    bb = d.textbbox((W / 2, y), t, font=f, anchor="mt")
    cor_t = tuple(int(x) for x in hexc(p.get("titulo", p["texto"])))
    d.text((W / 2, y), t, font=f, fill=cor_t, anchor="mt")
    caixas["titulo"] = bb
    out_dir = os.path.join(R, "saidas/cantata-natal"); os.makedirs(out_dir, exist_ok=True)
    png = os.path.join(out_dir, s["arte_id"] + ".png"); pdf = os.path.join(out_dir, s["arte_id"] + ".pdf")
    rgb = base.convert("RGB"); rgb.save(png, dpi=(DPI, DPI), optimize=True); rgb.save(pdf, resolution=DPI)
    return png, pdf, caixas, s

def conferir(png, pdf, caixas, s):
    f = []
    im = Image.open(png)
    if im.size != (W, H): f.append(f"dimensão {im.size}")
    pg = open(pdf, "rb").read()
    import re
    mb = re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)", pg)
    if not mb or abs(float(mb.group(1)) - 595.28) > 1 or abs(float(mb.group(2)) - 841.89) > 1: f.append(f"PDF não é A4: {mb.groups() if mb else None}")
    x0, _, x1, _ = caixas["selo"]
    if abs((x0 + x1) / 2 - W / 2) > 2: f.append("selo fora do eixo")
    for k, (a, b, c, e) in caixas.items():
        if a < MARGEM or b < MARGEM or c > W - MARGEM or e > H - MARGEM: f.append(f"{k} dentro da margem de 10 mm")
    def lum(c):
        c = [v / 255 for v in c]; c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    a = np.asarray(im.convert("RGB").crop(tuple(int(v) for v in caixas["titulo"]))).reshape(-1, 3).astype(float)
    fundo_t = np.median(a[(a @ [0.299, 0.587, 0.114]) < 80], axis=0)
    cr = min((lum(hexc(s["paleta"][k])) + 0.05) / (lum(fundo_t) + 0.05) for k in ("texto", "titulo") if k in s["paleta"])
    if cr < 4.5: f.append(f"contraste {cr:.1f} < 4,5")
    return f, round(cr, 1)

if __name__ == "__main__":
    png, pdf, cx, s = gerar(sys.argv[1])
    falhas, cr = conferir(png, pdf, cx, s)
    print(png); print(pdf); print("contraste mínimo do título:", cr)
    print("PORTÃO:", "aprovado" if not falhas else "reprovado"); [print(" -", x) for x in falhas]
