#!/usr/bin/env python3
"""Enquadramento automático de pessoas em moldura de template (D-033).

Regras tiradas do slide 2 da referência oficial (REF-H) e escritas em `projeto/design/enquadramento.md`:
  - rosto nunca cortado pela borda da moldura nem coberto por outra moldura, etiqueta ou texto;
  - mão erguida e cabeça cabem com folga em cima (a silhueta da pessoa principal não perde o topo);
  - rosto principal no terço de cima (linha-alvo por papel), centro ou terço na horizontal;
  - tamanho do rosto por papel (plano aberto na moldura grande, plano médio na média, plano próximo no Kids);
  - sem ampliar a foto além do que ela aguenta.
O motor procura sozinho o melhor recorte (zoom e posição) e endireita a foto torta. O portão `conferir` refaz
as contas no slide pronto e reprova o que quebrar regra; nada disso passa pelo modelo (princípio 8)."""
import math
import numpy as np
from PIL import Image

# papel da moldura -> (linha-alvo do rosto, faixa de altura do rosto em fração da moldura)
PAPEL = {
    "grande": (0.36, (0.09, 0.22)),
    "media":  (0.34, (0.11, 0.24)),
    "pequena": (0.38, (0.14, 0.32)),
    "kids":   (0.38, (0.16, 0.34)),
    "alta":   (0.30, (0.08, 0.18)),
    "capa":   (0.18, (0.00, 0.08)),
}

# ---------------------------------------------------------------- ângulo
def endireitar(im, limite=5.0, minimo=0.4):
    """Mede a inclinação pelas linhas quase verticais (parede, coluna, porta) e gira a foto para alinhar.
    Devolve (imagem, ângulo aplicado). Não mexe se a inclinação for menor que `minimo` ou maior que `limite`."""
    import cv2
    g = np.asarray(im.convert("L"))
    s = 900 / max(g.shape); g2 = cv2.resize(g, (int(g.shape[1] * s), int(g.shape[0] * s)))
    e = cv2.Canny(g2, 60, 160)
    L = cv2.HoughLinesP(e, 1, np.pi / 720, 80, minLineLength=int(0.12 * max(g2.shape)), maxLineGap=6)
    if L is None: return im, 0.0
    angs, pes, xs = [], [], []
    for x1, y1, x2, y2 in L.reshape(-1, 4):
        dx, dy = x2 - x1, y2 - y1
        if abs(dy) < 1: continue
        a = math.degrees(math.atan2(float(dx), float(dy)))   # 0 = vertical
        if a > 90: a -= 180
        if a < -90: a += 180
        if abs(a) <= limite:
            angs.append(a); pes.append(math.hypot(dx, dy)); xs.append((x1 + x2) / 2 / g2.shape[1])
    if len(angs) < 4: return im, 0.0
    o = np.argsort(angs); a = np.array(angs)[o]; w = np.array(pes)[o]; xs = np.array(xs)[o]
    med = float(a[np.searchsorted(np.cumsum(w), w.sum() / 2)])   # mediana ponderada
    if abs(med) < minimo: return im, 0.0
    ok = np.abs(a - med) <= 1.5
    if w[ok].sum() < 0.4 * w.sum(): return im, 0.0          # sem consenso entre as linhas: não gira
    if np.ptp(xs[ok]) < 0.3: return im, 0.0                 # linhas só num canto: é perspectiva da lente, não foto torta
    r = im.rotate(-med, resample=Image.BICUBIC, expand=False)
    # corta a borda vazia deixada pela rotação (retângulo inscrito)
    W, H = im.size; t = math.tan(math.radians(abs(med)))
    dx, dy = int(H * t / 2) + 2, int(W * t / 2) + 2
    return r.crop((dx, dy, W - dx, H - dy)), round(med, 2)

# ---------------------------------------------------------------- escolha do recorte
def _principais(rostos):
    if not rostos: return [], []
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    amax = max(area(r) for r in rostos)
    p = [r for r in rostos if area(r) >= 0.35 * amax and r[4] >= 0.7]
    s = [r for r in rostos if r not in p]
    return p, s

def _dentro(r, j, m=0.0):
    """rosto r (fração da foto) inteiro dentro da janela j (fração da foto) com margem m (fração da janela)."""
    mw, mh = (j[2] - j[0]) * m, (j[3] - j[1]) * m
    return r[0] >= j[0] + mw and r[2] <= j[2] - mw and r[1] >= j[1] + mh and r[3] <= j[3] - mh

def _fora(r, j):
    return r[2] <= j[0] or r[0] >= j[2] or r[3] <= j[1] or r[1] >= j[3]

