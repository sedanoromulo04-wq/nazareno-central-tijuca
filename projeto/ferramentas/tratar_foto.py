#!/usr/bin/env python3
"""Tratamento de foto de culto (D-029): enquadramento (recorte que tira o que sujou o quadro), níveis, equilíbrio de cor
para o azul da marca, contraste local, vinheta. Tudo por código, determinístico, sem IA generativa.
As fotos de origem saem de celular com luz de palco (roxo/vermelho/laranja saturados e sombras sem detalhe)."""
import numpy as np
from PIL import Image, ImageFilter, ImageOps

NAVY, MEIO, CREME = np.array([8, 20, 40]) / 255, np.array([86, 128, 146]) / 255, np.array([240, 236, 224]) / 255

def _rampa(lum):
    t = lum[..., None]
    lo = NAVY + (MEIO - NAVY) * np.clip(t / 0.5, 0, 1)
    hi = MEIO + (CREME - MEIO) * np.clip((t - 0.5) / 0.5, 0, 1)
    return np.where(t < 0.5, lo, hi)

def _azul_da_marca(im, alvo=208.0):
    """Puxa o roxo/azul-royal de palco (200°–330°) para o azul petróleo da marca; vermelho e pele (fora da faixa) ficam."""
    h, s_, v = [np.asarray(c).astype(np.float32) for c in im.convert("HSV").split()]
    ang = h * 360 / 255
    w = np.clip((ang - 195) / 25, 0, 1) * np.clip((345 - ang) / 25, 0, 1) * np.clip(s_ / 255 / 0.25, 0, 1)
    vm = np.clip((s_ / 255 - 0.55) / 0.3, 0, 1) * (((ang < 18) | (ang > 340)).astype(np.float32))   # vermelho berrante (cadeira, luz): baixa; pele fica
    ang = ang + w * (alvo - ang) * 0.85
    h2 = Image.fromarray(np.clip(ang * 255 / 360, 0, 255).astype(np.uint8))
    s2 = Image.fromarray(np.clip(s_ * (1 - 0.25 * w) * (1 - 0.5 * vm), 0, 255).astype(np.uint8))
    return Image.merge("HSV", (h2, s2, Image.fromarray(v.astype(np.uint8)))).convert("RGB")

def recortar(im, caixa):
    """caixa = (x0, y0, x1, y1) em fração da foto."""
    if not caixa: return im
    w, h = im.size
    return im.crop((int(caixa[0] * w), int(caixa[1] * h), int(caixa[2] * w), int(caixa[3] * h)))

def tratar(im, mistura=0.5, sat=0.74, gama=1.0, contraste=0.35, vinheta=0.28, sombras=0.18, nitidez=0.5, original=False):
    """original=True: mantém a COR da foto (só níveis, sombras, contraste leve, vinheta e nitidez), sem tom azul nem corte de saturação.
    mistura: quanto do tom azul da marca entra (forte nas sombras, leve nas altas luzes, para a pele não azular)."""
    im = im.convert("RGB")
    if max(im.size) > 1800: im.thumbnail((1800, 1800), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    if original: mistura, sat, contraste, vinheta, sombras = 0.0, 1.0, 0.22, 0.18, 0.12
    if not original:
        im = _azul_da_marca(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))); a = np.asarray(im).astype(np.float32) / 255
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    lo, hi = np.percentile(lum, (0.8, 99.6)); a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1)           # níveis
    a = a ** (1 / gama)
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    a = a + (1 - lum[..., None]) ** 3 * sombras                                                           # abre sombras
    a = np.clip(a, 0, 1); lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    g = lum[..., None]; a = np.clip(g + (a - g) * sat, 0, 1)                                              # tira saturação de palco
    peso = mistura * (1 - np.clip((lum - 0.35) / 0.65, 0, 1) * 0.7)[..., None]                            # tom azul: forte nas sombras
    a = a * (1 - peso) + _rampa(lum) * peso
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    s = lum * lum * (3 - 2 * lum); a = np.clip(a + (s - lum)[..., None] * contraste, 0, 1)               # curva em S
    h, w = lum.shape; yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.46) / (h / 2)) ** 2)
    a = a * (1 - vinheta * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]                                      # vinheta
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if nitidez: out = out.filter(ImageFilter.UnsharpMask(radius=max(out.width // 600, 1.5), percent=int(110 * nitidez), threshold=2))
    return out

def abafar(im, caixa, raio=28, escurecer=0.55, cor=(8, 20, 40)):
    """Retoque: borra e escurece uma região (cartaz com texto atrás da pessoa) sem tocar no resto. caixa em fração da foto."""
    from PIL import ImageDraw
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rectangle((int(caixa[0] * w), int(caixa[1] * h), int(caixa[2] * w), int(caixa[3] * h)), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(max(w // 40, 6)))
    b = im.filter(ImageFilter.GaussianBlur(raio * w / 1200))
    b = Image.blend(b, Image.new("RGB", im.size, cor), escurecer)
    return Image.composite(b, im, m)
