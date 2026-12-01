"""
ocupacao.py — onde a pessoa está no quadro, por janela de tempo (lê a máscara de recorte.py).
Uso: python -X utf8 ocupacao.py <mascara.mp4> <janelas.json>
  janelas.json: {"fps": 30, "janelas": [[t0, t1], ...]}
  → stdout JSON: {"grade": [54, 96], "celula_px": 20, "janelas": [{"media": [[...54 valores 0-1...] x 96 linhas], "maximo": [...], "quadros": n}]}
"media" é a média da máscara (0 = fundo, 1 = pessoa) nos quadros da janela e "maximo" o percentil 95 no tempo, em células de
20x20 px do quadro 1080x1920. O compor.js usa o "maximo" para achar o topo da cabeça e pôr a palavra vermelha acima dela.
"""
import json
import subprocess
import sys

import numpy as np

GW, GH = 54, 96


def main():
    mascara, cfg = sys.argv[1], json.load(open(sys.argv[2], encoding='utf8'))
    fps = cfg.get('fps', 30)
    p = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', mascara, '-vf', f'scale={GW}:{GH}:flags=area',
                        '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True)
    q = np.frombuffer(p.stdout, np.uint8).reshape(-1, GH, GW).astype(np.float32) / 255.0
    out = []
    for t0, t1 in cfg['janelas']:
        a, b = max(0, int(round(t0 * fps))), min(len(q), max(int(round(t0 * fps)) + 1, int(round(t1 * fps))))
        sel = q[a:b]
        media = sel.mean(axis=0) if len(sel) else np.zeros((GH, GW), np.float32)
        # percentil 95 no tempo: onde a pessoa chega na janela (cabeça que sobe, braço erguido), sem um quadro ruim decidir
        maximo = np.percentile(sel, 95, axis=0) if len(sel) else np.zeros((GH, GW), np.float32)
        out.append({'media': np.round(media, 3).tolist(), 'maximo': np.round(maximo, 3).tolist(), 'quadros': int(len(sel))})
    print(json.dumps({'grade': [GW, GH], 'celula_px': 20, 'janelas': out}))


if __name__ == '__main__':
    main()
