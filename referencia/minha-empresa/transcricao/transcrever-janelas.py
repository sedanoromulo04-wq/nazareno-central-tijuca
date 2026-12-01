"""Retranscreve janelas escolhidas com modelo maior (palavra a palavra), no tempo do ARQUIVO original.
Uso: python transcrever-janelas.py <janelas.json> <pasta_media> <pasta_saida> [modelo]
janelas.json: [{"take":"IMG_5733","in":133,"out":156}, ...]  -> <saida>/<take>_<in>-<out>.json (formato da API: segments/words, words_offset=0)"""
import sys, os, json, subprocess, tempfile, whisper
jan, media, out = sys.argv[1], sys.argv[2], sys.argv[3]
modelo = whisper.load_model(sys.argv[4] if len(sys.argv) > 4 else "medium")
os.makedirs(out, exist_ok=True)
for j in json.load(open(jan, encoding="utf-8")):
    dst = os.path.join(out, f"{j['take']}_{j['in']}-{j['out']}.json")
    if os.path.exists(dst): continue
    wav = os.path.join(tempfile.gettempdir(), "janela.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(j["in"]), "-t", str(j["out"] - j["in"]), "-i", os.path.join(media, j["take"] + ".MOV"),
                    "-ac", "1", "-ar", "16000", wav], check=True)
    r = modelo.transcribe(wav, language="pt", word_timestamps=True, fp16=False, condition_on_previous_text=False,
                          initial_prompt="Pregação sobre a parábola da grande ceia, Lucas 14. Banquete, ceia, servo, convidados, Jesus, Deus.")
    segs = [{"start": s["start"] + j["in"], "end": s["end"] + j["in"], "text": s["text"],
             "words": [{"word": w["word"], "start": w["start"] + j["in"], "end": w["end"] + j["in"]} for w in s.get("words", [])]} for s in r["segments"]]
    json.dump({"take": j["take"], "janela": [j["in"], j["out"]], "modelo": sys.argv[4] if len(sys.argv) > 4 else "medium", "text": r["text"], "segments": segs},
              open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(dst, flush=True)