def _na_janela(r, j):
    """caixa r (fração da foto) em fração da janela."""
    w, h = j[2] - j[0], j[3] - j[1]
    return [(r[0] - j[0]) / w, (r[1] - j[1]) / h, (r[2] - j[0]) / w, (r[3] - j[1]) / h]

def _cruza(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])

def _inter(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))

def escolher(img_wh, mapa, w, h, papel, oclusoes=(), zona_titulo=None):
    """Melhor janela (x0, y0, x1, y1 em fração da foto) para uma moldura w x h.
    oclusoes: caixas em fração da MOLDURA onde rosto não pode ficar (outra moldura por cima, etiqueta, texto).
    zona_titulo (só capa): caixa em fração da moldura onde rosto grande é penalizado."""
    IW, IH = img_wh; asp = w / h
    alvo_y, (fmin, fmax) = PAPEL[papel]
    P, S = _principais(mapa["rostos"])
    M = np.asarray(mapa["mascara"]).astype(np.float32) / 255; mh_, mw_ = M.shape
    tot = M.sum() + 1e-6
    SA = np.zeros((mh_ + 1, mw_ + 1)); SA[1:, 1:] = M.cumsum(0).cumsum(1)
    soma = lambda y0, y1, x0, x1: SA[y1, x1] - SA[y0, x1] - SA[y1, x0] + SA[y0, x0]
    linha_max = M.max(axis=1)
    oc = [(o[0] - 0.02, o[1] - 0.02, o[2] + 0.02, o[3] + 0.02) for o in oclusoes]
    # topo da pessoa principal (mão erguida): linha mais alta da silhueta nas colunas dos rostos principais
    melhor = None
    base_w = min(1.0, asp * IH / IW)          # largura máxima da janela em fração da foto
    for z in np.arange(1.0, 3.21, 0.08):
        jw = base_w / z; jh = jw * IW / IH / asp
        if jh > 1.0: continue
        px = max(1, round((1 - jw) / 0.025)); py = max(1, round((1 - jh) / 0.025))
        for ix in range(px + 1):
            x0 = (1 - jw) * ix / px if px else 0
            for iy in range(py + 1):
                y0 = (1 - jh) * iy / py if py else 0
                j = (x0, y0, x0 + jw, y0 + jh)
                pen, duro = 0.0, 0
                # 1. rosto principal inteiro dentro, com folga; nenhum rosto relevante cortado ao meio
                for r in P:
                    if not _dentro(r, j, 0.03): duro += 1
                hmax = max([r[3] - r[1] for r in P] or [0])
                for r in S:
                    if (r[3] - r[1]) >= 0.4 * hmax and not (_dentro(r, j, 0.0) or _fora(r, j)): duro += 1
                    elif not (_dentro(r, j) or _fora(r, j)): pen += 0.6
                # 2. rosto fora das áreas cobertas
                for r in P + S:
                    if _dentro(r, j) or not _fora(r, j):
                        rj = _na_janela(r, j)
                        if any(_cruza(rj, o) for o in oc): duro += 1 if r in P else 0; pen += 0 if r in P else 1.0
                if duro: continue
                # 3. silhueta: quanto da pessoa fica, e o topo (mão erguida) não pode ser cortado
                cx0, cx1 = int(j[0] * mw_), max(int(j[0] * mw_) + 1, int(math.ceil(j[2] * mw_)))
                cy0, cy1 = int(j[1] * mh_), max(int(j[1] * mh_) + 1, int(math.ceil(j[3] * mh_)))
                cx1 = min(cx1, mw_); cy1 = min(cy1, mh_)
                dentro = soma(cy0, cy1, cx0, cx1) / tot
                acima = soma(0, cy0, cx0, cx1) / tot          # pedaço da pessoa cortado em cima (cabeça, mão)
                lados = (tot - soma(0, mh_, cx0, cx1)) / tot
                pen += 6.0 * acima + 1.2 * lados * (0.5 if papel == "capa" else 1.0)
                pen += 1.5 * (1 - dentro) if papel != "capa" else 0
                ench = soma(cy0, cy1, cx0, cx1) / max((cy1 - cy0) * (cx1 - cx0), 1)
                if papel != "capa": pen += 1.5 * max(0, 0.22 - ench) + 0.8 * max(0, ench - 0.75)
                # 4. composição: rosto principal na linha-alvo e no centro ou terço
                if P:
                    fx = np.mean([(r[0] + r[2]) / 2 for r in P]); fy = np.mean([(r[1] + r[3]) / 2 for r in P])
                    ux, uy = (fx - j[0]) / jw, (fy - j[1]) / jh
                    pen += 4.0 * (uy - alvo_y) ** 2 + 2.5 * min((ux - c) ** 2 for c in (0.38, 0.5, 0.62))
                    fh = hmax / jh
                    if fh < fmin: pen += 6.0 * math.log(fmin / max(fh, 1e-3)) ** 2
                    if fh > fmax: pen += 6.0 * math.log(fh / fmax) ** 2
                elif papel != "capa":   # pessoa de costas: o topo da silhueta faz o papel do rosto
                    ys = np.nonzero(M[:, cx0:cx1].max(axis=1) > 0.5)[0]
                    if len(ys):
                        topo = ys.min() / mh_; uy = (topo - j[1]) / jh
                        pen += 3.0 * (uy - 0.08) ** 2
                # 5. capa: rosto grande sob o título pesa; gente no alto e nas laterais ajuda
                if papel == "capa" and zona_titulo:
                    for r in P + S:
                        rj = _na_janela(r, j)
                        a = _inter(rj, zona_titulo) / max((rj[2] - rj[0]) * (rj[3] - rj[1]), 1e-6)
                        if r in P and a > 0 and (rj[3] - rj[1]) > 0.09: duro += 1      # rosto grande sob o título: proibido
                        pen += 30.0 * a * (rj[3] - rj[1])
                    if duro: continue
                    yy = cy0 + max(1, int((cy1 - cy0) * 0.3)); topo_ = soma(cy0, yy, cx0, cx1) / max((yy - cy0) * (cx1 - cx0), 1)
                    pen += 1.0 * max(0, 0.25 - topo_)
                # 6. resolução: não ampliar demais
                larg_px = jw * IW
                if larg_px < 0.6 * w: pen += 4.0 * (0.6 * w / larg_px - 1)
                pen += 0.02 * (z - 1)
                if melhor is None or pen < melhor[0]: melhor = (pen, j, round(float(z), 2))
    if melhor is None:   # nenhuma janela cumpre as regras duras: devolve a mais larga centrada no rosto e avisa
        jw = base_w; jh = jw * IW / IH / asp
        fx, fy = (np.mean([(r[0] + r[2]) / 2 for r in P]), np.mean([(r[1] + r[3]) / 2 for r in P])) if P else (0.5, 0.4)
        x0 = min(max(fx - jw / 2, 0), 1 - jw); y0 = min(max(fy - alvo_y * jh, 0), 1 - jh)
        return {"janela": (x0, y0, x0 + jw, y0 + jh), "nota": 99.0, "zoom": 1.0, "viavel": False}
    return {"janela": melhor[1], "nota": round(melhor[0], 3), "zoom": melhor[2], "viavel": True}

