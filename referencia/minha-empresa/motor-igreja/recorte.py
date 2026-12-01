"""Máscara da pessoa (pregador) por quadro, para a palavra vermelha gigante passar ATRÁS dela (referência Dd_9u).
Segmentação semântica DeepLabV3 ResNet101 (torchvision, BSD; pesos do download.pytorch.org), classe "person", em CPU,
só nos quadros das janelas pedidas, um quadro sim, um não (o do meio repete o anterior); fora delas e nos planos sem
câmera a máscara é preta (ninguém na frente). A borda grossa do modelo é colada às bordas reais da imagem por filtro
guiado (He et al., 2010) com o próprio quadro como guia: sem isso o recorte sai em bolha e o vermelho mostra um halo.

Uso: python -X utf8 recorte.py <video.mp4> <saida-mascara.mp4> <janelas.json>
janelas.json: {"fps": 30, "w": 1080, "h": 1920, "janelas": [[t0, t1], ...], "sem_pessoa": [[t0, t1], ...]}
Saída: vídeo cinza (branco = pessoa) do tamanho e duração do vídeo de entrada, sem compressão de borda (crf 8)."""
import sys, json, subprocess
import numpy as np, cv2, torch
from torchvision.models.segmentation import deeplabv3_resnet101, DeepLabV3_ResNet101_Weights

entrada, saida, jan_arq = sys.argv[1], sys.argv[2], sys.argv[3]
cfg = json.load(open(jan_arq, encoding='utf-8'))
fps, W, H = cfg['fps'], cfg['w'], cfg['h']
janelas, sem = cfg['janelas'], cfg.get('sem_pessoa', [])
dentro = lambda t, js: any(a <= t <= b for a, b in js)

torch.set_num_threads(max(1, torch.get_num_threads()))
pesos = DeepLabV3_ResNet101_Weights.DEFAULT
modelo = deeplabv3_resnet101(weights=pesos).eval()
PESSOA = pesos.meta['categories'].index('person')
MEDIA = np.array([0.485, 0.456, 0.406], np.float32); DESVIO = np.array([0.229, 0.224, 0.225], np.float32)
LADO = 640  # lado maior na inferência

def filtro_guiado(guia, p, r=12, eps=1e-3):
    """Filtro guiado em meia resolução: a máscara herda as bordas do quadro (cabelo, ombro, mão)."""
    caixa = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mi, mp = caixa(guia), caixa(p)
    a = (caixa(guia * p) - mi * mp) / (caixa(guia * guia) - mi * mi + eps)
    b = mp - a * mi
    return caixa(a) * guia + caixa(b)

cap = cv2.VideoCapture(entrada)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                       '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', saida], stdin=subprocess.PIPE)
anterior, ultimo, n, feitos = None, None, 0, 0
preto = np.zeros((H, W), np.uint8)
with torch.inference_mode():
    while True:
        ok, q = cap.read()
        if not ok: break
        t = n / fps; n += 1
        if not dentro(t, janelas) or dentro(t, sem):
            anterior = None; ultimo = None; ff.stdin.write(preto.tobytes()); continue
        if ultimo is not None and n % 2 == 0:          # um quadro sim, um não
            ff.stdin.write(ultimo); continue
        h, w = q.shape[:2]; s = LADO / max(h, w)
        x = cv2.resize(q, (int(w * s) // 8 * 8, int(h * s) // 8 * 8), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255
        x = torch.from_numpy(((x - MEDIA) / DESVIO).transpose(2, 0, 1)).unsqueeze(0)
        p = torch.softmax(modelo(x)['out'][0], 0)[PESSOA].numpy()
        # suavização no tempo (sem tremular a borda), depois borda colada à imagem pelo filtro guiado
        anterior = p if anterior is None else 0.6 * p + 0.4 * cv2.resize(anterior, (p.shape[1], p.shape[0]))
        meio = (W // 2, H // 2)
        guia = cv2.cvtColor(cv2.resize(q, meio, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        pm = cv2.resize(anterior, meio, interpolation=cv2.INTER_CUBIC)
        m = np.clip((filtro_guiado(guia, pm) - 0.4) / 0.25, 0, 1)
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        ultimo = (m * 255).astype(np.uint8).tobytes()
        ff.stdin.write(ultimo); feitos += 1
ff.stdin.close(); ff.wait()
print(json.dumps({'quadros': n, 'segmentados': feitos, 'modelo': 'deeplabv3_resnet101 (torchvision) + filtro guiado'}))
