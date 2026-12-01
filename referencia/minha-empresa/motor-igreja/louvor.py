"""Análise de louvor por take: separa voz e banda (demucs), transcreve só a voz cantada (Whisper medium, tempo por palavra)
e mede a música (energia por segundo, janela de clímax, andamento, tom, saturação). Serve para identificar a música
(setlist e direitos) e escolher o trecho do corte; a letra que vai à tela vem da letra oficial conferida, nunca do Whisper.

Uso: python -X utf8 producao/video/igreja/louvor.py <pasta media> <pasta saída> IMG_5692 IMG_5693 ...
Saída: <saída>/<take>.json, <saída>/stems/<take>/{vocals,no_vocals}.wav e <saída>/RESUMO.md (refeito a cada take)."""
import sys, os, json, subprocess, tempfile
import numpy as np, librosa, soundfile as sf

media, saida, takes = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(os.path.join(saida, 'stems'), exist_ok=True)
NOTAS = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
# perfis de Krumhansl para estimar o tom
MAIOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MENOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

def tom(y, sr):
    c = librosa.feature.chroma_cqt(y=y, sr=sr).mean(axis=1)
    melhor = (-2, '')
    for i in range(12):
        for perfil, nome in ((MAIOR, ''), (MENOR, 'm')):
            r = np.corrcoef(c, np.roll(perfil, i))[0, 1]
            if r > melhor[0]: melhor = (r, NOTAS[i] + nome)
    return melhor[1], round(float(melhor[0]), 2)

def janela_climax(rms_db, voz_db, min_s=15, max_s=45):
    """Janela de maior energia média com voz presente; entre 15 e 45 s (hipótese de partida da gramática, seção 5.1)."""
    n = len(rms_db)
    if n < min_s: return {'de': 0, 'ate': n, 'energia_db': round(float(np.mean(rms_db)), 1)}
    melhor = None
    for dur in range(min_s, min(max_s, n) + 1, 5):
        for a in range(0, n - dur + 1):
            e = float(np.mean(rms_db[a:a + dur])) + 0.3 * float(np.mean(voz_db[a:a + dur]))
            if melhor is None or e > melhor[0]: melhor = (e, a, a + dur)
    return {'de': melhor[1], 'ate': melhor[2], 'escore': round(melhor[0], 1)}

def separar(take):
    """demucs htdemucs em CPU, duas trilhas (voz x resto), em segmentos de 7 s e um processo só: com a máquina dividida,
    o lote de 2026-10-27 morreu no IMG_5697 por falta de memória (0xC0000005, 0,1 GB livres). Até 3 tentativas."""
    sd = os.path.join(saida, 'stems', take)
    if all(os.path.exists(os.path.join(sd, s + '.wav')) for s in ('vocals', 'no_vocals')): return True
    tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, take + '.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(media, take + '.MOV'), '-vn', '-ac', '2', '-ar', '44100', wav], check=True)
    for tentativa in range(3):
        r = subprocess.run([sys.executable, '-m', 'demucs', '--two-stems=vocals', '-n', 'htdemucs', '-d', 'cpu', '--segment', '7', '-j', '1', '-o', tmp, wav],
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors='replace')
        if r.returncode == 0: break
        print(f'demucs falhou em {take} (tentativa {tentativa + 1}, código {r.returncode}): {(r.stderr or "")[-200:]}', flush=True)
    else:
        return False
    os.makedirs(sd, exist_ok=True)
    for s in ('vocals', 'no_vocals'):
        os.replace(os.path.join(tmp, 'htdemucs', take, s + '.wav'), os.path.join(sd, s + '.wav'))
    return True

# passada 1: só a separação (o Whisper ainda não está na memória); passada 2: medidas e transcrição
pendentes = [t for t in takes if not os.path.exists(os.path.join(saida, t + '.json'))]
separados = [t for t in pendentes if separar(t) or print('pulado (separação falhou):', t, flush=True)]
print(f'separação: {len(separados)}/{len(pendentes)} take(s)', flush=True)

