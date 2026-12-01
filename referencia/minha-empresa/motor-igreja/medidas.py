#!/usr/bin/env python3
"""medidas.py — medidas de imagem e áudio da família `igreja` (usado por analisar.py e, via CLI, por verificar.js).

Módulo único para que o perfil (analisar) e o portão (verificar) meçam com a MESMA régua.

CLI (saída JSON em stdout):
  python medidas.py quadro  <video> <t> [<t> ...]        medidas de imagem em cada instante
  python medidas.py tremor  <video> <ss> <dur>           tremor residual (px, escala 1080) do trecho
  python medidas.py voz     <wav> [<wav2>]               medidas de áudio (piso, fala, SNR, 250-350 Hz, clipping)
"""
import json
import math
import subprocess
import sys

import cv2
import numpy as np
from scipy.ndimage import uniform_filter1d

LIMIAR_TREMOR = 1.0          # px (escala 1080 de largura): limite do residual de tremor depois de estabilizar (IG14)
ESTABILIZAR_PX = 0.7         # tremor medido acima disto => estabilizar o plano (a medida tem piso de ~0,25 px em câmera parada)
JANELA_SUAV = 7              # quadros (~0,23 s): média móvel que separa tremor (> ~4 Hz) de varrida e deriva lenta
ANGULO_PELE = 123.0

_yunet = None


def yunet():
    """detector de rosto YuNet (opencv_zoo, modelo em modelos/yunet.onnx; licença em modelos/LICENCA.md)."""
    global _yunet
    if _yunet is None:
        import os
        _yunet = cv2.FaceDetectorYN.create(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelos', 'yunet.onnx'), '', (320, 320), 0.6)
    return _yunet


# ---------------------------------------------------------------- leitura de quadros
def ler_quadros(arq, ss, dur, fps, w, h, vf_antes=None):
    """Gera quadros BGR (h, w, 3) do trecho [ss, ss+dur] a `fps`, já desrotacionados pelo ffmpeg. `vf_antes`: filtros aplicados antes
    do fps/scale (ex.: o recorte do plano, para medir o bruto no mesmo enquadramento do tratado)."""
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', str(ss)]
    if dur:
        cmd += ['-t', str(dur)]
    cmd += ['-i', arq, '-an', '-vf', (vf_antes + ',' if vf_antes else '') + f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=1 << 22)
    n = w * h * 3
    try:
        while True:
            b = p.stdout.read(n)
            if len(b) < n:
                break
            yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    finally:
        p.stdout.close()
        p.kill()
        p.wait()


# ---------------------------------------------------------------- imagem
def luma709(bgr):
    f = bgr.astype(np.float32)
    return 0.2126 * f[..., 2] + 0.7152 * f[..., 1] + 0.0722 * f[..., 0]


def angulo_tom(r, g, b):
    """ângulo do vectorscope (graus) de um RGB 0-255: U=(B-Y)/1.8556, V=(R-Y)/1.5748; pele fica perto de 123."""
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return math.degrees(math.atan2((r - y) / 1.5748, (b - y) / 1.8556)) % 360


NEUTRO_TOL = 0.30   # (max-min)/max abaixo do qual um pixel conta como neutro; a calibração por plano e o verificador usam 0,16 (só parede/teto de fato)


def neutro(bgr, luma=None):
    """média RGB das áreas neutras (baixa saturação, luma média) e a fração do quadro que elas ocupam."""
    f = bgr.astype(np.float32)
    mx, mn = f.max(2), f.min(2)
    y = luma709(bgr) if luma is None else luma
    m = ((mx - mn) < NEUTRO_TOL * np.maximum(mx, 1)) & (y > 80) & (y < 235)
    fr = float(m.mean())
    if m.sum() < 400:
        return None, fr
    px = f[m]
    return [float(px[:, 2].mean()), float(px[:, 1].mean()), float(px[:, 0].mean())], fr


def pele(bgr):
    """cor mediana da pele (RGB) nos rostos detectados (YuNet), ou []. Só pixels na faixa de pele do YCrCb."""
    H, W = bgr.shape[:2]
    esc = 720.0 / W if W > 720 else 1.0
    sm = cv2.resize(bgr, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA) if esc != 1.0 else bgr
    d = yunet()
    d.setInputSize((sm.shape[1], sm.shape[0]))
    _, fs = d.detect(sm)
    ycc = cv2.cvtColor(bgr, cv2.COLOR_BGR2YCrCb)
    cores = []
    for f in (fs if fs is not None else []):
        x, y, w, h = [int(v / esc) for v in f[:4]]
        if w < 0.035 * W:
            continue
        x, y = max(x, 0), max(y, 0)
        cx0, cx1, cy0, cy1 = x + int(w * .25), x + int(w * .75), y + int(h * .35), y + int(h * .85)
        reg = ycc[cy0:cy1, cx0:cx1]
        if reg.size == 0:
            continue
        cr, cb = reg[..., 1], reg[..., 2]
        m = (cr >= 133) & (cr <= 173) & (cb >= 77) & (cb <= 127) & (reg[..., 0] > 40)
        if m.mean() < 0.35 or m.sum() < 30:
            continue
        px = bgr[cy0:cy1, cx0:cx1][m]
        cores.append([float(np.median(px[:, 2])), float(np.median(px[:, 1])), float(np.median(px[:, 0]))])
    return cores


def ruido_escuro(bgr, luma=None):
    """Immerkaer em áreas planas escuras (luma < 80): sigma estimado em níveis 0-255. None se faltar área."""
    y = luma709(bgr) if luma is None else luma
    k = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], np.float32)
    lap = np.abs(cv2.filter2D(y, -1, k))
    gb = cv2.GaussianBlur(y, (0, 0), 2.0)
    grad = np.hypot(cv2.Sobel(gb, cv2.CV_32F, 1, 0), cv2.Sobel(gb, cv2.CV_32F, 0, 1))
    m = (y < 80) & (grad < 5.0)
    m = cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    if m.sum() < 3000:
        return None
    return float(lap[m].mean() * 0.2089)


