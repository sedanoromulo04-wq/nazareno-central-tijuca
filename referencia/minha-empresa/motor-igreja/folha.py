#!/usr/bin/env python3
"""folha.py — monta a folha antes|depois: pares lado a lado (ANTES à esquerda, DEPOIS à direita), 3 pares por linha.
Uso: python folha.py saida.jpg antes1.png depois1.png antes2.png depois2.png ..."""
import sys
import cv2
import numpy as np

saida, arqs = sys.argv[1], sys.argv[2:]
w, h = 360, 640
def ler(p):
    return cv2.resize(cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR), (w, h), interpolation=cv2.INTER_AREA)
pares = []
for i in range(0, len(arqs), 2):
    a, d = ler(arqs[i]), ler(arqs[i + 1])
    for img, nome in ((a, 'ANTES'), (d, 'DEPOIS')):
        cv2.rectangle(img, (0, 0), (88 if nome == 'ANTES' else 100, 24), (0, 0, 0), -1)
        cv2.putText(img, nome, (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    pares.append(np.hstack([a, np.full((h, 4, 3), 255, np.uint8), d]))
cols = 3
while len(pares) % cols:
    pares.append(np.zeros_like(pares[0]))
sep = np.full((6, pares[0].shape[1] * cols + 12 * (cols - 1), 3), 255, np.uint8)
linhas = []
for r in range(0, len(pares), cols):
    partes = []
    for p in pares[r:r + cols]:
        partes += [p, np.full((h, 12, 3), 255, np.uint8)]
    linhas += [np.hstack(partes[:-1]), sep]
cv2.imwrite(saida, np.vstack(linhas[:-1]), [cv2.IMWRITE_JPEG_QUALITY, 92])
