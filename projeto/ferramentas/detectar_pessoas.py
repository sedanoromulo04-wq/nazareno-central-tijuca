#!/usr/bin/env python3
"""Mapa de pessoas de uma foto (D-033): rostos (YuNet) + silhueta de pessoa (U²-Net human seg).
Devolve tudo em fração da imagem, para o enquadramento automático (enquadrar.py) e para o portão de enquadramento.
Modelos (fora do git, baixados uma vez para saidas/modelos/):
  YuNet  https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
  U²-Net https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx
Só caixa e máscara; nenhuma identificação de pessoa."""
import os, urllib.request
import numpy as np
from PIL import Image, ImageFilter
R = os.environ.get("CENTRAL_RAIZ", ".")
MOD = os.path.join(R, "saidas/modelos")
URL = {"face_detection_yunet_2023mar.onnx": "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
       "u2net_human_seg.onnx": "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx"}

def _modelo(nome):
    p = os.path.join(MOD, nome)
    if not os.path.exists(p):
        os.makedirs(MOD, exist_ok=True); urllib.request.urlretrieve(URL[nome], p)
    return p

_det = {}
def rostos(im, limiar=0.6):
    """Lista de rostos [x0, y0, x1, y1, confiança] em fração. Roda em 2 escalas e também espelhada (perfil)."""
    import cv2
    a = np.asarray(im.convert("RGB"))[:, :, ::-1]
    h, w = a.shape[:2]; achados = []
    for lado in (640, 1024):
        s = lado / max(w, h); b = cv2.resize(a, (int(w * s), int(h * s)))
        for esp in (False, True):
            c = b[:, ::-1] if esp else b
            if "y" not in _det: _det["y"] = cv2.FaceDetectorYN.create(_modelo("face_detection_yunet_2023mar.onnx"), "", (10, 10), limiar, 0.3, 5000)
            d = _det["y"]; d.setInputSize((c.shape[1], c.shape[0])); _, f = d.detect(c)
            for r in (f if f is not None else []):
                x, y, fw, fh = r[:4] / s; conf = float(r[-1])
                if esp: x = w - x - fw
                achados.append([x / w, y / h, (x + fw) / w, (y + fh) / h, conf])
    # junta duplicatas (IoU > 0.3)
    achados.sort(key=lambda r: -r[4]); fim = []
    for r in achados:
        if all(_iou(r, q) < 0.3 for q in fim): fim.append(r)
    return [[round(v, 4) for v in r] for r in fim]

def _iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy; u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u else 0

def silhueta(im, lado=320):
    """Máscara de pessoa (L, mesmo tamanho da foto), 0..255."""
    import onnxruntime as ort
    if "u" not in _det: _det["u"] = ort.InferenceSession(_modelo("u2net_human_seg.onnx"), providers=["CPUExecutionProvider"])
    s = _det["u"]
    x = np.asarray(im.convert("RGB").resize((lado, lado), Image.BILINEAR)).astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    m = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / max(m.max() - m.min(), 1e-6)
    return Image.fromarray((m * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR)

def mapa(im):
    """Mapa completo: rostos, máscara reduzida (64 px de largura) e caixa da silhueta."""
    m = silhueta(im)
    peq = m.resize((64, max(1, round(64 * im.height / im.width))), Image.BILINEAR)
    a = np.asarray(m) > 128
    ys, xs = np.nonzero(a)
    caixa = [xs.min() / im.width, ys.min() / im.height, xs.max() / im.width, ys.max() / im.height] if len(xs) else None
    return {"rostos": rostos(im), "silhueta_caixa": caixa, "mascara": peq}
