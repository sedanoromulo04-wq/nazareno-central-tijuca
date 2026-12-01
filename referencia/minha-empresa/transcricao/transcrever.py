"""Transcreve os Reels de referencia (Whisper, pt) com palavra a palavra.
Uso: python transcrever.py <pasta_mp4> <pasta_saida> [modelo]"""
import sys, os, glob, json, whisper
src, out = sys.argv[1], sys.argv[2]
modelo = whisper.load_model(sys.argv[3] if len(sys.argv) > 3 else "small")
os.makedirs(out, exist_ok=True)
for mp4 in sorted(glob.glob(os.path.join(src, "*.mp4")) + glob.glob(os.path.join(src, "*.MOV"))):
    vid = os.path.splitext(os.path.basename(mp4))[0]
    dst = os.path.join(out, vid + ".json")
    if os.path.exists(dst): continue
    r = modelo.transcribe(mp4, language="pt", word_timestamps=True, fp16=False)
    json.dump({"texto": r["text"], "segmentos": [{"ini": s["start"], "fim": s["end"], "texto": s["text"],
               "palavras": [{"p": w["word"], "ini": w["start"], "fim": w["end"]} for w in s.get("words", [])]} for s in r["segments"]]},
              open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(vid, "ok", flush=True)
