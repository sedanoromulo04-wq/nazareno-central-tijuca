"""Junta ficha visual (catalogo/fichas/*.json) + transcricao Whisper (catalogo/transcricoes/*.json) + triagem
num INDICE.md do bruto. Hora local = UTC-3.
Uso: python indice.py <pasta_do_culto>"""
import sys, os, json, glob, datetime
base = sys.argv[1]
tri = {x["arq"].rsplit(".", 1)[0]: x for x in json.load(open(os.path.join(base, "triagem.json"), encoding="utf-8")) if "dur" in x}
linhas = ["# Índice do bruto — culto 25/10/2026", "",
          "Hora local = UTC-3. Fala = palavras/min de fala transcrita (Whisper small, pt). Risco = risco de imagem da ficha visual.", "",
          "| take | hora | dur | momento | nota | risco | pal/min | começo da fala |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
for k in sorted(tri):
    t = tri[k]
    fj = os.path.join(base, "catalogo", "fichas", k + ".json")
    tj = os.path.join(base, "catalogo", "transcricoes", k + ".json")
    f = json.load(open(fj, encoding="utf-8")) if os.path.exists(fj) else {}
    tr = json.load(open(tj, encoding="utf-8")) if os.path.exists(tj) else None
    hora = (datetime.datetime.fromisoformat(t["criado"].replace("Z", "+00:00")) - datetime.timedelta(hours=3)).strftime("%H:%M")
    if tr:
        txt = tr["texto"].strip(); n = len(txt.split()); ppm = round(n / (t["dur"] / 60)); ini = txt[:90].replace("|", "/")
    else:
        ppm, ini = "—", "(sem transcrição)"
    nota = f.get("nota_aproveitamento", f.get("nota", "—"))
    linhas.append(f"| {k} | {hora} | {t['dur']:.0f} s | {str(f.get('momento_culto',''))[:40]} | {nota} | {f.get('risco_imagem','')} | {ppm} | {ini} |")
open(os.path.join(base, "INDICE.md"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
print(len(tri), "takes")