def stats_quadro(bgr):
    y = luma709(bgr)
    return {
        'luma': float(y.mean()), 'p1': float(np.percentile(y, 1)), 'p99': float(np.percentile(y, 99)),
        'estourado': float((y > 250).mean()), 'esmagado': float((y < 6).mean()),
        'neutro': neutro(bgr, y), 'pele': pele(bgr), 'ruido': ruido_escuro(bgr, y),
    }


def lab_medio(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32).mean(0)
    return [float(lab[0] * 100 / 255), float(lab[1] - 128), float(lab[2] - 128)]


# ---------------------------------------------------------------- tremor
def deslocamentos(cinzas):
    """deslocamento global (dx, dy) entre quadros consecutivos (mediana de fluxo óptico LK em pontos de canto)."""
    out = []
    prev = None
    for g in cinzas:
        if prev is not None:
            pts = cv2.goodFeaturesToTrack(prev, 160, 0.01, 6)
            d = (0.0, 0.0)
            if pts is not None and len(pts) >= 8:
                nx, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None, winSize=(15, 15), maxLevel=2)
                ok = st.ravel() == 1
                if ok.sum() >= 8:
                    dd = (nx[ok] - pts[ok]).reshape(-1, 2)
                    d = (float(np.median(dd[:, 0])), float(np.median(dd[:, 1])))
            out.append(d)
        prev = g
    return np.array(out) if out else np.zeros((0, 2))


def tremor_de(desl, escala=1080 / 180):
    """RMS (px em 1080 de largura) do componente de alta frequência da trajetória; e série por quadro."""
    if len(desl) < 8:
        return 0.0, np.zeros(len(desl))
    traj = np.cumsum(desl, 0)
    hp = traj - uniform_filter1d(traj, JANELA_SUAV, axis=0, mode='nearest')
    mag = np.hypot(hp[:, 0], hp[:, 1]) * escala
    return float(np.sqrt((mag ** 2).mean())), mag