modelo = None
for take in takes:
    dst = os.path.join(saida, take + '.json')
    if os.path.exists(dst): print('já existe', dst, flush=True); continue
    if take not in separados: continue
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, take + '.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(media, take + '.MOV'), '-vn', '-ac', '2', '-ar', '44100', wav], check=True)
    sd = os.path.join(saida, 'stems', take)

    y, sr = librosa.load(wav, sr=22050, mono=True)
    yv, _ = librosa.load(os.path.join(sd, 'vocals.wav'), sr=22050, mono=True)
    yb, _ = librosa.load(os.path.join(sd, 'no_vocals.wav'), sr=22050, mono=True)
    hop = sr  # 1 s
    db = lambda x: 20 * np.log10(np.maximum(librosa.feature.rms(y=x, frame_length=hop, hop_length=hop)[0], 1e-5))
    rms, rv, rb = db(y), db(yv), db(yb)
    bruto, _ = sf.read(wav)
    sat = float(np.mean(np.abs(bruto) > 0.985) * 100)
    bpm = float(np.atleast_1d(librosa.beat.beat_track(y=yb, sr=sr)[0])[0])
    k, kc = tom(yb, sr)
    voz_presente = float(np.mean(rv > (np.max(rv) - 25)) * 100)

    if modelo is None:
        import whisper
        modelo = whisper.load_model('medium')
    w16 = os.path.join(tmp, 'v16.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(sd, 'vocals.wav'), '-ac', '1', '-ar', '16000', w16], check=True)
    r = modelo.transcribe(w16, language='pt', word_timestamps=True, fp16=False, condition_on_previous_text=False,
                          initial_prompt='Louvor e adoração em culto evangélico. Jesus, Senhor, Espírito Santo, aleluia, glória, santo, Deus.')
    segs = [{'start': round(s['start'], 2), 'end': round(s['end'], 2), 'text': s['text'].strip(),
             'words': [{'word': w['word'], 'start': round(w['start'], 2), 'end': round(w['end'], 2), 'p': round(w.get('probability', 0), 2)} for w in s.get('words', [])]}
            for s in r['segments']]
    out = {
        'take': take, 'duracao_s': round(len(y) / sr, 2),
        'medidas': {'loudness_rms_db_mediana': round(float(np.median(rms)), 1), 'saturacao_pct_amostras': round(sat, 3),
                    'voz_presente_pct_segundos': round(voz_presente, 1), 'bpm_estimado': round(bpm, 1), 'tom_estimado': k, 'tom_confianca': kc},
        'energia_por_segundo_db': [round(float(x), 1) for x in rms],
        'voz_por_segundo_db': [round(float(x), 1) for x in rv],
        'banda_por_segundo_db': [round(float(x), 1) for x in rb],
        'climax': janela_climax(rms, rv),
        'transcricao_voz_cantada': {'modelo': 'whisper medium sobre a voz separada (demucs htdemucs)', 'aviso': 'canto: só para identificar a música; a letra da tela vem da letra oficial conferida',
                                    'texto': r['text'].strip(), 'segmentos': segs},
        'stems': {'voz': f'stems/{take}/vocals.wav', 'banda': f'stems/{take}/no_vocals.wav'}
    }
    json.dump(out, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok', take, k, round(bpm), f'clímax {out["climax"]["de"]}-{out["climax"]["ate"]} s', flush=True)

    linhas = ['# Louvor: análise por take', '', 'Gerado por `producao/video/igreja/louvor.py`. Tom e BPM são estimativas de código (conferir de ouvido); a letra é do Whisper sobre a voz separada e serve só para identificar a música.', '',
              '| take | dur | tom | bpm | voz % | saturação % | clímax | começo da letra (Whisper) |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for f in sorted(x for x in os.listdir(saida) if x.endswith('.json')):
        j = json.load(open(os.path.join(saida, f), encoding='utf-8')); md = j['medidas']
        linhas.append(f"| {j['take']} | {j['duracao_s']:.0f} s | {md['tom_estimado']} | {md['bpm_estimado']:.0f} | {md['voz_presente_pct_segundos']:.0f} | {md['saturacao_pct_amostras']} | {j['climax']['de']}–{j['climax']['ate']} s | {j['transcricao_voz_cantada']['texto'][:90]} |")
    open(os.path.join(saida, 'RESUMO.md'), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
