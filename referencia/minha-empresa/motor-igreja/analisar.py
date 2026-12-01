#!/usr/bin/env python3
"""analisar.py — perfil de tratamento por take (chamado por analisar.js). Ver TRATAMENTO.md.

Uso: python analisar.py <pasta do culto> [--so IMG_5730,IMG_5712] [--saida caminho.json]
Grava <pasta>/catalogo/tratamento.json com o perfil de imagem e de áudio de cada .MOV de <pasta>/media/.
"""
import glob
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medidas as M

PASSO_S = 2.0          # 1 quadro de amostra a cada 2 s
JAN_TREMOR_S = 2.0     # janela do mapa de tremor por trecho


def probe_dur(arq):
    import subprocess
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', arq]).decode().strip())


def clamp(x, a, b):
    return max(a, min(b, x))


# ------------------------------------------------------------------ medição de um take
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')


def medir_take(arq):
    id_ = os.path.splitext(os.path.basename(arq))[0]
    chave = f'{os.path.getsize(arq)}-{int(os.path.getmtime(arq))}'
    cf = os.path.join(CACHE, f'analise-{id_}.json')
    if os.path.exists(cf) and '--refazer' not in sys.argv:
        c = json.load(open(cf, encoding='utf8'))
        if c.get('chave') == chave:
            c['arquivo'] = arq
            df = os.path.join(CACHE, f'desl-{id_}.npy')
            if not os.path.exists(df):                # cache antigo sem a série de deslocamentos: só o fluxo óptico é refeito
                _tremor_so(arq)
            c['tremor_rms'], c['tremor_janelas'] = resumo_tremor(np.load(df))
            return c
    r = _medir_take(arq, id_)
    r['chave'] = chave
    os.makedirs(CACHE, exist_ok=True)
    json.dump(r, open(cf, 'w', encoding='utf8'))
    r['tremor_rms'], r['tremor_janelas'] = resumo_tremor(np.load(os.path.join(CACHE, f'desl-{id_}.npy')))
    return r