def recortar_janela(im, j, w, h):
    W, H = im.size
    c = im.crop((int(j[0] * W), int(j[1] * H), int(j[2] * W), int(j[3] * H)))
    return c.resize((w, h), Image.LANCZOS)

# ---------------------------------------------------------------- portão
def conferir(moldura, mapa, janela, oclusoes=(), papel="grande", zona_titulo=None):
    """Confere uma moldura pronta. Devolve lista de falhas (vazia = passou) e números de apoio."""
    falhas = []; P, S = _principais(mapa["rostos"])
    hmax = max([r[3] - r[1] for r in P] or [0])
    for r in P:
        if not _dentro(r, janela, 0.0): falhas.append(f"{moldura}: rosto principal cortado pela borda")
    for r in S:
        if (r[3] - r[1]) >= 0.4 * hmax and not (_dentro(r, janela) or _fora(r, janela)):
            falhas.append(f"{moldura}: rosto cortado pela borda")
    for r in P + S:
        if not _fora(r, janela):
            rj = _na_janela(r, janela)
            if any(_cruza(rj, o) for o in oclusoes) and (r in P or (r[3] - r[1]) >= 0.4 * hmax):
                falhas.append(f"{moldura}: rosto coberto por outra moldura, etiqueta ou texto")
    M = np.asarray(mapa["mascara"]).astype(np.float32) / 255; mh_, mw_ = M.shape
    cx0, cx1 = int(janela[0] * mw_), int(math.ceil(janela[2] * mw_)); cy0 = int(janela[1] * mh_)
    acima = M[:cy0, cx0:cx1].sum() / (M.sum() + 1e-6)
    if papel != "capa" and acima > 0.04: falhas.append(f"{moldura}: topo da pessoa (cabeça ou mão) cortado ({acima:.0%} da silhueta)")
    info = {"rostos_dentro": sum(1 for r in P + S if _dentro(r, janela)), "topo_cortado": round(float(acima), 3)}
    if P:
        fh = hmax / (janela[3] - janela[1]); info["rosto_altura"] = round(fh, 3)
        if papel == "capa" and zona_titulo:
            for r in P:
                rj = _na_janela(r, janela)
                if _cruza(rj, zona_titulo) and (rj[3] - rj[1]) > 0.09: falhas.append(f"{moldura}: rosto grande sob o título")
    return falhas, info