def tremor_trecho(arq, ss, dur, vf_antes=None):
    cin = (cv2.cvtColor(cv2.resize(q, (180, 320), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for q in ler_quadros(arq, ss, dur, 30, 360, 640, vf_antes))
    return tremor_de(deslocamentos(cin))[0]


# ---------------------------------------------------------------- áudio
def ler_audio(arq, sr=24000, ss=None, dur=None):
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error']
    if ss is not None:
        cmd += ['-ss', str(ss)]
    if dur is not None:
        cmd += ['-t', str(dur)]
    cmd += ['-i', arq, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']
    b = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    return np.frombuffer(b, np.float32), sr


def db(x):
    return 10 * math.log10(max(float(x), 1e-12))


def stats_audio(x, sr):
    """piso (p10 do RMS em janelas de 50 ms), fala (RMS das janelas do quartil alto), SNR, centróide e bandas da fala."""
    n = int(sr * 0.05)
    k = len(x) // n
    if k < 10:
        return None
    w = x[:k * n].reshape(k, n)
    pw = (w.astype(np.float64) ** 2).mean(1)
    rms_db = 10 * np.log10(np.maximum(pw, 1e-12))
    piso = float(np.percentile(rms_db, 10))
    corte = np.percentile(rms_db, 75)
    alto = pw[rms_db >= corte]
    fala = db(alto.mean())
    # espectro médio das janelas altas (FFT de 2048 amostras por janela de 50 ms, com Hann)
    nf = 2048
    jan = w[rms_db >= corte]
    hann = np.hanning(nf).astype(np.float32)
    P = np.zeros(nf // 2 + 1)
    for j in jan[:600]:
        seg = np.zeros(nf, np.float32)
        seg[:min(n, nf)] = j[:nf]
        P += np.abs(np.fft.rfft(seg * hann[:nf])) ** 2
    f = np.fft.rfftfreq(nf, 1 / sr)

    def banda(a, b):
        return float(P[(f >= a) & (f < b)].sum())

    tot = banda(100, 8000) + 1e-12
    cent = float((f[(f >= 100) & (f < 8000)] * P[(f >= 100) & (f < 8000)]).sum() / tot)
    return {
        'piso_db': round(piso, 1), 'fala_db': round(fala, 1), 'snr_db': round(fala - piso, 1),
        'centroide_hz': round(cent), 'e200_400_pct': round(100 * banda(200, 400) / tot, 1),
        'e250_350_pct': round(100 * banda(250, 350) / tot, 2), 'sibilancia_pct': round(100 * banda(5000, 8000) / tot, 1),
        'pico': round(float(np.abs(x).max()), 4),
    }


def medir_bgr(q):
    """medidas de um quadro 540x960: exposição, neutro (R-G, B-G), pele (ângulo), ruído em área escura, Lab médio."""
    global NEUTRO_TOL
    NEUTRO_TOL = 0.16
    s = stats_quadro(q)
    s['lab'] = lab_medio(q)
    n, fr = s['neutro']
    s['neutro_frac'], s['neutro'] = fr, n
    if n:
        s['neutro_rg'], s['neutro_bg'] = n[0] - n[1], n[2] - n[1]
    ang = [angulo_tom(*c) for c in s['pele']]
    s['pele_angulo'] = float(np.median(ang)) if ang else None
    s['pele'] = s['pele'][:3]
    return s


# ---------------------------------------------------------------- CLI
def main():
    modo = sys.argv[1]
    if modo == 'quadro':
        arq = sys.argv[2]
        res = []
        for t in sys.argv[3:]:
            q = next(ler_quadros(arq, float(t), 0.2, 30, 540, 960), None)
            res.append({'t': float(t), 'erro': 'sem quadro'} if q is None else {'t': float(t), **medir_bgr(q)})
        print(json.dumps(res))
    elif modo == 'imagem':
        res = []
        for a in sys.argv[2:]:
            q = cv2.imdecode(np.fromfile(a, dtype=np.uint8), cv2.IMREAD_COLOR)
            q = cv2.resize(q, (540, 960), interpolation=cv2.INTER_AREA)
            res.append({'arquivo': a, **medir_bgr(q)})
        print(json.dumps(res))
    elif modo == 'tremor':
        print(json.dumps({'rms_px': tremor_trecho(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else None), 'limiar_px': LIMIAR_TREMOR}))
    elif modo == 'voz':
        out = []
        for a in sys.argv[2:]:
            x, sr = ler_audio(a)
            s = stats_audio(x, sr) or {}
            s['arquivo'] = a
            out.append(s)
        print(json.dumps(out))


if __name__ == '__main__':
    main()
