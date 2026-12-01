"""Folha de contato por video do bruto: ate 24 quadros igualmente espacados, 6 por linha.
O passo entre quadros (s) vai no nome: <take>_passo<seg>.jpg.
Uso: python folhas.py <pasta_media> <pasta_saida>"""
import sys, os, glob, json, subprocess
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(os.path.join(src, "*.MOV")) + glob.glob(os.path.join(src, "*.mp4"))):
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
    n = min(24, max(6, int(dur // 3))); step = dur / n; rws = -(-n // 6)
    dst = os.path.join(out, f"{os.path.splitext(os.path.basename(f))[0]}_passo{step:.1f}.jpg")
    if os.path.exists(dst): continue
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-vf",f"fps=1/{step:.3f},scale=288:-2,tile=6x{rws}","-frames:v","1","-q:v","4",dst],stderr=subprocess.DEVNULL)
print(len(os.listdir(out)), "folhas")