def _medir_take(arq, id_):
    dur = probe_dur(arq)
    W, H = 540, 960
    amostras, cinzas = [], []
    prev_g = None
    desl = []
    for i, q in enumerate(M.ler_quadros(arq, 0, 0, 30, W, H)):
        g = cv2.cvtColor(cv2.resize(q, (180, 320), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        cinzas.append(g)
        if i % int(PASSO_S * 30) == 30:          # primeira amostra em 1 s
            s = M.stats_quadro(q)
            s['t'] = i / 30.0
            amostras.append(s)
        if len(cinzas) == 600:                    # processa o fluxo em blocos para não acumular memória
            desl.append(M.deslocamentos(cinzas if prev_g is None else [prev_g] + cinzas))
            prev_g = cinzas[-1]
            cinzas = []
    if len(cinzas) > 1 or (cinzas and prev_g is not None):
        desl.append(M.deslocamentos(cinzas if prev_g is None else [prev_g] + cinzas))
    d = np.concatenate(desl) if desl else np.zeros((0, 2))
    os.makedirs(CACHE, exist_ok=True)
    np.save(os.path.join(CACHE, f'desl-{id_}.npy'), d)
    x, sr = M.ler_audio(arq)
    au = M.stats_audio(x, sr)
    return {'id': id_, 'arquivo': arq, 'dur': dur, 'amostras': amostras, 'audio': au}


def resumo_tremor(d):
    """tremor = componente acima de ~4 Hz do movimento global (janela de 7 quadros); varrida e deriva lenta ficam de fora."""
    rms, mag = M.tremor_de(d)
    janelas = []
    nj = int(JAN_TREMOR_S * 30)
    for k in range(0, len(mag), nj):
        seg = mag[k:k + nj]
        if len(seg) >= nj // 2:
            janelas.append([round(k / 30.0, 2), round(float(np.sqrt((seg ** 2).mean())), 2)])
    return rms, janelas


def _tremor_so(arq):
    cin = (cv2.cvtColor(cv2.resize(q, (180, 320), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for q in M.ler_quadros(arq, 0, 0, 30, 360, 640))
    d = M.deslocamentos(cin)
    os.makedirs(CACHE, exist_ok=True)
    np.save(os.path.join(CACHE, f'desl-{os.path.splitext(os.path.basename(arq))[0]}.npy'), d)
    return d


# ------------------------------------------------------------------ decisões do perfil
_TAB = None
G_R, G_G, G_B, PASSO = np.arange(60, 232, 4), np.arange(30, 182, 4), np.arange(20, 152, 4), 4


def tabela_magenta():
    """selectivecolor(reds+yellows, magenta m) aplicado pelo PRÓPRIO ffmpeg a uma grade de cores de pele, para m = 0..0,25.
    Uma grade inteira por execução (26 execuções, ~15 s) em vez de uma execução do ffmpeg por consulta; guardada em cache/."""
    global _TAB
    if _TAB is not None:
        return _TAB
    import subprocess
    cf = os.path.join(CACHE, 'tabela-selectivecolor.npy')
    if os.path.exists(cf):
        _TAB = np.load(cf)
        return _TAB
    rr, gg, bb = np.meshgrid(G_R, G_G, G_B, indexing='ij')
    grade = np.stack([rr, gg, bb], -1).reshape(-1, 3).astype(np.uint8)
    n = len(grade)
    w = 512
    h = -(-n // w)
    img = np.zeros((h * w, 3), np.uint8)
    img[:n] = grade
    tab = np.zeros((26,) + rr.shape + (3,), np.uint8)
    for k in range(26):
        m_ = k / 100
        vf = 'format=rgb24' + (f',selectivecolor=reds=0 {m_} 0 0:yellows=0 {m_} 0 0,format=rgb24' if k else '')
        out = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                             input=img.tobytes(), stdout=subprocess.PIPE).stdout
        tab[k] = np.frombuffer(out, np.uint8).reshape(-1, 3)[:n].reshape(rr.shape + (3,))
    os.makedirs(CACHE, exist_ok=True)
    np.save(cf, tab)
    _TAB = tab
    return tab


def com_magenta(rgb, m_cent):
    """RGB da pele depois do selectivecolor com magenta m_cent/100 (consulta à grade do ffmpeg, vizinho mais próximo)."""
    tab = tabela_magenta()
    i = int(clamp(round((rgb[0] - G_R[0]) / PASSO), 0, len(G_R) - 1))
    j = int(clamp(round((rgb[1] - G_G[0]) / PASSO), 0, len(G_G) - 1))
    k = int(clamp(round((rgb[2] - G_B[0]) / PASSO), 0, len(G_B) - 1))
    base = np.array([G_R[i], G_G[j], G_B[k]], float)
    return np.array(rgb, float) + (tab[m_cent, i, j, k].astype(float) - base)   # aplica à cor real o deslocamento medido na grade


ALVO_PELE_MAX = 124.0   # a janela do IG12 é 123 ± 12 (111–135); mira 11 graus para dentro do limite de cima (o look e a luz do plano ainda deslocam alguns graus)
MAG_MAX = 0.25


def decisao(am, alvo, ref=None):
    """ganhos de neutro, magenta da pele, gama e realce a partir de um conjunto de amostras (take inteiro ou janela de 8 s).
    `ref` = decisão do take inteiro, usada onde a janela não tem neutro/rosto suficiente."""
    luma = float(np.mean([a['luma'] for a in am]))
    p99 = float(np.mean([a['p99'] for a in am]))
    est = 100 * float(np.mean([a['estourado'] for a in am]))
    ns = [a['neutro'][0] for a in am if a['neutro'][0] is not None]
    frac = float(np.mean([a['neutro'][1] for a in am]))
    d = {'luma': round(luma, 1), 'neutro_frac': round(frac, 3)}
    gains, metodo = [1.0, 1.0, 1.0], 'nenhum'
    if len(ns) >= (3 if ref else 1) and frac >= 0.03:
        r_, g_, b_ = np.mean(ns, axis=0)
        d['neutro_rgb'] = [round(float(v), 1) for v in (r_, g_, b_)]
        g = [g_ / max(r_, 1), 1.0, g_ / max(b_, 1)]
        k = 1.0 / (0.2126 * g[0] + 0.7152 * g[1] + 0.0722 * g[2])
        gains, metodo = [clamp(v * k, 0.80, 1.25) for v in g], 'neutro'
    elif ref:
        gains, metodo = ref['ganhos'], ref['metodo'] + '(take)'
    else:
        metodo = 'grayworld'   # sem área neutra confiável: não corrige o neutro (aproximação registrada no README)
    d['metodo'] = metodo
    d['ganhos'] = [round(v, 4) for v in gains]
    # pele: o neutro da parede e o eixo de pele puxam em sentidos diferentes (pele morena fica a ~135-145 graus); um pouco de
    # magenta só nos vermelhos/amarelos (selectivecolor) leva a pele para dentro da janela sem tocar no neutro
    pc = [c for a in am for c in a['pele']]
    d['pele_magenta'], d['pele'] = 0.0, None
    if len(pc) >= (2 if ref else 1):
        med = np.median(np.array(pc), axis=0)
        sk = med * np.array(gains)
        m_ = 0.0
        if M.angulo_tom(*sk) > ALVO_PELE_MAX:
            m_c = next((k for k in range(1, int(MAG_MAX * 100) + 1) if M.angulo_tom(*com_magenta(sk, k)) <= ALVO_PELE_MAX), int(MAG_MAX * 100))
            m_ = m_c / 100
        dep = M.angulo_tom(*(com_magenta(sk, int(round(m_ * 100))) if m_ else sk))
        d['pele_magenta'] = m_
        d['pele'] = {'n_rostos': len(pc), 'angulo_antes': round(float(M.angulo_tom(*med)), 1), 'angulo_depois': round(float(dep), 1)}
    elif ref:
        d['pele_magenta'], d['pele'] = ref['pele_magenta'], ref['pele']
    # exposição: leva a luma a 60 % do caminho até o alvo do culto (95-130); gama limitado; ombro de realces quando a parede estoura
    alvo_l = clamp(alvo['luma_media'], 95, 130)
    novo = luma + 0.6 * (alvo_l - luma)
    gam = math.log(max(luma, 1) / 255.0) / math.log(max(novo, 1) / 255.0) if abs(novo - luma) > 1 else 1.0
    d['gama'] = round(clamp(gam, 0.85, 1.45), 3)
    d['realce'] = round(clamp((p99 - 225) / 20 + est / 3, 0.0, 1.0), 2)
    return d


def perfil_imagem(r, alvo):
    am = r['amostras']
    if not am:
        return None
    take = decisao(am, alvo)
    luma = [a['luma'] for a in am]
    res = {'amostras': len(am)}
    res['exposicao'] = {
        'luma_media': round(float(np.mean(luma)), 1), 'p1': round(float(np.mean([a['p1'] for a in am])), 1), 'p99': round(float(np.mean([a['p99'] for a in am])), 1),
        'estourado_pct': round(100 * float(np.mean([a['estourado'] for a in am])), 2), 'esmagado_pct': round(100 * float(np.mean([a['esmagado'] for a in am])), 2),
        'gama': take['gama'], 'realce': take['realce']}
    cor = {'metodo': take['metodo'], 'neutro_frac': take['neutro_frac'], 'ganhos': take['ganhos'], 'pele_magenta': take['pele_magenta'], 'pele': take['pele']}
    if 'neutro_rgb' in take:
        n = take['neutro_rgb']
        cor.update({'neutro_rgb': n, 'neutro_rg': round(n[0] - n[1], 1), 'neutro_bg': round(n[2] - n[1], 1)})
    res['cor'] = cor
    # decisões por janela de 8 s (a luz do culto muda dentro do mesmo take): o compor usa a janela do meio do plano
    jan = []
    t_max = max(a['t'] for a in am)
    t0 = 0.0
    while t0 <= t_max:
        sub = [a for a in am if t0 <= a['t'] < t0 + 8.0]
        if sub:
            dj = decisao(sub, alvo, take)
            jan.append({'t0': t0, 't1': t0 + 8.0, 'ganhos': dj['ganhos'], 'pele_magenta': dj['pele_magenta'], 'gama': dj['gama'], 'realce': dj['realce'],
                        'metodo': dj['metodo'], 'pele_angulo_depois': (dj['pele'] or {}).get('angulo_depois')})
        t0 += 8.0
    res['janelas'] = jan
    rs = [a['ruido'] for a in am if a['ruido'] is not None]
    s = float(np.median(rs)) if rs else None
    res['ruido'] = {'sigma_escuro': round(s, 2) if s is not None else None, 'amostras_planas_escuras': len(rs)}
    forca = 0
    if s is not None:
        forca = 2 if s >= alvo['limiar_nlmeans'] else (1 if s >= alvo['limiar_hqdn3d'] else 0)
    # a curva de exposição levanta o escuro e levanta junto o ruído: cena que sobe muito (plateia escura) ganha denoise forte
    if take['gama'] >= 1.25:
        forca = 2
    elif take['gama'] >= 1.08:
        forca = max(forca, 1)
    res['ruido']['forca'] = forca
    jt = [x for _, x in r['tremor_janelas']]
    res['tremor'] = {'rms_px': round(r['tremor_rms'], 2), 'limiar_px': M.LIMIAR_TREMOR, 'estabilizar_acima_de_px': M.ESTABILIZAR_PX, 'janelas': r['tremor_janelas'],
                     'estabilizar': bool(float(np.median(jt)) > M.ESTABILIZAR_PX) if jt else bool(r['tremor_rms'] > M.ESTABILIZAR_PX)}
    return res


def perfil_audio(a):
    if not a:
        return None
    res = dict(a)
    snr, emb = a['snr_db'], a['e250_350_pct']
    res['perfil'] = {
        'nf_db': int(clamp(round(a['piso_db']), -80, -25)),
        'nr_db': int(clamp(round(10 + (28 - snr) * 0.5), 8, 18)),
        'anlmdn_s': 0.0004 if snr < 22 else 0.0002,
        'corte_250_350_db': -4.0 if emb > 3.5 else -3.5,
        'presenca_db': 1.5 if a['centroide_hz'] > 2600 else 2.5,
        'deesser_i': 0.5 if a['sibilancia_pct'] > 6 else 0.3,
        # expansor de pausas (agate): só onde há fala com margem (SNR >= 15); limiar a 7,5 dB abaixo da fala do take
        'gate_limiar_db': round(a['fala_db'] - 7.5, 1) if snr >= 15 else None,
        'gate_range': 0.13,
        'comp_limiar_db': round(a['fala_db'] - 2.5, 1),
    }
    return res


def calibrar_plano():
    """python analisar.py --plano <tratamento.json> <id do take> <arquivo> <ss> <dur> <vf do recorte>  ->  JSON da decisão do plano.
    Mede 5 quadros do PRÓPRIO plano (no recorte/zoom dele) e decide ganhos, magenta da pele, gama e realce com a mesma função do
    perfil; onde o plano não tem neutro/rosto suficiente, herda a decisão do take (compor.js usa isto por plano)."""
    i = sys.argv.index('--plano')
    trat, id_, arq, ss, dur, vf = sys.argv[i + 1:i + 7]
    ss, dur = float(ss), float(dur)
    M.NEUTRO_TOL = 0.16      # neutro estrito (ver medidas.py): a parede, não o bege
    j = json.load(open(trat, encoding='utf8'))
    am = []
    for f in (0.2, 0.35, 0.5, 0.65, 0.8):
        q = next(M.ler_quadros(arq, ss + dur * f, 0.2, 30, 540, 960, vf), None)
        if q is not None:
            a = M.stats_quadro(q)
            a['t'] = f
            am.append(a)
    ref = {k: j['takes'][id_]['imagem']['cor'][k] for k in ('ganhos', 'metodo', 'pele_magenta', 'pele')}
    d = decisao(am, j['alvo'], ref) if am else None
    print(json.dumps({'decisao': d, 'quadros': len(am)}))


def main():
    if '--plano' in sys.argv:
        return calibrar_plano()
    pasta = sys.argv[1]
    so = None
    saida = None
    for i, a in enumerate(sys.argv):
        if a == '--so':
            so = set(sys.argv[i + 1].split(','))
        if a == '--saida':
            saida = sys.argv[i + 1]
    arqs = sorted({os.path.normcase(a): a for a in glob.glob(os.path.join(pasta, 'media', '*.MOV')) + glob.glob(os.path.join(pasta, 'media', '*.mov'))}.values())
    if so:
        arqs = [a for a in arqs if os.path.splitext(os.path.basename(a))[0] in so]
    if not arqs:
        print('nenhum .MOV em ' + os.path.join(pasta, 'media'))
        sys.exit(1)
    t0 = time.time()
    print(f'analisando {len(arqs)} take(s) com {min(4, len(arqs))} processos...', flush=True)
    with Pool(min(4, len(arqs))) as pool:
        medidos = []
        for r in pool.imap(medir_take, arqs):
            medidos.append(r)
            print(f"  {r['id']} {r['dur']:.0f}s ok ({len(medidos)}/{len(arqs)}, {time.time() - t0:.0f}s)", flush=True)
    # alvo do look do culto = mediana dos takes com exposição utilizável
    lumas = [np.mean([a['luma'] for a in r['amostras']]) for r in medidos if r['amostras']]
    uteis = [l for l in lumas if 45 <= l <= 190] or lumas
    alvo = {'luma_media': round(float(np.median(uteis)), 1), 'takes_de_base': len(uteis),
            'limiar_hqdn3d': 1.0, 'limiar_nlmeans': 2.4, 'limiar_tremor_px': M.LIMIAR_TREMOR,
            'observacao': 'neutro cinza (R−G e B−G ≈ 0), pele no eixo ~123°, luma média no alvo; mesmo look em todos os takes'}
    takes = {}
    for r in medidos:
        pi = perfil_imagem(r, alvo)
        takes[r['id']] = {'arquivo': os.path.relpath(r['arquivo'], os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))).replace('\\', '/'),
                          'dur': round(r['dur'], 2), 'imagem': pi, 'audio': perfil_audio(r['audio'])}
    out = {'versao': 1, 'gerado_em': time.strftime('%Y-%m-%d %H:%M'), 'metodo': 'amostragem de 1 quadro a cada 2 s (540x960); tremor por fluxo óptico LK a 30 fps; áudio em janelas de 50 ms',
           'alvo': alvo, 'takes': takes}
    dest = saida or os.path.join(pasta, 'catalogo', 'tratamento.json')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, 'w', encoding='utf8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f'ok: {dest} ({len(takes)} takes, {time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()
