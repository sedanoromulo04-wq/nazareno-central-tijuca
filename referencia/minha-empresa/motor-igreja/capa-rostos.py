#!/usr/bin/env python3
"""capa-rostos.py — ajudante do capa.js do motor igreja: acha quadros com rosto e mede onde o rosto está.

  python capa-rostos.py fundos <video> <pasta-saida> <n> [<json-evitar>]   painel de n quadros candidatos + fundos.json
  python capa-rostos.py rosto  <video> <t>                                  {"rosto": {x,y,w,h,score} | null} no instante t

Detector: YuNet (modelos/yunet.onnx, mesma régua de medidas.py). "Olhos abertos" é HEURÍSTICA: contraste local
(desvio-padrão da luma) num retalho em volta de cada olho; pálpebra fechada dá retalho liso. Confira a olho no painel.
`json-evitar`: {"flashes":[s...], "pb":[{"de":s,"ate":s}...], "fim":s}: instantes que a capa não pode usar
(clarão branco, preto e branco, preto final).
"""
import json
import os
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))


def detector(w, h):
    d = cv2.FaceDetectorYN.create(os.path.join(AQUI, 'modelos', 'yunet.onnx'), '', (w, h), 0.6)
    return d


def quadro_em(cap, t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
    ok, q = cap.read()
    return q if ok else None


def rostos(det, bgr):
    h, w = bgr.shape[:2]
    det.setInputSize((w, h))
    _, f = det.detect(bgr)
    return [] if f is None else f


def maior(f):
    return max(f, key=lambda r: r[2] * r[3]) if len(f) else None


def olhos(gray, r):
    """média do desvio-padrão da luma num retalho em volta de cada olho (landmarks 4-7 do YuNet: olho dir. x,y; olho esq. x,y)."""
    fw = r[2]
    lado = max(6, int(fw * 0.16)); alto = max(4, int(fw * 0.07))
    vals = []
    for (ex, ey) in ((r[4], r[5]), (r[6], r[7])):
        x0, y0 = int(ex - lado), int(ey - alto)
        x1, y1 = int(ex + lado), int(ey + alto)
        x0, y0 = max(0, x0), max(0, y0)
        p = gray[y0:y1, x0:x1]
        vals.append(float(p.std()) if p.size else 0.0)
    return float(np.mean(vals))


def proibido(t, ev):
    if not ev:
        return False
    if any(abs(t - f) < 0.2 for f in ev.get('flashes', [])):
        return True
    if any(p['de'] - 0.1 <= t <= p['ate'] + 0.1 for p in ev.get('pb', [])):
        return True
    if t > ev.get('fim', 1e9) - 0.1 or t < 0.3:
        return True
    return False


def cmd_fundos(video, saida, n, ev):
    cap = cv2.VideoCapture(video)
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / (cap.get(cv2.CAP_PROP_FPS) or 30.0)
    H0 = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); W0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    det = detector(W0 // 2, H0 // 2)
    cand = []
    t = 0.4
    while t < dur - 0.1:
        if not proibido(t, ev):
            q = quadro_em(cap, t)
            if q is not None:
                gray = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY)
                luma = float(gray.mean())
                r = maior(rostos(det, cv2.resize(q, (W0 // 2, H0 // 2), interpolation=cv2.INTER_AREA)))   # meia resolução: 4x mais rápido
                if r is not None:
                    r = r * 2.0; r[14] /= 2.0                  # volta às coordenadas de 1080x1920 (a nota não escala)
                if r is not None and 40 < luma < 215:
                    nitidez = float(cv2.Laplacian(cv2.resize(gray, (W0 // 2, H0 // 2)), cv2.CV_64F).var())
                    cand.append({'t': round(t, 2), 'rosto': [round(float(v), 1) for v in r[:4]], 'score': round(float(r[14]), 3),
                                 'olhos': round(olhos(gray, r), 1), 'nitidez': round(nitidez, 1), 'luma': round(luma, 1)})
        t += 0.5
    if not cand:
        print('nenhum quadro com rosto detectado', file=sys.stderr); sys.exit(1)
    on = max(c['olhos'] for c in cand) or 1.0
    nn = max(c['nitidez'] for c in cand) or 1.0
    for c in cand:
        c['pontos'] = round(0.45 * c['score'] + 0.35 * c['olhos'] / on + 0.20 * c['nitidez'] / nn, 4)
    cand.sort(key=lambda c: -c['pontos'])
    esc = []
    for c in cand:                      # 12 melhores com pelo menos 1,5 s entre si, para o painel cobrir a peça toda
        if all(abs(c['t'] - e['t']) >= 1.5 for e in esc):
            esc.append(c)
        if len(esc) == n:
            break
    esc.sort(key=lambda c: c['t'])
    os.makedirs(saida, exist_ok=True)
    cols = 4; tw, th = 270, 480
    linhas = (len(esc) + cols - 1) // cols
    painel = np.zeros((linhas * th, cols * tw, 3), np.uint8)
    for i, c in enumerate(esc):
        q = quadro_em(cap, c['t'])
        m = cv2.resize(q, (tw, th), interpolation=cv2.INTER_AREA)
        rx, ry, rw, rh = c['rosto']
        x, y, w, h = rx * tw / W0, ry * th / H0, rw * tw / W0, rh * th / H0
        cv2.rectangle(m, (int(x), int(y)), (int(x + w), int(y + h)), (61, 200, 255), 1)
        cv2.rectangle(m, (0, 0), (150, 22), (0, 0, 0), -1)
        cv2.putText(m, f"{i + 1}  t={c['t']}s", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        c['n'] = i + 1
        painel[(i // cols) * th:(i // cols + 1) * th, (i % cols) * tw:(i % cols + 1) * tw] = m
    cv2.imwrite(os.path.join(saida, 'fundos.jpg'), painel, [cv2.IMWRITE_JPEG_QUALITY, 90])
    with open(os.path.join(saida, 'fundos.json'), 'w', encoding='utf-8') as f:
        json.dump({'video': video, 'candidatos': esc, 'nota': 'olhos = contraste local em volta dos olhos (heuristica); rosto = caixa YuNet x,y,w,h em px de 1080x1920'}, f, ensure_ascii=False, indent=2)
    print(json.dumps(esc, ensure_ascii=False))


def cmd_rosto(video, t):
    cap = cv2.VideoCapture(video)
    q = quadro_em(cap, t)
    if q is None:
        print(json.dumps({'rosto': None, 'erro': 'quadro ilegivel'})); return
    r = maior(rostos(detector(q.shape[1], q.shape[0]), q))
    print(json.dumps({'rosto': None if r is None else {'x': float(r[0]), 'y': float(r[1]), 'w': float(r[2]), 'h': float(r[3]), 'score': float(r[14])}}))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'fundos':
        cmd_fundos(a[1], a[2], int(a[3]), json.loads(a[4]) if len(a) > 4 else None)
    elif a[0] == 'rosto':
        cmd_rosto(a[1], float(a[2]))
    else:
        sys.exit('uso: capa-rostos.py fundos|rosto ...')
